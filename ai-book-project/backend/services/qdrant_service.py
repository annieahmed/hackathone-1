from typing import List, Dict, Any
import logging
from qdrant_client import QdrantClient
from qdrant_client.http import models
from config import QDRANT_URL, QDRANT_API_KEY, COLLECTION_NAME
from services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)

class QdrantService:
    def __init__(self):
        # Initialize Qdrant client
        if QDRANT_URL and QDRANT_API_KEY:
            # Cloud connection
            self.client = QdrantClient(
                url=QDRANT_URL,
                api_key=QDRANT_API_KEY,
                prefer_grpc=True
            )
        else:
            # Local connection for development
            self.client = QdrantClient(host='localhost', port=6333)
        
        self.embedding_service = EmbeddingService()
        self.collection_name = COLLECTION_NAME
        
        # Ensure collection exists
        self._ensure_collection_exists()
    
    def _ensure_collection_exists(self):
        """Check if collection exists and create it if it doesn't."""
        try:
            collections = self.client.get_collections()
            collection_names = [collection.name for collection in collections.collections]
            
            if self.collection_name not in collection_names:
                logger.info(f"Creating collection: {self.collection_name}")
                
                # Get embedding dimension
                embedding_size = self.embedding_service.get_embedding_dimension()
                
                # Create collection with vector configuration
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=embedding_size,
                        distance=models.Distance.COSINE
                    )
                )
                
                logger.info(f"Collection {self.collection_name} created successfully.")
            else:
                logger.info(f"Collection {self.collection_name} already exists.")
        except Exception as e:
            logger.error(f"Error checking/creating collection: {str(e)}")
            raise
    
    def index_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """Index documents into the Qdrant collection."""
        try:
            # Prepare points for insertion
            points = []
            for i, doc in enumerate(documents):
                text = doc.get("content", "")
                embedding = self.embedding_service.encode_single(text)
                
                point = models.PointStruct(
                    id=i,
                    vector=embedding,
                    payload={
                        "content": text,
                        "source": doc.get("source", ""),
                        "title": doc.get("title", ""),
                        "section": doc.get("section", "")
                    }
                )
                points.append(point)
            
            # Upload points to Qdrant
            self.client.upload_points(
                collection_name=self.collection_name,
                points=points
            )
            
            logger.info(f"Indexed {len(points)} documents in Qdrant collection {self.collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error indexing documents: {str(e)}")
            return False
    
    def search_documents(self, query: str, top_k: int = 5, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Search for similar documents based on the query."""
        try:
            query_embedding = self.embedding_service.encode_single(query)
            
            # Perform search with threshold
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                score_threshold=threshold
            )
            
            # Format results
            results = []
            for hit in search_results:
                result = {
                    "content": hit.payload["content"],
                    "score": hit.score,
                    "source": hit.payload["source"],
                    "title": hit.payload["title"],
                    "section": hit.payload["section"]
                }
                results.append(result)
            
            logger.info(f"Found {len(results)} documents for query: {query[:50]}...")
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Retrieve all documents from the collection (for debugging/testing)."""
        try:
            records, _ = self.client.scroll(
                collection_name=self.collection_name,
                limit=10000  # Adjust limit as needed
            )
            
            documents = []
            for record in records:
                doc = {
                    "id": record.id,
                    "content": record.payload["content"],
                    "source": record.payload["source"],
                    "title": record.payload["title"],
                    "section": record.payload["section"]
                }
                documents.append(doc)
            
            return documents
        except Exception as e:
            logger.error(f"Error retrieving all documents: {str(e)}")
            return []