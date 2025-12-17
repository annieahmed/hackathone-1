from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from services.qdrant_service import QdrantService
from services.llm_service import LLMService
import logging

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Optional database import to avoid dependency issues during testing
try:
    from db.database import engine, get_db
    from db import models
    import db.models as db_models
    # Create database tables
    db_models.Base.metadata.create_all(bind=engine)
    DB_AVAILABLE = True
    logger.info("Database connection established")
except ImportError:
    logger.warning("Database dependencies not available, running in basic mode")
    DB_AVAILABLE = False

app = FastAPI(
    title="AI Book RAG Chatbot API",
    description="An API for retrieving and generating responses based on AI book content",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
try:
    qdrant_service = QdrantService()
    llm_service = LLMService()
    logger.info("Services initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize services: {str(e)}")
    raise

class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    threshold: Optional[float] = 0.7

class DocumentResponse(BaseModel):
    content: str
    score: float
    source: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[DocumentResponse]
    query: str

@app.get("/")
def read_root():
    return {"message": "AI Book RAG Chatbot API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/query", response_model=ChatResponse)
async def query_endpoint(request: QueryRequest):
    """
    Query the RAG system with a question and get a response based on book content.
    """
    try:
        # Search for relevant documents
        search_results = qdrant_service.search_documents(
            query=request.query,
            top_k=request.top_k,
            threshold=request.threshold
        )

        if not search_results:
            return ChatResponse(
                answer="I couldn't find any relevant information in the book to answer your question.",
                sources=[],
                query=request.query
            )

        # Generate response using LLM
        answer = llm_service.generate_response(
            query=request.query,
            context_list=search_results
        )

        # Format document responses
        sources = [
            DocumentResponse(
                content=result["content"],
                score=result["score"],
                source=result["source"]
            )
            for result in search_results
        ]

        return ChatResponse(
            answer=answer,
            sources=sources,
            query=request.query
        )
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)