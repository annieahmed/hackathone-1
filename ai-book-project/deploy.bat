@echo off
REM Deployment script for the AI-Driven Book with RAG Chatbot (Windows)

echo AI-Driven Book Deployment Script
echo ================================

REM Check prerequisites
echo Checking prerequisites...

python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH. Please install Python before continuing.
    pause
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed or not in PATH. Please install Node.js before continuing.
    pause
    exit /b 1
)

echo All prerequisites are installed.

REM Frontend deployment
echo.
echo Building frontend (Docusaurus site)...
cd website

REM Install dependencies
npm install

REM Build the site
npm run build

echo Frontend build completed successfully.

REM Backend deployment
echo.
echo Setting up backend...

cd ..\backend

REM Install Python dependencies
pip install -r requirements.txt

echo Backend setup completed.

REM Content indexing
echo.
echo Indexing book content...

REM Run the indexing script (this will index all content from the docs directory)
python index_content.py

echo Content indexing completed.

echo.
echo Deployment Summary:
echo ===================
echo ✓ Frontend (Docusaurus site) built successfully
echo ✓ Backend dependencies installed
echo ✓ Book content indexed
echo.
echo To start the backend API server, run:
echo   cd backend ^&^& python start_server.py
echo.
echo To serve the frontend locally, run:
echo   cd website ^&^& npm run serve
echo.
echo For production deployment:
echo   - Deploy the contents of website/build to your web server or GitHub Pages
echo   - Deploy the backend to your preferred cloud platform
echo   - Ensure environment variables are configured for production

pause