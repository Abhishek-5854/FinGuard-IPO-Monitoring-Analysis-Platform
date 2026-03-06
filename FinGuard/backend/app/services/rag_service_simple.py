from openai import AzureOpenAI
import PyPDF2
import os
from typing import List
from core.config import settings

class RAGService:
    def __init__(self):
        self.client = AzureOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version="2024-10-21"
        )
        
        self.chunks_dir = "./pdf_chunks"
        os.makedirs(self.chunks_dir, exist_ok=True)
        
        self.chunk_size = 1000
        self.chunk_overlap = 200
    
    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk = ' '.join(words[i:i + self.chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def _simple_similarity(self, query: str, text: str) -> float:
        """Simple keyword-based similarity"""
        query_words = set(query.lower().split())
        text_words = set(text.lower().split())
        
        if not query_words or not text_words:
            return 0.0
        
        intersection = query_words.intersection(text_words)
        return len(intersection) / len(query_words)
    
    async def process_pdf(self, company_name: str, pdf_path: str) -> bool:
        """Process PDF: extract text and chunk"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            
            chunks = self._chunk_text(text)
            
            safe_name = company_name.replace(' ', '_')
            with open(os.path.join(self.chunks_dir, f"{safe_name}.txt"), 'w', encoding='utf-8') as f:
                for i, chunk in enumerate(chunks):
                    f.write(f"CHUNK_{i}\n{chunk}\n\n")
            
            return True
            
        except Exception as e:
            print(f"Error processing PDF for {company_name}: {e}")
            return False
    
    def _retrieve_relevant_chunks(self, company_name: str, question: str, top_k: int = 5) -> List[str]:
        """Retrieve most relevant chunks using keyword matching"""
        safe_name = company_name.replace(' ', '_')
        chunks_path = os.path.join(self.chunks_dir, f"{safe_name}.txt")
        
        if not os.path.exists(chunks_path):
            return []
        
        with open(chunks_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        chunks = []
        for chunk_block in content.split('CHUNK_')[1:]:
            chunk_text = chunk_block.split('\n', 1)[1].strip()
            if chunk_text:
                chunks.append(chunk_text)
        
        # Calculate similarities
        chunk_scores = [(chunk, self._simple_similarity(question, chunk)) for chunk in chunks]
        chunk_scores.sort(key=lambda x: x[1], reverse=True)
        
        return [chunk for chunk, _ in chunk_scores[:top_k]]
    
    async def chat_with_pdf(self, company_name: str, question: str) -> str:
        """Chat with PDF using keyword-based RAG"""
        try:
            relevant_chunks = self._retrieve_relevant_chunks(company_name, question, top_k=5)
            
            if not relevant_chunks:
                return f"No document found for {company_name}. Please upload the prospectus first."
            
            context = "\n\n".join(relevant_chunks)
            
            prompt = f"""
Based on the IPO prospectus for {company_name}, answer: {question}

Relevant sections:
{context}

Provide a comprehensive answer focusing on financial metrics, risks, business model, and growth prospects.
Note: This is not financial advice.
"""
            
            response = self.client.chat.completions.create(
                model="gpt4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error in chat with PDF for {company_name}: {e}")
            return "I encountered an error while analyzing the document. Please try again."
    
    async def get_document_summary(self, company_name: str) -> str:
        """Get a comprehensive summary of the IPO document"""
        summary_question = """
        Provide a comprehensive summary of this IPO prospectus including:
        1. Company overview and business model
        2. Financial highlights (revenue, profit, growth)
        3. Key risk factors
        4. Use of proceeds from the IPO
        5. Competitive positioning
        6. Management team background
        7. Investment recommendation (pros and cons)
        """
        
        return await self.chat_with_pdf(company_name, summary_question)
    
    async def analyze_risks(self, company_name: str) -> str:
        """Analyze risk factors from the document"""
        risk_question = """
        Analyze all risk factors mentioned in this IPO prospectus and provide:
        1. Top 5 most critical risks
        2. Financial risks (debt, cash flow, profitability)
        3. Market and competitive risks
        4. Regulatory and compliance risks
        5. Overall risk assessment and score (1-10)
        """
        
        return await self.chat_with_pdf(company_name, risk_question)
