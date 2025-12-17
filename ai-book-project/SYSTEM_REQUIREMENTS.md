# AI-Driven Book - System Requirements and Setup Guide

## Prerequisites

### Python Dependencies
The system requires these Python packages:
- fastapi==0.104.1
- uvicorn[standard]==0.24.0
- pydantic==2.5.0
- python-dotenv==1.0.0
- openai==1.3.8
- qdrant-client==1.8.0
- python-multipart==0.0.6
- psycopg2-binary
- sqlalchemy==2.0.23
- tiktoken==0.5.2
- sentence-transformers==2.2.2
- torch (for sentence-transformers)

### External Services Required
1. **Qdrant Vector Database** (Cloud instance or local)
2. **OpenAI API Key** (For response generation)
3. **PostgreSQL Database** (Optional, for metadata storage)

## Installation Process

### 1. Environment Setup
```bash
cd ai-book-project/backend
pip install -r requirements.txt
```

### 2. Configuration
Create `.env` file with:
```
QDRANT_URL=your-qdrant-cluster-url.qdrant.tech
QDRANT_API_KEY=your-qdrant-api-key
OPENAI_API_KEY=your-openai-api-key
DATABASE_URL=postgresql://username:password@host:port/database
COLLECTION_NAME=ai_book_content
EMBEDDING_MODEL=all-MiniLM-L6-v2
MAX_CONTEXT_LENGTH=3000
```

### 3. Qdrant Setup
You need to have Qdrant running:
- Option A: Use Qdrant Cloud (https://cloud.qdrant.io/)
- Option B: Run locally with Docker: `docker run -p 6333:6333 qdrant/qdrant`

### 4. Content Indexing
Run the indexing script to load book content into Qdrant:
```bash
python index_content.py
```

### 5. Starting the Server
```bash
python start_server.py
```

## Why the System May Not Run

1. **Missing API Keys**: You need valid Qdrant and OpenAI API keys
2. **Missing PyTorch**: The sentence-transformers library requires PyTorch, which may not be available
3. **Qdrant Not Running**: The vector database must be accessible
4. **Python Environment**: Some packages may not be compatible with your Python version

## Running in Test Mode

You can run the system in test mode by setting mock responses. The LLM service already handles this - if no OPENAI_API_KEY is provided, it returns mock responses for testing.

## Troubleshooting

If you encounter issues:

1. Check that all environment variables are set
2. Verify Qdrant is accessible at the specified URL
3. Install PyTorch: `pip install torch`
4. Run dependency checks: `python test_rag.py`

## Docker Deployment

For easier setup, you can use Docker Compose:
```bash
docker-compose up
```

This will start both the backend and Qdrant services automatically.