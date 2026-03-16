"""Weaviate client for lease document storage and retrieval."""

import logging
from typing import List, Optional

import weaviate
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import MetadataQuery

from src.models.lease import DocumentChunk

logger = logging.getLogger(__name__)


class WeaviateLeaseDB:
    """Weaviate database client for lease documents."""
    
    COLLECTION_NAME = "LeaseDocuments"
    
    def __init__(self, url: str = "http://localhost:8080", api_key: Optional[str] = None):
        """Initialize Weaviate client."""
        self.url = url
        self.api_key = api_key
        self.client = None
        self._connect()
    
    def _connect(self):
        """Connect to Weaviate instance."""
        try:
            # Parse URL to extract host and port
            url = self.url.replace("http://", "").replace("https://", "")
            if ":" in url:
                host, port = url.split(":")
                port = int(port)
            else:
                host = url
                port = 8080
            
            if self.api_key:
                self.client = weaviate.connect_to_custom(
                    http_host=host,
                    http_port=port,
                    http_secure=False,
                    auth_credentials=weaviate.auth.AuthApiKey(self.api_key)
                )
            else:
                self.client = weaviate.connect_to_local(
                    host=host,
                    port=port
                )
            logger.info(f"Connected to Weaviate at {self.url}")
        except Exception as e:
            logger.error(f"Failed to connect to Weaviate: {e}")
            raise
    
    def create_collection(self):
        """Create LeaseDocuments collection if it doesn't exist."""
        try:
            if self.client.collections.exists(self.COLLECTION_NAME):
                logger.info(f"Collection {self.COLLECTION_NAME} already exists")
                return
            
            self.client.collections.create(
                name=self.COLLECTION_NAME,
                properties=[
                    Property(name="content", data_type=DataType.TEXT),
                    Property(name="section", data_type=DataType.TEXT),
                ],
                vectorizer_config=Configure.Vectorizer.text2vec_openai(),
            )
            logger.info(f"Created collection {self.COLLECTION_NAME}")
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise
    
    def ingest_documents(self, documents: List[dict]):
        """
        Ingest lease documents into Weaviate.
        
        Args:
            documents: List of dicts with 'content' and 'section' keys
        """
        try:
            collection = self.client.collections.get(self.COLLECTION_NAME)
            
            with collection.batch.dynamic() as batch:
                for doc in documents:
                    batch.add_object(
                        properties={
                            "content": doc["content"],
                            "section": doc["section"],
                        }
                    )
            
            logger.info(f"Ingested {len(documents)} documents")
        except Exception as e:
            logger.error(f"Failed to ingest documents: {e}")
            raise
    
    def hybrid_search(self, query: str, limit: int = 3) -> List[DocumentChunk]:
        """
        Perform hybrid search combining BM25 and vector search with RRF ranking.
        
        Args:
            query: Search query
            limit: Maximum number of results to return
            
        Returns:
            List of DocumentChunk objects ranked by RRF score
        """
        try:
            collection = self.client.collections.get(self.COLLECTION_NAME)
            
            # Perform hybrid search (BM25 + vector with RRF)
            response = collection.query.hybrid(
                query=query,
                limit=limit,
                return_metadata=MetadataQuery(score=True)
            )
            
            # Convert results to DocumentChunk objects
            chunks = []
            for obj in response.objects:
                chunk = DocumentChunk(
                    content=obj.properties["content"],
                    section=obj.properties["section"],
                    similarity_score=obj.metadata.score if obj.metadata.score else 0.0,
                    bm25_score=0.0,  # Weaviate doesn't expose individual scores
                    rrf_score=obj.metadata.score if obj.metadata.score else 0.0
                )
                chunks.append(chunk)
            
            logger.info(f"Hybrid search returned {len(chunks)} results")
            return chunks
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            raise
    
    def close(self):
        """Close Weaviate connection."""
        if self.client:
            self.client.close()
            logger.info("Closed Weaviate connection")
