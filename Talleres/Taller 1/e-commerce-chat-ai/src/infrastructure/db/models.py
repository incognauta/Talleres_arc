"""
SQLAlchemy ORM models for database tables.

This module defines the database schema using SQLAlchemy declarative models:
- ProductModel: Maps to 'products' table
- ChatMemoryModel: Maps to 'chat_memory' table

Each model corresponds to a domain entity but includes database-specific
features like primary keys, indexes, and timestamps.

Author: E-Commerce Chat AI Project
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from datetime import datetime
from src.infrastructure.db.database import Base


class ProductModel(Base):
    """
    SQLAlchemy ORM model for the 'products' table.
    
    Maps database records to Product domain entities.
    Includes all shoe product information and timestamps.
    
    Attributes:
        id: Primary key (auto-increment)
        name: Product name (e.g., "Nike Air Max")
        brand: Shoe brand (e.g., "Nike", "Adidas")
        category: Product category (e.g., "Running", "Casual")
        size: Shoe size (e.g., "10", "11.5")
        color: Shoe color (e.g., "Black", "White")
        price: Product price in USD (DECIMAL)
        stock: Available quantity
        description: Detailed product description
        created_at: Timestamp when product was created
        updated_at: Timestamp of last update
    """
    
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    brand = Column(String(100), nullable=False, index=True)
    category = Column(String(100), nullable=False)
    size = Column(String(10), nullable=False)
    color = Column(String(50), nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self) -> str:
        """String representation of ProductModel."""
        return f"<ProductModel(id={self.id}, name='{self.name}', brand='{self.brand}', price={self.price}, stock={self.stock})>"


class ChatMemoryModel(Base):
    """
    SQLAlchemy ORM model for the 'chat_memory' table.
    
    Stores individual chat messages for conversation history.
    Each message is associated with a session_id for conversation grouping.
    
    Attributes:
        id: Primary key (auto-increment)
        session_id: Unique identifier for conversation session
        role: Message sender role ('user' or 'assistant')
        message: Actual message content text
        timestamp: When the message was created
    
    Indexes:
        - session_id: For fast history retrieval by session
        - (session_id, timestamp): For ordered history queries
    """
    
    __tablename__ = "chat_memory"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    message = Column(String(2000), nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        # Composite index for efficient ordered queries by session and timestamp
        Index('ix_session_timestamp', 'session_id', 'timestamp'),
    )
    
    def __repr__(self) -> str:
        """String representation of ChatMemoryModel."""
        return f"<ChatMemoryModel(id={self.id}, session_id='{self.session_id}', role='{self.role}', timestamp={self.timestamp})>"
