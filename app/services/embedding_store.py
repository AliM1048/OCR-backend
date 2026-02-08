from typing import List, Dict
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from app.config import CHROMA_PATH, EMBEDDING_MODEL


class EmbeddingStore:
    """Singleton class for managing embeddings and vector database"""
    
    _instance = None
    _model = None
    _client = None
    _collection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingStore, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize embedding model and ChromaDB client"""
        # Load embedding model
        self._model = SentenceTransformer(EMBEDDING_MODEL)
        
        # Initialize ChromaDB with persistent storage
        self._client = chromadb.PersistentClient(
            path=CHROMA_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self._collection = self._client.get_or_create_collection(
            name="pdf_chunks",
            metadata={"hnsw:space": "cosine"}
        )
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        return self._model.encode(text).tolist()
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        return self._model.encode(texts).tolist()
    
    def add_chunks(
        self,
        chunks: List[Dict[str, any]],
        document_id: str,
        filename: str
    ):
        """
        Add chunks to vector database.
        
        Args:
            chunks: List of chunk dictionaries with text, page_number, chunk_index
            document_id: Document UUID
            filename: Document filename
        """
        if not chunks:
            return
        
        # Prepare data for ChromaDB
        ids = []
        documents = []
        metadatas = []
        
        for chunk in chunks:
            chunk_id = f"{document_id}:{chunk['page_number']}:{chunk['chunk_index']}"
            ids.append(chunk_id)
            documents.append(chunk["text"])
            metadatas.append({
                "document_id": document_id,
                "filename": filename,
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"]
            })
        
        # Add to collection
        self._collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
    
    def query_similar(
        self,
        query_text: str,
        k: int = 5
    ) -> List[Dict[str, any]]:
        """
        Query for similar chunks.
        
        Args:
            query_text: Query string
            k: Number of results to return
            
        Returns:
            List of results with metadata and scores
        """
        results = self._collection.query(
            query_texts=[query_text],
            n_results=k
        )
        
        # Format results
        formatted_results = []
        
        if results["ids"] and len(results["ids"][0]) > 0:
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "document_id": results["metadatas"][0][i]["document_id"],
                    "filename": results["metadatas"][0][i]["filename"],
                    "page_number": results["metadatas"][0][i]["page_number"],
                    "chunk_index": results["metadatas"][0][i]["chunk_index"],
                    "text": results["documents"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else 0.0
                })
        
        return formatted_results
    
    def delete_document_chunks(self, document_id: str):
        """Delete all chunks for a document"""
        # Query for all chunks of this document
        results = self._collection.get(
            where={"document_id": document_id}
        )
        
        if results["ids"]:
            self._collection.delete(ids=results["ids"])


# Create singleton instance
embedding_store = EmbeddingStore()
