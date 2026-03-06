import PyPDF2
import os
import pickle
from typing import List
try:
    import faiss
    import numpy as np
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("[WARNING] FAISS not available, using keyword search")

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False

class RAGService:
    def __init__(self, azure_client=None):
        self.client = azure_client
        
        self.chunks_dir = "./pdf_chunks"
        self.vectors_dir = "./pdf_vectors"
        os.makedirs(self.chunks_dir, exist_ok=True)
        os.makedirs(self.vectors_dir, exist_ok=True)
        
        self.chunk_size = 300
        self.chunk_overlap = 50
        self.chunks_cache = {}
        self.vector_stores = {}  # company_name -> (index, chunks)
    
    def _chunk_text(self, text: str) -> List[str]:
        """Semantic chunking by sections"""
        import re
        
        # Define section patterns
        section_patterns = [
            r'(?i)(risk\s+factors?|risks?)',
            r'(?i)(financial\s+information|financials?|financial\s+statements?)',
            r'(?i)(litigation|legal\s+proceedings?|outstanding\s+litigation)',
            r'(?i)(management\s+discussion|md&a)',
            r'(?i)(business\s+overview|about\s+the\s+company)',
            r'(?i)(objects?\s+of\s+the\s+issue|use\s+of\s+proceeds?)',
        ]
        
        # Try to split by sections first
        sections = []
        current_pos = 0
        
        for pattern in section_patterns:
            matches = list(re.finditer(pattern, text))
            for match in matches:
                if match.start() > current_pos:
                    section_text = text[current_pos:match.start()].strip()
                    if section_text:
                        sections.append(section_text)
                current_pos = match.start()
        
        # Add remaining text
        if current_pos < len(text):
            sections.append(text[current_pos:].strip())
        
        # If no sections found, fall back to sentence chunking
        if len(sections) <= 1:
            return self._sentence_chunk(text)
        
        # Chunk each section
        chunks = []
        for section in sections:
            if len(section.split()) > self.chunk_size:
                chunks.extend(self._sentence_chunk(section))
            else:
                chunks.append(section)
        
        return chunks
    
    def _sentence_chunk(self, text: str) -> List[str]:
        """Fallback sentence-based chunking"""
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = []
        current_words = 0
        
        for sentence in sentences:
            words = sentence.split()
            if current_words + len(words) > self.chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                overlap_words = []
                for s in reversed(current_chunk):
                    overlap_words.insert(0, s)
                    if len(' '.join(overlap_words).split()) >= self.chunk_overlap:
                        break
                current_chunk = overlap_words if overlap_words else []
                current_words = len(' '.join(current_chunk).split())
            
            current_chunk.append(sentence)
            current_words += len(words)
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _is_financial_chunk(self, text: str) -> bool:
        """Check if chunk contains financial data"""
        financial_indicators = [
            'revenue', 'profit', 'loss', 'income', 'expense', 'ebitda', 'margin',
            'balance sheet', 'p&l', 'cash flow', 'assets', 'liabilities', 'equity',
            'crore', 'lakhs', 'million', '₹', 'rs.', 'financial year', 'fy',
            'audited', 'restated', 'consolidated', 'standalone'
        ]
        text_lower = text.lower()
        # Must have financial keyword AND numbers/tables
        has_financial_term = any(term in text_lower for term in financial_indicators)
        has_numbers = any(char.isdigit() for char in text) or '|' in text
        return has_financial_term and has_numbers
    
    def _simple_similarity(self, query: str, text: str) -> float:
        """Enhanced keyword similarity with term frequency"""
        import re
        query_lower = query.lower()
        text_lower = text.lower()
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'are', 'was', 'were'}
        query_words = [w for w in re.findall(r'\w+', query_lower) if w not in stop_words]
        text_words = re.findall(r'\w+', text_lower)
        
        if not query_words:
            return 0.0
        
        # Calculate weighted score
        score = 0.0
        for qword in query_words:
            # Exact match
            count = text_words.count(qword)
            if count > 0:
                score += min(count / len(text_words) * 10, 1.0)  # TF-IDF-like
            # Partial match (substring)
            elif any(qword in tword or tword in qword for tword in set(text_words)):
                score += 0.3
        
        return score / len(query_words)
    
    def _get_embedding(self, text: str) -> list:
        """Get embedding from Azure OpenAI"""
        if not self.client:
            return None
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=text[:8000],
                timeout=10
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"[EMBEDDING ERROR] {e}")
            return None
    
    def _get_embeddings_batch(self, texts: List[str]) -> List[list]:
        """Batch embeddings - 10x faster"""
        if not self.client:
            return []
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=[t[:8000] for t in texts],
                timeout=30
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"[BATCH ERROR] {e}")
            return []
    
    async def process_pdf(self, company_name: str, pdf_path: str) -> bool:
        """Process PDF with FAISS vectorization"""
        try:
            safe_name = company_name.replace(' ', '_')
            vector_path = os.path.join(self.vectors_dir, f"{safe_name}.faiss")
            chunks_path = os.path.join(self.vectors_dir, f"{safe_name}.pkl")
            
            # Load from cache
            if safe_name in self.vector_stores:
                return True
            
            # Load from disk
            if FAISS_AVAILABLE and os.path.exists(vector_path) and os.path.exists(chunks_path):
                index = faiss.read_index(vector_path)
                with open(chunks_path, 'rb') as f:
                    chunks = pickle.load(f)
                self.vector_stores[safe_name] = (index, chunks)
                return True
            
            # Extract text with tables
            text = self._extract_with_tables(pdf_path)
            
            # Semantic chunking if available
            chunks = self._langchain_chunk(text) if LANGCHAIN_AVAILABLE else self._chunk_text(text)
            
            # Batch processing - 10x faster
            if FAISS_AVAILABLE and self.client:
                print(f"[FAISS] Processing {len(chunks)} chunks with batch embeddings...")
                embeddings = []
                batch_size = 16
                
                for i in range(0, len(chunks), batch_size):
                    batch = chunks[i:i + batch_size]
                    batch_emb = self._get_embeddings_batch(batch)
                    if batch_emb:
                        embeddings.extend(batch_emb)
                    if (i + batch_size) % 160 == 0:
                        print(f"[FAISS] {min(i + batch_size, len(chunks))}/{len(chunks)} chunks")
                
                if embeddings:
                    embeddings_array = np.array(embeddings, dtype='float32')
                    index = faiss.IndexFlatL2(embeddings_array.shape[1])
                    index.add(embeddings_array)
                    
                    faiss.write_index(index, vector_path)
                    with open(chunks_path, 'wb') as f:
                        pickle.dump(chunks[:len(embeddings)], f)
                    
                    self.vector_stores[safe_name] = (index, chunks[:len(embeddings)])
                    print(f"[FAISS] ✅ Ready: {len(embeddings)} vectors")
                else:
                    print(f"[FAISS] No embeddings created, using keyword search")
                    self.chunks_cache[safe_name] = chunks
            else:
                self.chunks_cache[safe_name] = chunks
            
            return True
            
        except Exception as e:
            print(f"Error processing PDF for {company_name}: {e}")
            return False
    
    def _retrieve_relevant_chunks(self, company_name: str, question: str, top_k: int = 10) -> List[str]:
        """Retrieve chunks using FAISS or keyword search with financial boost"""
        safe_name = company_name.replace(' ', '_')
        
        # Try FAISS first
        if FAISS_AVAILABLE and safe_name in self.vector_stores:
            try:
                index, chunks = self.vector_stores[safe_name]
                query_embedding = self._get_embedding(question)
                
                if query_embedding:
                    query_vector = np.array([query_embedding], dtype='float32')
                    distances, indices = index.search(query_vector, min(top_k * 2, len(chunks)))
                    
                    # Get double chunks, then prioritize financial ones
                    retrieved = [chunks[i] for i in indices[0] if i < len(chunks)]
                    financial_chunks = [c for c in retrieved if self._is_financial_chunk(c)]
                    other_chunks = [c for c in retrieved if not self._is_financial_chunk(c)]
                    
                    # Return financial chunks first, then others
                    return (financial_chunks + other_chunks)[:top_k]
            except Exception as e:
                print(f"[FAISS ERROR] {e}, falling back to keyword search")
        
        # Fallback to keyword search
        print(f"[KEYWORD] Using keyword search for {safe_name}")
        if safe_name in self.chunks_cache:
            chunks = self.chunks_cache[safe_name]
        else:
            return []
        
        # Boost financial chunks
        chunk_scores = []
        for chunk in chunks:
            score = self._simple_similarity(question, chunk)
            if self._is_financial_chunk(chunk):
                score *= 1.5  # 50% boost for financial content
            chunk_scores.append((chunk, score))
        
        chunk_scores.sort(key=lambda x: x[1], reverse=True)
        return [chunk for chunk, _ in chunk_scores[:top_k]]
    
    async def chat_with_pdf(self, company_name: str, question: str, db_context: str = "", chat_history: list = None) -> str:
        """RAG chat with comprehensive context and conversation history"""
        
        if chat_history is None:
            chat_history = []
        try:
            # For financial questions, retrieve more chunks
            is_financial_query = any(term in question.lower() for term in 
                ['revenue', 'profit', 'expense', 'financial', 'income', 'loss', 'ebitda', 'margin', 'balance sheet'])
            
            top_k = 25 if is_financial_query else 15
            relevant_chunks = self._retrieve_relevant_chunks(company_name, question, top_k=top_k)
            
            if not relevant_chunks:
                return f"No document found for {company_name}."
            
            # For financial queries, add more financial chunks
            if is_financial_query:
                safe_name = company_name.replace(' ', '_')
                all_chunks = self.chunks_cache.get(safe_name, [])
                if not all_chunks and safe_name in self.vector_stores:
                    _, all_chunks = self.vector_stores[safe_name]
                
                # Add top financial chunks not already in results
                financial_chunks = [c for c in all_chunks if self._is_financial_chunk(c) and c not in relevant_chunks]
                print(f"[DEBUG] Retrieved: {len(relevant_chunks)}, Additional financial: {len(financial_chunks[:30])}")
                relevant_chunks.extend(financial_chunks[:30])  # Add top 30 financial chunks
            
            # Use max context: 128k tokens - 10k buffer = 118k tokens ≈ 470k chars
            context = "\n\n---\n\n".join(relevant_chunks)[:470000]
            print(f"[DEBUG] Final context: {len(context)} chars from {len(relevant_chunks)} chunks")
            
            prompt = f"""Question: {question}

Database Info:
{db_context[:400]}

Prospectus Content:
{context}

IMPORTANT:
- Extract ALL specific numbers, figures, and financial data from the Prospectus Content
- Look for patterns like: "Revenue: ₹X crore", "Profit: ₹Y crore", "FY 2023: ₹Z"
- If you find ANY numbers with crore/lakh/million near revenue/profit/expense keywords, extract them
- For numbers (retail quota, GMP, price, dates): Use Database Info ONLY
- When asked about buy/sell/hold recommendations, provide clear actionable advice
- If after thorough search you find NO financial figures, say: "The uploaded document appears to be incomplete or missing financial statements. Please ensure you've uploaded the complete RHP (Red Herring Prospectus) which contains audited financial data."
- Be specific and direct with actual figures when found

Answer:"""
            
            if not self.client:
                return "AI service not initialized."
            
            # Build messages with history
            messages = [{"role": "system", "content": "You are a financial analyst. Your PRIMARY task is to extract exact numbers and figures from financial documents. Search the entire content thoroughly. If you see ANY financial data (revenue, profit, expenses, assets, liabilities), extract and present it with exact figures. NEVER say 'data not provided' unless you've searched all content and found absolutely nothing. When asked for buy/sell/hold recommendations, provide clear actionable advice."}]
            
            # Add conversation history
            messages.extend(chat_history)
            
            # Add current question with context
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model="gpt4o",
                messages=messages,
                temperature=0.2,
                max_tokens=4000
            )
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"[RAG ERROR] {e}")
            return "Error analyzing document. Please try again."
    
    async def get_document_summary(self, company_name: str, db_context: str = "") -> str:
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
        
        return await self.chat_with_pdf(company_name, summary_question, db_context)
    
    async def analyze_risks(self, company_name: str, db_context: str = "") -> str:
        """Analyze risk factors from the document"""
        risk_question = """
        Analyze all risk factors mentioned in this IPO prospectus and provide:
        1. Top 5 most critical risks
        2. Financial risks (debt, cash flow, profitability)
        3. Market and competitive risks
        4. Regulatory and compliance risks
        5. Overall risk assessment and score (1-10)
        """
        
        return await self.chat_with_pdf(company_name, risk_question, db_context)
    
    def _extract_with_tables(self, pdf_path: str) -> str:
        """Extract text with table support"""
        text = ""
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        text += (page.extract_text() or "") + "\n"
                        for table in page.extract_tables():
                            for row in table:
                                if row:
                                    text += " | ".join([str(c) if c else "" for c in row]) + "\n"
                return text
            except:
                pass
        
        with open(pdf_path, 'rb') as f:
            for page in PyPDF2.PdfReader(f).pages:
                text += page.extract_text() + "\n"
        return text
    
    def _langchain_chunk(self, text: str) -> List[str]:
        """Table-aware semantic chunking"""
        import re
        
        # Detect table blocks (multiple consecutive lines with | separator)
        table_pattern = r'((?:.*\|.*\n){3,})'
        parts = re.split(table_pattern, text)
        
        chunks = []
        for part in parts:
            if not part.strip():
                continue
            
            # If it's a table (has | separators), keep it intact
            if '|' in part and part.count('\n') >= 3:
                # Add table as single chunk with context
                if len(part) > 2000:  # Split very large tables
                    table_lines = part.split('\n')
                    for i in range(0, len(table_lines), 30):
                        table_chunk = '\n'.join(table_lines[i:i+30])
                        if table_chunk.strip():
                            chunks.append(table_chunk)
                else:
                    chunks.append(part)
            else:
                # Regular text - use semantic chunking
                text_chunks = RecursiveCharacterTextSplitter(
                    chunk_size=1200,
                    chunk_overlap=250,
                    separators=["\n\n", "\n", ". ", " ", ""]
                ).split_text(part)
                chunks.extend(text_chunks)
        
        return chunks
