"""
Database configuration and session management module.

This module sets up SQLAlchemy for database operations using SQLite.
It provides:
- Engine configuration for database connections
- SessionLocal factory for creating database sessions
- Base class for ORM models
- Dependency injection helper for FastAPI
- Database initialization function

Author: E-Commerce Chat AI Project
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Generator

# Import environment variables
from dotenv import load_dotenv

load_dotenv()

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/ecommerce_chat.db")

# SQLAlchemy engine configuration
# For SQLite: check_same_thread=False and StaticPool are needed for testing
# and multi-threaded access
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    poolclass=StaticPool if "sqlite" in DATABASE_URL else None,
    echo=False,  # Set to True for SQL debugging
)

# Session factory - creates a new session instance for each request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all ORM models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection function for FastAPI endpoints.
    
    Yields a database session for each request and ensures proper cleanup
    even if an exception occurs.
    
    Usage in FastAPI:
        @app.get("/products")
        def get_products(db: Session = Depends(get_db)):
            return db.query(ProductModel).all()
    
    Yields:
        Session: SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize the database by creating all tables.
    
    This function:
    1. Creates all tables defined by ORM models
    2. Should be called once at application startup
    
    Usage:
        from src.infrastructure.db.database import init_db
        init_db()
    """
    Base.metadata.create_all(bind=engine)


def drop_db():
    """
    Drop all tables from the database.
    
    WARNING: This is for development/testing only!
    This will delete ALL data from the database.
    
    Usage:
        from src.infrastructure.db.database import drop_db
        drop_db()
    """
    Base.metadata.drop_all(bind=engine)
