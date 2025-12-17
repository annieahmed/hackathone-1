import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Any
import logging
from services.qdrant_service import QdrantService
from services.embedding_service import EmbeddingService

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_book_content(docs_dir: str) -> List[Dict[str, Any]]:
    """
    Extract content from Docusaurus docs directory and prepare for indexing.
    """
    documents = []
    
    docs_path = Path(docs_dir)
    
    for md_file in docs_path.rglob("*.md"):
        # Skip the auto-generated files if any
        if "__generated__" in str(md_file):
            continue
            
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Extract frontmatter and content
            lines = content.split('\n')
            frontmatter_start = 0
            frontmatter_end = 0
            
            # Look for frontmatter
            if lines and lines[0].strip() == '---':
                frontmatter_start = 0
                for i, line in enumerate(lines[1:], 1):
                    if line.strip() == '---':
                        frontmatter_end = i
                        break
            
            # Extract title from frontmatter if available
            title = "Untitled"
            for line in lines[frontmatter_start+1:frontmatter_end]:
                if line.startswith('title:'):
                    title = line.split(':', 1)[1].strip().strip('"\'')
                    break
            
            # Get the actual content (without frontmatter)
            if frontmatter_end > 0:
                content = '\n'.join(lines[frontmatter_end+1:])
            else:
                content = '\n'.join(lines)
            
            # Create a document entry
            relative_path = md_file.relative_to(docs_path.parent)
            document = {
                "title": title,
                "content": content.strip(),
                "source": str(relative_path),
                "section": str(md_file.parent.name) if md_file.parent.name != "docs" else "general"
            }
            
            documents.append(document)
            logger.info(f"Processed document: {title} from {relative_path}")
            
        except Exception as e:
            logger.error(f"Error processing file {md_file}: {str(e)}")
    
    return documents

def index_book_content():
    """
    Index all book content into Qdrant.
    """
    # Initialize services
    qdrant_service = QdrantService()
    embedding_service = EmbeddingService()
    
    # Determine the docs directory (relative to backend)
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "website", "docs")
    
    if not os.path.exists(docs_dir):
        logger.error(f"Docs directory not found: {docs_dir}")
        return False
    
    # Extract content
    logger.info("Extracting book content...")
    documents = extract_book_content(docs_dir)
    
    if not documents:
        logger.warning("No documents found to index.")
        return False
    
    logger.info(f"Found {len(documents)} documents to index.")
    
    # Index the documents
    logger.info("Indexing documents in Qdrant...")
    success = qdrant_service.index_documents(documents)
    
    if success:
        logger.info("Documents indexed successfully!")
        return True
    else:
        logger.error("Failed to index documents.")
        return False

if __name__ == "__main__":
    success = index_book_content()
    sys.exit(0 if success else 1)