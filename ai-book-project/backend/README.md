# AI Book RAG Chatbot Backend

This backend provides a RAG (Retrieval-Augmented Generation) system for the AI-driven book, allowing users to ask questions about the book content and receive AI-generated answers based on the indexed documentation.

## Features

- FastAPI-based REST API
- Qdrant vector database integration for semantic search
- OpenAI integration for response generation
- Embedding generation using sentence-transformers
- PostgreSQL support for metadata (optional)

## Prerequisites

- Python 3.8+
- An OpenAI API key (for production)
- Qdrant cloud account or local instance (for production)

## Installation

1. Clone the repository
2. Navigate to the backend directory:
   ```bash
   cd ai-book-project/backend
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file based on `.env.example`:
   ```bash
   cp .env.example .env
   ```
5. Fill in your API keys and configuration in the `.env` file

## Running the Application

1. To start the API server:
   ```bash
   python start_server.py
   ```
   Or directly with uvicorn:
   ```bash
   uvicorn main:app --reload
   ```

2. To index book content into the vector database:
   ```bash
   python index_content.py
   ```

3. The API will be available at: `http://localhost:8000`
4. API documentation will be available at: `http://localhost:8000/docs`

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `POST /query` - Query the RAG system

Example query:
```json
{
  "query": "What is AI-driven technical writing?",
  "top_k": 5,
  "threshold": 0.7
}
```

## Environment Variables

- `QDRANT_URL` - URL for Qdrant cloud instance
- `QDRANT_API_KEY` - API key for Qdrant cloud
- `OPENAI_API_KEY` - API key for OpenAI
- `DATABASE_URL` - PostgreSQL database URL (optional)
- `EMBEDDING_MODEL` - Model for generating embeddings (default: all-MiniLM-L6-v2)
- `COLLECTION_NAME` - Qdrant collection name (default: ai_book_content)
- `MAX_CONTEXT_LENGTH` - Maximum context length (default: 3000)

## Testing

Run the test script to verify basic functionality:
```bash
python test_rag.py
```

## Docker Deployment

To build and run with Docker:

1. Build the image:
   ```bash
   docker build -t ai-book-rag-backend .
   ```

2. Run the container:
   ```bash
   docker run -p 8000:8000 --env-file .env ai-book-rag-backend
   ```