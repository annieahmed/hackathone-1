# AI-Driven Book with RAG Chatbot

This project creates a complete AI-driven book using Docusaurus, enhanced with an embedded RAG (Retrieval-Augmented Generation) chatbot. The system allows readers to ask questions about the book content and receive AI-generated answers based on the indexed documentation.

## Features

- **Docusaurus-based Book**: Professional documentation site with organized content structure
- **RAG Chatbot**: AI assistant that can answer questions based on book content
- **Qdrant Integration**: Vector database for semantic search capabilities
- **FastAPI Backend**: Robust API for RAG functionality
- **GitHub Pages Deployment**: Easy deployment of the frontend book site
- **Modular Architecture**: Separation of frontend and backend services

## Architecture

The system consists of two main components:

### Frontend (Docusaurus Book)
- Built with Docusaurus for professional documentation
- Organized as chapters and lessons with proper navigation
- Embedded chatbot interface for interactive Q&A
- Deployed to GitHub Pages

### Backend (RAG API)
- FastAPI-based REST API
- Qdrant vector database for semantic search
- OpenAI integration for response generation
- Content indexing capabilities
- PostgreSQL support for metadata (optional)

## Getting Started

### Prerequisites
- Node.js 16+ for the Docusaurus site
- Python 3.8+ for the backend
- Docker (optional, for containerized deployment)

### Frontend Setup
1. Navigate to the website directory:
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
4. The site will be available at `http://localhost:3000`

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd ai-book-project/backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file based on `.env.example`
4. Start the API server:
   ```bash
   python start_server.py
   ```
5. The API will be available at `http://localhost:8000`

### Content Indexing
1. After setting up both frontend and backend, index the book content:
   ```bash
   cd ai-book-project/backend
   python index_content.py
   ```

## Deployment

### Frontend (GitHub Pages)
The site is configured for GitHub Pages deployment using GitHub Actions:
1. Push your changes to the `main` branch
2. The workflow in `.github/workflows/deploy.yml` will automatically build and deploy the site
3. The site will be available at `https://<your-username>.github.io/<repository-name>`

### Backend (Self-hosted)
For the backend API, you can:

1. **Use Docker Compose**:
   ```bash
   cd ai-book-project
   docker-compose up -d
   ```

2. **Deploy to a cloud platform** like:
   - AWS, GCP, or Azure
   - Railway, Heroku, or similar platforms
   - Kubernetes cluster

## Configuration

### Environment Variables for Backend
Set these in your `.env` file:

- `QDRANT_URL`: URL for Qdrant cloud instance (for production)
- `QDRANT_API_KEY`: API key for Qdrant cloud
- `OPENAI_API_KEY`: API key for OpenAI
- `DATABASE_URL`: PostgreSQL database URL (optional)
- `COLLECTION_NAME`: Qdrant collection name (default: ai_book_content)

### Updating Book Content
1. Edit or add Markdown files in `ai-book-project/website/docs/`
2. Update the sidebar configuration in `ai-book-project/website/sidebars.js`
3. Rebuild and redeploy the site

## Development

### Adding New Content
1. Create new Markdown files in the appropriate chapter directories
2. Update `sidebars.js` to include the new content in navigation
3. Restart the development server to see changes

### Extending the Chatbot
The chatbot is built with React and can be found in `ai-book-project/website/src/components/chatbot/`
- `Chatbot.js`: Main component
- `Chatbot.css`: Styling
- `useChatbot.js`: Custom hook for chat functionality

### API Endpoints
The backend API provides these key endpoints:
- `GET /`: Health check
- `GET /health`: Health status
- `POST /query`: Query the RAG system for answers

## Troubleshooting

1. **Chatbot not connecting to backend**: Check that the backend is running and the URL in the frontend component matches
2. **Content not appearing in search**: Ensure content has been properly indexed using `index_content.py`
3. **API errors**: Verify all required environment variables are set

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).