from openai import AzureOpenAI
from app.core.config import settings
from app.models.ipo import AuditReport
from app.services.rag_service import RAGService
import json
import asyncio
import os

class AzureOpenAIService:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        try:
            self.client = AzureOpenAI(
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version="2024-10-21",
                timeout=60.0,
                max_retries=3
            )
            print("[AZURE] OpenAI client initialized successfully")
        except Exception as e:
            print(f"[AZURE ERROR] Failed to initialize client: {e}")
            raise
        
        self.deployment_name = "gpt4o"
        self.embedding_deployment = "text-embedding-ada-002"  # Azure embedding model
        self.rag_service = RAGService(azure_client=self.client)
        self._initialized = True
    
    async def analyze_prospectus(self, company_name: str, document_text: str) -> AuditReport:
        prompt = f"""
        Analyze the IPO prospectus for {company_name} and provide:
        1. Risk score (1-10, where 10 is highest risk)
        2. Confidence level (0-100%)
        3. Summary (2-3 sentences)
        4. Top 3 pros
        5. Top 3 cons
        
        Document: {document_text[:4000]}
        
        Respond in JSON format:
        {{
            "risk_score": float,
            "confidence": float,
            "summary": "string",
            "pros": ["string1", "string2", "string3"],
            "cons": ["string1", "string2", "string3"]
        }}
        """
        
        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        result = json.loads(response.choices[0].message.content)
        
        return AuditReport(
            company_name=company_name,
            risk_score=result["risk_score"],
            confidence=result["confidence"],
            summary=result["summary"],
            pros=result["pros"],
            cons=result["cons"]
        )
    
    async def chat_response(self, user_message: str, company_name: str = "", ipo_context: str = "", audit_context: str = "", chat_history: list = None) -> str:
        """Generate chat response with IPO context, RAG, and conversation history"""
        
        if chat_history is None:
            chat_history = []
        
        # Guardrail: Check if query is IPO/finance related
        if not await self._is_relevant_query(user_message):
            return "I'm FinGuard AI, specialized in IPO analysis and investment advisory. Please ask questions related to IPOs, financial analysis, or investment decisions. For other topics, please use a general-purpose assistant."
        
        # Combine database context
        db_context = f"""
IPO Database Information:
{ipo_context}

Audit Analysis:
{audit_context}
"""
        
        print(f"[DEBUG] Chat request - Company: {company_name}, Message: {user_message[:50]}...")
        
        # Try RAG if company name is provided and not general
        if company_name and company_name != "General IPO Analysis":
            pdf_path = self.find_company_pdf(company_name)
            print(f"[DEBUG] PDF path found: {pdf_path}")
            
            if pdf_path:
                try:
                    # Process PDF if not already processed
                    await self.rag_service.process_pdf(company_name, pdf_path)
                    print(f"[DEBUG] PDF processed, using RAG for response")
                    
                    # Always use RAG for company-specific questions
                    return await self.rag_service.chat_with_pdf(company_name, user_message, db_context, chat_history)
                except Exception as e:
                    print(f"[ERROR] RAG failed: {e}")
        
        # Fallback to general context-based response
        print(f"[DEBUG] Using fallback response (no PDF or general query)")
        
        # Build messages with history
        messages = [{"role": "system", "content": f"""You are FinGuard AI Assistant, an expert in IPO analysis and investment advisory.

Current IPO Context:
{ipo_context}

Current Audit Analysis:
{audit_context}

Provide helpful, accurate responses about IPO analysis, risks, and investment guidance.
When asked about buy/sell/hold recommendations, provide clear actionable advice based on the data.
Keep responses concise but informative."""}]
        
        # Add conversation history
        messages.extend(chat_history)
        
        # Add current question
        messages.append({"role": "user", "content": user_message})
        
        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    async def _is_relevant_query(self, user_message: str) -> bool:
        """Check if query contains finance/IPO keywords"""
        try:
            # On-topic keywords - must contain at least one
            on_topic_keywords = [
                'ipo', 'stock', 'share', 'invest', 'buy', 'sell', 'hold', 'apply',
                'company', 'financial', 'profit', 'revenue', 'market', 'price',
                'valuation', 'risk', 'return', 'portfolio', 'trading', 'listing',
                'gmp', 'allotment', 'subscription', 'prospectus', 'equity', 'debt',
                'dividend', 'earnings', 'growth', 'analysis', 'recommendation'
            ]
            msg_lower = user_message.lower()
            
            # Allow if contains any finance/IPO keyword
            return any(keyword in msg_lower for keyword in on_topic_keywords)
        except:
            return True  # Allow on error
    
    def find_company_pdf(self, company_name: str) -> str:
        """Find PDF file for company in downloads folder"""
        downloads_dir = "downloads"
        if not os.path.exists(downloads_dir):
            return None
            
        # Clean company name for matching
        clean_name = company_name.lower().replace(' ', '-').replace('.', '')
        
        for filename in os.listdir(downloads_dir):
            if filename.endswith('.pdf'):
                clean_filename = filename.lower().replace('-rhp.pdf', '')
                if clean_name in clean_filename or any(word in clean_filename for word in clean_name.split('-')[:2]):
                    return os.path.join(downloads_dir, filename)
        
        return None
    
    async def analyze_prospectus_with_rag(self, company_name: str, pdf_path: str, db_context: str = "") -> AuditReport:
        """Analyze prospectus using RAG for detailed analysis"""
        try:
            # Process PDF with RAG
            await self.rag_service.process_pdf(company_name, pdf_path)
            
            # Get comprehensive analysis with database context
            summary = await self.rag_service.get_document_summary(company_name, db_context)
            risk_analysis = await self.rag_service.analyze_risks(company_name, db_context)
            
            # Extract structured data from analysis
            analysis_prompt = f"""
            Based on this comprehensive analysis:
            
            Summary: {summary}
            Risk Analysis: {risk_analysis}
            
            Provide a JSON response with:
            {{
                "risk_score": float (1-10),
                "confidence": float (0-100),
                "summary": "2-3 sentence summary",
                "pros": ["3 key advantages"],
                "cons": ["3 key concerns"]
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[{"role": "user", "content": analysis_prompt}],
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return AuditReport(
                company_name=company_name,
                risk_score=result["risk_score"],
                confidence=result["confidence"],
                summary=result["summary"],
                pros=result["pros"],
                cons=result["cons"]
            )
            
        except Exception as e:
            print(f"Error in RAG analysis: {e}")
            # Fallback to original method
            return await self.analyze_prospectus(company_name, "Document analysis using RAG failed, using fallback method.")