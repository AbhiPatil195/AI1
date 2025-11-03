"""Long-term vector database for RAG and persistent knowledge"""

from typing import List, Dict, Any, Optional
from loguru import logger
import os


class VectorStore:
    """Vector database for long-term memory and RAG"""
    
    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or os.getenv("CHROMA_PERSIST_DIR", "./data/chroma")
        self.client = None
        self.collection = None
        logger.info(f"VectorStore initialized (persist_dir: {self.persist_dir})")
    
    async def initialize(self):
        """Initialize vector database connection"""
        try:
            import chromadb
            self.client = chromadb.PersistentClient(path=self.persist_dir)
            collection_name = os.getenv("CHROMA_COLLECTION_NAME", "research_hub")
            self.collection = self.client.get_or_create_collection(name=collection_name)
            logger.info(f"Connected to collection: {collection_name}")
        except ImportError:
            logger.warning("ChromaDB not installed, vector store disabled")
    
    async def upsert_document(self, doc_id: str, content: str, metadata: Dict):
        """Store document with embeddings"""
        if not self.collection:
            await self.initialize()
        
        if self.collection:
            self.collection.add(
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id]
            )
            logger.info(f"Document upserted: {doc_id}")
    
    async def query(self, query: str, filters: Optional[Dict] = None, top_k: int = 5) -> List[Dict]:
        """Semantic search over stored documents"""
        if not self.collection:
            await self.initialize()
        
        if self.collection:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=filters
            )
            
            documents = []
            for i, doc in enumerate(results['documents'][0]):
                documents.append({
                    "content": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results['distances'] else 0
                })
            
            logger.info(f"Query returned {len(documents)} results")
            return documents
        
        return []
    
    async def store_verified_snippet(self, snippet: str, source: str, confidence: float):
        """Store a verified snippet for future use"""
        await self.upsert_document(
            doc_id=f"verified_{hash(snippet)}",
            content=snippet,
            metadata={
                "type": "verified_snippet",
                "source": source,
                "confidence": confidence
            }
        )
    
    async def retrieve_user_preferences(self) -> Dict:
        """Retrieve stored user preferences"""
        results = await self.query("user preferences", filters={"type": "preference"}, top_k=10)
        prefs = {}
        for r in results:
            if "key" in r["metadata"]:
                prefs[r["metadata"]["key"]] = r["content"]
        return prefs
