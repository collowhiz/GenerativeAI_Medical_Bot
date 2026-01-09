# from sentence_transformers import SentenceTransformer
# import chromadb
# from typing import List, Dict, Optional
# import logging
# import requests
# from datetime import datetime
# import hashlib

# class MedicalRAGAgent:
#     """
#     Self-improving RAG agent that:
#     1. Tries vector recall first (fast)
#     2. Falls back to AI agent search (slow but learns)
#     3. Stores new knowledge for future recall
#     """
    
#     def __init__(self, llm_service=None):
#         # Embedding model
#         self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
#         # Vector store
#         self.client = chromadb.PersistentClient(path="./chroma_db")
#         self.collection = self.client.get_or_create_collection(
#             name="medical_knowledge",
#             metadata={"hnsw:space": "cosine"}  # Proper cosine distance
#         )
        
#         # LLM service for generation
#         self.llm = llm_service
        
#         # Confidence thresholds
#         self.VECTOR_RECALL_THRESHOLD = 0.85  # High similarity = use cached
#         self.MIN_ANSWER_LENGTH = 50  # Minimum chars for valid medical answer
        
#         logging.info("✅ RAG Agent initialized")
    
#     def query(self, user_query: str, use_agent: bool = True) -> Dict:
#         """
#         Main query method with fallback chain:
#         1. Try vector recall
#         2. If no good match, trigger AI agent search
#         3. Store result for future use
        
#         Returns:
#             {
#                 'answer': str,
#                 'source': str,  # 'cached' or 'agent' or 'none'
#                 'confidence': float,
#                 'sources': List[str],  # Traceable URLs/references
#                 'cached': bool
#             }
#         """
        
#         # Step 1: Try vector recall
#         recall_result = self._vector_recall(user_query)
        
#         if recall_result['confidence'] >= self.VECTOR_RECALL_THRESHOLD:
#             logging.info(f"✅ Vector recall HIT (conf: {recall_result['confidence']:.2f})")
#             return {
#                 'answer': recall_result['answer'],
#                 'source': 'cached',
#                 'confidence': recall_result['confidence'],
#                 'sources': recall_result['sources'],
#                 'cached': True
#             }
        
#         logging.info(f"⚠️ Vector recall MISS (conf: {recall_result['confidence']:.2f})")
        
#         # Step 2: Trigger AI agent search
#         if not use_agent:
#             return {
#                 'answer': None,
#                 'source': 'none',
#                 'confidence': 0.0,
#                 'sources': [],
#                 'cached': False
#             }
        
#         agent_result = self._ai_agent_search(user_query)
        
#         if agent_result['answer']:
#             # Step 3: Store for future recall
#             self._store_knowledge(
#                 query=user_query,
#                 answer=agent_result['answer'],
#                 sources=agent_result['sources']
#             )
            
#             logging.info(f"✅ AI Agent generated answer, stored for future recall")
#             return {
#                 'answer': agent_result['answer'],
#                 'source': 'agent',
#                 'confidence': agent_result['confidence'],
#                 'sources': agent_result['sources'],
#                 'cached': False
#             }
        
#         # No good answer found
#         return {
#             'answer': None,
#             'source': 'none',
#             'confidence': 0.0,
#             'sources': [],
#             'cached': False
#         }
    
#     def _vector_recall(self, query: str) -> Dict:
#         """
#         Search vector store for similar previous answers
        
#         Returns properly calibrated confidence using cosine similarity
#         """
#         # Generate query embedding
#         query_embedding = self.embedder.encode(query).tolist()
        
#         # Search ChromaDB
#         results = self.collection.query(
#             query_embeddings=[query_embedding],
#             n_results=1,
#             include=['documents', 'metadatas', 'distances']
#         )
        
#         # Check if we got results
#         if not results['documents'][0]:
#             return {
#                 'answer': None,
#                 'confidence': 0.0,
#                 'sources': []
#             }
        
#         # ChromaDB returns cosine DISTANCE (0 = identical, 2 = opposite)
#         # Convert to similarity: similarity = 1 - (distance / 2)
#         # This gives: 1.0 = perfect match, 0.0 = completely different
#         distance = results['distances'][0][0]
#         confidence = 1.0 - (distance / 2.0)
#         confidence = max(0.0, min(1.0, confidence))  # Clamp to [0, 1]
        
#         answer = results['documents'][0][0]
#         metadata = results['metadatas'][0][0]
#         sources = metadata.get('sources', '').split('||') if metadata.get('sources') else []
        
#         return {
#             'answer': answer,
#             'confidence': confidence,
#             'sources': sources
#         }
    
#     def _ai_agent_search(self, query: str) -> Dict:
#         """
#         AI Agent that:
#         1. Searches OpenFDA for drug info (if relevant)
#         2. Searches web for general medical questions
#         3. Synthesizes answer with LLM
#         4. Returns answer with traceable sources
#         """
#         sources = []
#         context_chunks = []
        
#         # Check if query is about a specific drug
#         drug_name = self._extract_drug_name(query)
#         if drug_name:
#             # Search OpenFDA
#             fda_data = self._search_openfda(drug_name)
#             if fda_data:
#                 context_chunks.append(fda_data['summary'])
#                 sources.append(f"FDA: {drug_name}")
        
#         # Search web for additional context
#         web_results = self._search_web(query)
#         if web_results:
#             context_chunks.extend(web_results['snippets'])
#             sources.extend(web_results['sources'])
        
#         # If no context found, return None
#         if not context_chunks:
#             return {
#                 'answer': None,
#                 'confidence': 0.0,
#                 'sources': []
#             }
        
#         # Synthesize answer with LLM
#         combined_context = "\n\n".join(context_chunks)
        
#         prompt = f"""You are a medical assistant. Answer this question using ONLY the provided context.
# Include source citations where appropriate.

# Context:
# {combined_context}

# Question: {query}

# Answer (cite sources):"""
        
#         try:
#             if self.llm:
#                 answer = self.llm.generate(prompt, max_tokens=500)
                
#                 # Validate answer quality
#                 if len(answer) < self.MIN_ANSWER_LENGTH:
#                     return {
#                         'answer': None,
#                         'confidence': 0.0,
#                         'sources': []
#                     }
                
#                 return {
#                     'answer': answer,
#                     'confidence': 0.8,  # Agent-generated = medium confidence
#                     'sources': sources
#                 }
#             else:
#                 # No LLM available, return raw context
#                 return {
#                     'answer': combined_context[:500],
#                     'confidence': 0.6,
#                     'sources': sources
#                 }
        
#         except Exception as e:
#             logging.error(f"LLM generation error: {e}")
#             return {
#                 'answer': None,
#                 'confidence': 0.0,
#                 'sources': []
#             }
    
#     def _store_knowledge(self, query: str, answer: str, sources: List[str]):
#         """
#         Store new knowledge in vector DB for future recall
        
#         Chunks answer if too long, stores with metadata
#         """
#         # Generate unique ID
#         chunk_id = hashlib.md5(f"{query}{answer}".encode()).hexdigest()
        
#         # Generate embedding
#         embedding = self.embedder.encode(answer).tolist()
        
#         # Prepare metadata
#         metadata = {
#             'query': query,
#             'sources': '||'.join(sources),  # Store as delimited string
#             'timestamp': datetime.utcnow().isoformat(),
#             'answer_length': len(answer)
#         }
        
#         # Store in ChromaDB
#         try:
#             self.collection.add(
#                 ids=[chunk_id],
#                 embeddings=[embedding],
#                 documents=[answer],
#                 metadatas=[metadata]
#             )
#             logging.info(f"📚 Stored knowledge: {chunk_id[:8]}...")
#         except Exception as e:
#             logging.error(f"Failed to store knowledge: {e}")
    
#     def _search_openfda(self, drug_name: str) -> Optional[Dict]:
#         """Search OpenFDA for drug information"""
#         url = f"https://api.fda.gov/drug/label.json?search=openfda.brand_name:{drug_name}&limit=1"
        
#         try:
#             response = requests.get(url, timeout=5)
#             if response.status_code == 200:
#                 data = response.json()
#                 if 'results' in data and len(data['results']) > 0:
#                     result = data['results'][0]
                    
#                     # Extract key information
#                     summary = f"Drug: {drug_name}\n\n"
                    
#                     if 'warnings' in result:
#                         summary += f"Warnings: {result['warnings'][0][:300]}...\n\n"
                    
#                     if 'adverse_reactions' in result:
#                         summary += f"Adverse Reactions: {result['adverse_reactions'][0][:300]}..."
                    
#                     return {'summary': summary}
            
#             return None
        
#         except Exception as e:
#             logging.error(f"OpenFDA error: {e}")
#             return None
    
#     def _search_web(self, query: str, max_results: int = 3) -> Optional[Dict]:
#         """
#         Search web using DuckDuckGo (free, no API key)
        
#         Returns snippets and source URLs
#         """
#         try:
#             from duckduckgo_search import DDGS
            
#             ddgs = DDGS()
#             results = ddgs.text(
#                 f"{query} medical information",
#                 max_results=max_results
#             )
            
#             snippets = []
#             sources = []
            
#             for result in results:
#                 snippets.append(f"{result['title']}: {result['body']}")
#                 sources.append(result['href'])
            
#             return {
#                 'snippets': snippets,
#                 'sources': sources
#             }
        
#         except Exception as e:
#             logging.error(f"Web search error: {e}")
#             return None
    
#     def _extract_drug_name(self, query: str) -> Optional[str]:
#         """Extract potential drug name from query"""
#         drug_keywords = ['adverse', 'side effect', 'reaction', 'drug', 'medication']
        
#         if any(keyword in query.lower() for keyword in drug_keywords):
#             words = query.lower().split()
#             for i, word in enumerate(words):
#                 if word in ['for', 'of', 'about', 'on'] and i+1 < len(words):
#                     return words[i+1].strip('?.,')
        
#         return None
    
#     def get_stats(self) -> Dict:
#         """Get RAG statistics"""
#         try:
#             count = self.collection.count()
#             return {
#                 'stored_chunks': count,
#                 'embedding_model': 'all-MiniLM-L6-v2',
#                 'vector_db': 'ChromaDB',
#                 'recall_threshold': self.VECTOR_RECALL_THRESHOLD
#             }
#         except:
#             return {'error': 'Could not retrieve stats'}