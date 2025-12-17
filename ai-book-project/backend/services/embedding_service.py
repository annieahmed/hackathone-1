from typing import List, Dict, Any
import logging
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
        self.model = SentenceTransformer(EMBEDDING_MODEL)
    
    def encode(self, texts: List[str]) -> List[List[float]]:
        """Encode a list of texts into embeddings."""
        embeddings = self.model.encode(texts)
        # Convert to list of lists for JSON serialization
        return [embedding.tolist() for embedding in embeddings]
    
    def encode_single(self, text: str) -> List[float]:
        """Encode a single text into an embedding."""
        embedding = self.model.encode([text])
        return embedding[0].tolist()
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by this model."""
        # Create a dummy text to determine embedding size
        dummy_embedding = self.model.encode(["dummy"])
        return len(dummy_embedding[0])