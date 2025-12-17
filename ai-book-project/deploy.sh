#!/bin/bash
# Deployment script for the AI-Driven Book with RAG Chatbot

set -e  # Exit on any error

echo "AI-Driven Book Deployment Script"
echo "=================================="

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "Checking prerequisites..."

if ! command_exists node; then
    echo "Error: Node.js is not installed. Please install Node.js before continuing."
    exit 1
fi

if ! command_exists npm; then
    echo "Error: npm is not installed. Please install npm before continuing."
    exit 1
fi

if ! command_exists python3; then
    echo "Error: Python 3 is not installed. Please install Python 3 before continuing."
    exit 1
fi

if ! command_exists pip; then
    echo "Error: pip is not installed. Please install pip before continuing."
    exit 1
fi

echo "All prerequisites are installed."

# Frontend deployment
echo ""
echo "Building frontend (Docusaurus site)..."
cd website

# Install dependencies
npm install

# Build the site
npm run build

echo "Frontend build completed successfully."

# Backend deployment
echo ""
echo "Setting up backend..."

cd ../backend

# Install Python dependencies
pip install -r requirements.txt

echo "Backend setup completed."

# Content indexing
echo ""
echo "Indexing book content..."

# Run the indexing script (this will index all content from the docs directory)
python index_content.py

echo "Content indexing completed."

echo ""
echo "Deployment Summary:"
echo "==================="
echo "✓ Frontend (Docusaurus site) built successfully"
echo "✓ Backend dependencies installed"
echo "✓ Book content indexed"
echo ""
echo "To start the backend API server, run:"
echo "  cd backend && python start_server.py"
echo ""
echo "To serve the frontend locally, run:"
echo "  cd website && npm run serve"
echo ""
echo "For production deployment:"
echo "  - Deploy the contents of website/build to your web server or GitHub Pages"
echo "  - Deploy the backend to your preferred cloud platform"
echo "  - Ensure environment variables are configured for production"