"""
Chat message repository implementation using SQLAlchemy ORM.

This module provides the concrete implementation of IChatRepository
that persists chat messages to the database using SQLAlchemy ORM.

It handles:
- Saving individual chat messages
- Retrieving session chat history
- Deleting entire session histories
- Message ordering by timestamp

Author: E-Commerce Chat AI Project
"""

from typing import List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc

from src.domain.entities import ChatMessage
from src.domain.repositories import IChatRepository
from src.infrastructure.db.models import ChatMemoryModel


class SQLChatRepository(IChatRepository):
    """
    SQL implementation of the Chat message repository.
    
    Uses SQLAlchemy ORM to persist and retrieve ChatMessage entities
    from the database. Manages conversation history by session.
    
    Attributes:
        db (Session): SQLAlchemy database session for ORM operations
    """
    
    def __init__(self, db: Session):
        """
        Initialize the repository with a database session.
        
        Args:
            db (Session): SQLAlchemy database session
        """
        self.db = db
    
    def save_message(self, session_id: str, message: ChatMessage) -> ChatMessage:
        """
        Save a single chat message to the database.
        
        Stores the message in the chat_memory table associated with the session.
        
        Args:
            session_id (str): Unique conversation session identifier
            message (ChatMessage): ChatMessage entity to save
            
        Returns:
            ChatMessage: The saved message (may have database-generated ID)
        """
        # Create ORM model from domain entity
        message_model = ChatMemoryModel(
            session_id=session_id,
            role=message.role,
            message=message.message,
            timestamp=message.timestamp or datetime.utcnow()
        )
        
        # Add to database
        self.db.add(message_model)
        self.db.commit()
        self.db.refresh(message_model)
        
        # Convert back to domain entity
        return self._model_to_entity(message_model)
    
    def get_messages_by_session(self, session_id: str) -> List[ChatMessage]:
        """
        Retrieve all messages for a specific chat session.
        
        Returns messages ordered from oldest to newest (ascending timestamp).
        
        Args:
            session_id (str): Unique conversation session identifier
            
        Returns:
            List[ChatMessage]: All messages in the session, ordered by timestamp
        """
        message_models = self.db.query(ChatMemoryModel).filter(
            ChatMemoryModel.session_id == session_id
        ).order_by(ChatMemoryModel.timestamp.asc()).all()
        
        return [self._model_to_entity(model) for model in message_models]
    
    def get_recent_messages(self, session_id: str, limit: int = 6) -> List[ChatMessage]:
        """
        Retrieve the most recent N messages from a chat session.
        
        Useful for maintaining conversational context without loading entire history.
        
        Args:
            session_id (str): Unique conversation session identifier
            limit (int): Maximum number of messages to return (default: 6)
            
        Returns:
            List[ChatMessage]: The most recent N messages, ordered by timestamp
        """
        message_models = self.db.query(ChatMemoryModel).filter(
            ChatMemoryModel.session_id == session_id
        ).order_by(ChatMemoryModel.timestamp.desc()).limit(limit).all()
        
        # Reverse to get chronological order (oldest to newest)
        message_models.reverse()
        
        return [self._model_to_entity(model) for model in message_models]
    
    def delete_session(self, session_id: str) -> None:
        """
        Delete all messages for a specific chat session.
        
        Clears the conversation history for the given session ID.
        
        Args:
            session_id (str): Unique conversation session identifier to clear
        """
        # Delete all messages for this session
        self.db.query(ChatMemoryModel).filter(
            ChatMemoryModel.session_id == session_id
        ).delete()
        
        # Commit the deletion
        self.db.commit()
    
    def get_all_sessions(self) -> List[str]:
        """
        Retrieve all unique session IDs from the database.
        
        Returns a list of all active conversation sessions.
        
        Returns:
            List[str]: List of unique session identifiers
        """
        sessions = self.db.query(ChatMemoryModel.session_id).distinct().all()
        return [session[0] for session in sessions]
    
    def message_count_by_session(self, session_id: str) -> int:
        """
        Count the number of messages in a specific session.
        
        Args:
            session_id (str): Unique conversation session identifier
            
        Returns:
            int: Number of messages in the session
        """
        count = self.db.query(ChatMemoryModel).filter(
            ChatMemoryModel.session_id == session_id
        ).count()
        
        return count
    
    # ==================== Conversion Methods ====================
    
    def _model_to_entity(self, model: ChatMemoryModel) -> ChatMessage:
        """
        Convert an ORM ChatMemoryModel to a domain ChatMessage entity.
        
        Args:
            model (ChatMemoryModel): ORM model instance
            
        Returns:
            ChatMessage: Domain entity
        """
        return ChatMessage(
            session_id=model.session_id,
            role=model.role,
            message=model.message,
            timestamp=model.timestamp
        )
    
    def _entity_to_model(self, session_id: str, entity: ChatMessage) -> ChatMemoryModel:
        """
        Convert a domain ChatMessage entity to an ORM ChatMemoryModel.
        
        Args:
            session_id (str): The session this message belongs to
            entity (ChatMessage): Domain entity
            
        Returns:
            ChatMemoryModel: ORM model instance
        """
        return ChatMemoryModel(
            session_id=session_id,
            role=entity.role,
            message=entity.message,
            timestamp=entity.timestamp or datetime.utcnow()
        )
