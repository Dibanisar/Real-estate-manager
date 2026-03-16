"""ChromaDB client for lease document storage and retrieval."""

import logging
from typing import List, Optional
import os

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

from src.models.lease import DocumentChunk

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class ChromaDBLeaseDB:
    """ChromaDB database client for lease documents."""
    
    COLLECTION_NAME = "lease_documents"
    
    def __init__(self, persist_directory: str = "./chroma_db", api_key: Optional[str] = None):
        """
        Initialize ChromaDB client.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            api_key: OpenAI API key for embeddings
        """
        self.persist_directory = persist_directory
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.client = None
        self.collection = None
        self._connect()
    
    def _connect(self):
        """Connect to ChromaDB instance."""
        try:
            # Initialize ChromaDB client with persistence
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Set up OpenAI embedding function
            # ChromaDB's OpenAI function looks for OPENAI_API_KEY by default
            if not self.api_key:
                raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY in .env file")
            
            self.embedding_function = embedding_functions.OpenAIEmbeddingFunction(
                api_key=self.api_key,
                model_name="text-embedding-3-small",
                api_key_env_var=None  # Disable env var check since we're passing key directly
            )
            
            logger.info(f"Connected to ChromaDB at {self.persist_directory}")
        except Exception as e:
            logger.error(f"Failed to connect to ChromaDB: {e}")
            raise
    
    def create_collection(self):
        """Create LeaseDocuments collection if it doesn't exist."""
        try:
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.COLLECTION_NAME,
                embedding_function=self.embedding_function,
                metadata={"description": "Lease documents and sections"}
            )
            logger.info(f"Collection {self.COLLECTION_NAME} ready")
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise
    
    @observe(as_type="span", name="chromadb_ingest_documents")
    def ingest_documents(self, documents: List[dict]):
        """
        Ingest lease documents into ChromaDB.
        
        Args:
            documents: List of dicts with 'content' and 'section' keys
        """
        try:
            if not self.collection:
                self.create_collection()
            
            # Prepare data for ChromaDB
            ids = [f"doc_{i}" for i in range(len(documents))]
            contents = [doc["content"] for doc in documents]
            metadatas = [{"section": doc["section"]} for doc in documents]
            
            # Add documents to collection
            self.collection.add(
                ids=ids,
                documents=contents,
                metadatas=metadatas
            )
            
            logger.info(f"Ingested {len(documents)} documents")
        except Exception as e:
            logger.error(f"Failed to ingest documents: {e}")
            raise
    
    @observe(as_type="span", name="chromadb_hybrid_search")
    def hybrid_search(self, query: str, limit: int = 3) -> List[DocumentChunk]:
        """
        Perform semantic search using ChromaDB.
        
        Note: ChromaDB doesn't have built-in hybrid search like Weaviate,
        but provides excellent semantic search with embeddings.
        
        Args:
            query: Search query
            limit: Maximum number of results to return
            
        Returns:
            List of DocumentChunk objects ranked by similarity
        """
        try:
            if not self.collection:
                self.create_collection()
            
            # Perform semantic search
            results = self.collection.query(
                query_texts=[query],
                n_results=limit,
                include=["documents", "metadatas", "distances"]
            )
            
            # Convert results to DocumentChunk objects
            chunks = []
            if results and results["documents"] and results["documents"][0]:
                for i in range(len(results["documents"][0])):
                    # ChromaDB returns distances (lower is better), convert to similarity score
                    distance = results["distances"][0][i]
                    similarity_score = 1.0 / (1.0 + distance)  # Convert distance to similarity
                    
                    chunk = DocumentChunk(
                        content=results["documents"][0][i],
                        section=results["metadatas"][0][i]["section"],
                        similarity_score=similarity_score,
                        bm25_score=0.0,  # ChromaDB doesn't expose BM25 separately
                        rrf_score=similarity_score
                    )
                    chunks.append(chunk)
            
            logger.info(f"Semantic search returned {len(chunks)} results")
            return chunks
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    def close(self):
        """Close ChromaDB connection."""
        # ChromaDB PersistentClient doesn't need explicit closing
        logger.info("ChromaDB session ended")
    
    def reset(self):
        """Reset/delete the collection (useful for testing)."""
        try:
            if self.collection:
                self.client.delete_collection(name=self.COLLECTION_NAME)
                logger.info(f"Deleted collection {self.COLLECTION_NAME}")
                self.collection = None
        except Exception as e:
            logger.error(f"Failed to reset collection: {e}")
            raise
