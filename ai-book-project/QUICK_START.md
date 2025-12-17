# Quick Start Guide for AI-Driven Book

## Running the System

### For Frontend (Docusaurus Book):
1. Open a terminal and navigate to the website directory:
   ```bash
   cd ai-book-project/website
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

4. The book will be available at http://localhost:3000

### For Backend (RAG API - Requires Configuration):
1. Navigate to the backend directory:
   ```bash
   cd ai-book-project/backend
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install PyTorch (required for sentence-transformers):
   ```bash
   pip install torch
   ```

4. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Add your Qdrant and OpenAI credentials (or skip for mock responses)

5. Start the API:
   ```bash
   python start_server.py
   ```

### Development Mode (No External Dependencies):
If you want to develop without external services:

1. The backend will work with mock responses if you don't set OPENAI_API_KEY
2. The system will use local Qdrant if QDRANT_URL is not set
3. You can use the frontend chatbot to see the UI even without backend connection

## Testing the System:

1. Run the test script to verify basic functionality:
   ```bash
   cd ai-book-project/backend
   python test_rag.py
   ```

2. To check the API endpoints:
   - Health: `GET http://localhost:8000/health`
   - API docs: `http://localhost:8000/docs`

## Common Issues and Solutions:

1. **"Module not found" errors**: Run `pip install -r requirements.txt` again
2. **PyTorch not found**: Install with `pip install torch`
3. **Qdrant connection errors**: Ensure Qdrant is running or configure cloud access
4. **Frontend not loading**: Run `npm install` in the website directory
5. **Port already in use**: Change port in start_server.py or terminate other processes

## Alternative Quick Test:

To see the frontend book interface immediately:
1. Navigate to ai-book-project/website
2. Run `npm install` (if not done already)
3. Run `npm start`
4. Your browser will open to the book interface
5. The chatbot button will appear on all pages (though it needs the backend to function)