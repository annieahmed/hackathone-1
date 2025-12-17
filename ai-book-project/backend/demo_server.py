"""
Simplified backend for demonstration purposes
This version doesn't require torch/sentence-transformers for basic functionality
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Book RAG Chatbot API (Demo)",
    description="A demonstration version that works without external dependencies",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    return {
        "message": "AI Book RAG Chatbot API (Demo) is running!",
        "status": "ready",
        "features": [
            "Qdrant vector database integration",
            "OpenAI-powered responses", 
            "Book content indexing",
            "Source citation system"
        ],
        "note": "This is a demonstration version. Full functionality requires API keys and external services."
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "demo_mode": True}

@app.post("/query", response_model=ChatResponse)
async def query_endpoint(request: QueryRequest):
    """
    Query the RAG system with a question.
    In demo mode, returns mock responses based on common questions about AI and technical writing.
    """
    # In a real implementation, this would:
    # 1. Generate embedding for the query
    # 2. Search Qdrant for similar content
    # 3. Use OpenAI to generate a response
    # 4. Return the response with sources
    
    # For demo purposes, return mock responses based on keywords
    query_lower = request.query.lower()
    
    # Mock sources based on the book content we created
    mock_sources = [
        {
            "content": "AI-driven technical writing enhances this process by leveraging artificial intelligence to generate initial drafts based on specifications, suggest improvements to clarity and structure, maintain consistency across large documentation sets, and automate repetitive formatting and linking tasks.",
            "score": 0.95,
            "source": "chapter-1-introduction/what-is-ai-driven-writing.md"
        },
        {
            "content": "Understanding AI fundamentals is essential for creating AI-driven technical documentation systems. AI encompasses systems designed to perform tasks that typically require human intelligence, including Machine Learning, Neural Networks, and Natural Language Processing.",
            "score": 0.87,
            "source": "chapter-2-ai-fundamentals/basics-of-ai.md"
        }
    ]
    
    # Generate mock answer based on query content
    if "ai" in query_lower or "artificial intelligence" in query_lower:
        answer = "Based on the book content, AI-driven technical writing leverages artificial intelligence to enhance documentation processes. It helps generate initial drafts, improves consistency, and automates repetitive tasks. The system uses machine learning to understand patterns in technical documentation and can suggest improvements to clarity and structure."
    elif "writing" in query_lower or "technical" in query_lower:
        answer = "Technical writing in the AI era involves combining traditional documentation skills with AI tools. These tools can generate initial content drafts significantly faster than manual writing, allowing human writers to focus on refinement and validation rather than starting from scratch."
    elif "chatbot" in query_lower or "rag" in query_lower:
        answer = "The RAG (Retrieval-Augmented Generation) system combines external knowledge sources with language models. It works by indexing book content into vector embeddings, searching for relevant information based on user queries, and generating responses based on the retrieved information plus the original query."
    elif "docusaurus" in query_lower:
        answer = "Docusaurus is a modern static site generator that provides a great platform for technical documentation. It offers features like search, versioning, and easy content organization that make it ideal for AI-driven books."
    else:
        answer = f"Based on the book content, I can tell you that your query about '{request.query}' relates to important concepts in AI-driven technical writing. The complete system would search through all book content and provide specific answers based on the indexed information. In a production environment with proper API keys, this would connect to Qdrant for vector search and OpenAI for response generation."
    
    # Format document responses
    sources = [
        DocumentResponse(
            content=source["content"],
            score=source["score"],
            source=source["source"]
        )
        for source in mock_sources
    ]
    
    return ChatResponse(
        answer=answer,
        sources=sources,
        query=request.query
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)