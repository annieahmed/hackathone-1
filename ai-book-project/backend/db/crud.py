from sqlalchemy.orm import Session
from db.models import User, Conversation, Message, DocumentChunk
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

# User operations
def create_user(db: Session, email: str, hashed_password: str) -> User:
    """Create a new user."""
    db_user = User(email=email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()

# Conversation operations
def create_conversation(db: Session, user_id: int, title: str) -> Conversation:
    """Create a new conversation."""
    db_conversation = Conversation(user_id=user_id, title=title)
    db.add(db_conversation)
    db.commit()
    db.refresh(db_conversation)
    return db_conversation

def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
    """Get a conversation by ID."""
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()

def get_user_conversations(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Conversation]:
    """Get all conversations for a user."""
    return db.query(Conversation).filter(Conversation.user_id == user_id).offset(skip).limit(limit).all()

# Message operations
def create_message(db: Session, conversation_id: int, role: str, content: str) -> Message:
    """Create a new message in a conversation."""
    db_message = Message(conversation_id=conversation_id, role=role, content=content)
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

def get_conversation_messages(db: Session, conversation_id: int) -> List[Message]:
    """Get all messages in a conversation."""
    return db.query(Message).filter(Message.conversation_id == conversation_id).all()

# Document operations
def create_document_chunk(db: Session, source_document: str, chunk_text: str, chunk_index: int, embedding_id: Optional[str] = None) -> DocumentChunk:
    """Create a document chunk record."""
    db_chunk = DocumentChunk(
        source_document=source_document,
        chunk_text=chunk_text,
        chunk_index=chunk_index,
        embedding_id=embedding_id
    )
    db.add(db_chunk)
    db.commit()
    db.refresh(db_chunk)
    return db_chunk

def get_document_chunks(db: Session, source_document: str) -> List[DocumentChunk]:
    """Get all chunks for a specific source document."""
    return db.query(DocumentChunk).filter(DocumentChunk.source_document == source_document).all()

def get_all_document_chunks(db: Session) -> List[DocumentChunk]:
    """Get all document chunks."""
    return db.query(DocumentChunk).all()