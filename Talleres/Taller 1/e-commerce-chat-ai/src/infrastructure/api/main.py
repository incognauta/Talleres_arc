"""
FastAPI main application module.

This module sets up the FastAPI application with all REST API endpoints
for the e-commerce chat AI system.

Endpoints:
- Products: GET, POST, PUT, DELETE operations
- Chat: Message processing and history management

The API uses dependency injection for database sessions and repository instances.

Author: E-Commerce Chat AI Project
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from src.infrastructure.db.database import get_db, init_db, SessionLocal
from src.infrastructure.db.init_data import load_initial_data
from src.infrastructure.repositories.product_repository import SQLProductRepository
from src.infrastructure.repositories.chat_repository import SQLChatRepository
from src.application.product_service import ProductService
from src.application.chat_service import ChatService
from src.application.dtos import (
    ProductDTO,
    ProductResponseDTO,
    ChatMessageRequestDTO,
    ChatMessageResponseDTO,
    ChatHistoryDTO,
    ProductSearchFiltersDTO
)
from src.domain.exceptions import ProductNotFoundError, ChatServiceError

# ==================== Application Setup ====================

# Create FastAPI application
app = FastAPI(
    title="E-Commerce Chat AI API",
    description="REST API for shoe e-commerce with AI chat functionality",
    version="1.0.0"
)

# Add CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Startup / Shutdown Events ====================

@app.on_event("startup")
async def startup_event():
    """
    Initialize the database on application startup.
    
    Creates all tables and loads sample data if needed.
    """
    print("🚀 Starting E-Commerce Chat AI API...")
    init_db()
    
    # Load initial data if database is empty
    db = SessionLocal()
    try:
        from src.infrastructure.db.models import ProductModel
        product_count = db.query(ProductModel).count()
        if product_count == 0:
            print("📦 Loading initial product data...")
            load_initial_data(db)
            print("✅ Database initialized with sample data")
        else:
            print(f"✅ Database ready ({product_count} products found)")
    finally:
        db.close()


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on application shutdown."""
    print("👋 Shutting down E-Commerce Chat AI API")


# ==================== Health Check ====================

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: Status message indicating API is running
    """
    return {"status": "healthy", "message": "E-Commerce Chat AI API is running"}


# ==================== Product Endpoints ====================

@app.get("/products", response_model=List[ProductResponseDTO], tags=["Products"])
async def get_all_products(db: Session = Depends(get_db)):
    """
    Get all products.
    
    Returns all available shoes in the catalog.
    
    Returns:
        List[ProductResponseDTO]: List of all products
        
    Example:
        GET /products
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        products = service.get_all_products()
        return products
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving products: {str(e)}"
        )


@app.get("/products/{product_id}", response_model=ProductResponseDTO, tags=["Products"])
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """
    Get a specific product by ID.
    
    Args:
        product_id (int): The product ID to retrieve
        
    Returns:
        ProductResponseDTO: The requested product
        
    Raises:
        HTTPException: 404 if product not found
        
    Example:
        GET /products/1
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        product = service.get_product_by_id(product_id)
        return product
    except ProductNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving product: {str(e)}"
        )


@app.get("/products/brand/{brand}", response_model=List[ProductResponseDTO], tags=["Products"])
async def get_products_by_brand(brand: str, db: Session = Depends(get_db)):
    """
    Get all products from a specific brand.
    
    Args:
        brand (str): Brand name to filter by (e.g., "Nike", "Adidas")
        
    Returns:
        List[ProductResponseDTO]: Products matching the brand
        
    Example:
        GET /products/brand/Nike
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        products = service.search_products(
            ProductSearchFiltersDTO(brand=brand)
        )
        return products
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching products: {str(e)}"
        )


@app.get("/products/category/{category}", response_model=List[ProductResponseDTO], tags=["Products"])
async def get_products_by_category(category: str, db: Session = Depends(get_db)):
    """
    Get all products in a specific category.
    
    Args:
        category (str): Category name to filter by (e.g., "Running", "Casual")
        
    Returns:
        List[ProductResponseDTO]: Products in the category
        
    Example:
        GET /products/category/Running
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        products = service.search_products(
            ProductSearchFiltersDTO(category=category)
        )
        return products
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching products: {str(e)}"
        )


@app.post("/products", response_model=ProductResponseDTO, status_code=status.HTTP_201_CREATED, tags=["Products"])
async def create_product(product: ProductDTO, db: Session = Depends(get_db)):
    """
    Create a new product.
    
    Args:
        product (ProductDTO): Product data to create
        
    Returns:
        ProductResponseDTO: Created product with ID
        
    Raises:
        HTTPException: 400 if product data is invalid
        
    Example:
        POST /products
        {
            "name": "Nike Air Max",
            "brand": "Nike",
            "category": "Running",
            "size": "10",
            "color": "Black",
            "price": 129.99,
            "stock": 20
        }
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        created_product = service.create_product(product)
        return created_product
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating product: {str(e)}"
        )


@app.put("/products/{product_id}", response_model=ProductResponseDTO, tags=["Products"])
async def update_product(product_id: int, product: ProductDTO, db: Session = Depends(get_db)):
    """
    Update an existing product.
    
    Args:
        product_id (int): ID of product to update
        product (ProductDTO): New product data
        
    Returns:
        ProductResponseDTO: Updated product
        
    Raises:
        HTTPException: 404 if product not found, 400 if data invalid
        
    Example:
        PUT /products/1
        {
            "name": "Nike Air Max 90",
            "brand": "Nike",
            "category": "Running",
            "size": "10",
            "color": "White",
            "price": 139.99,
            "stock": 15
        }
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        updated_product = service.update_product(product_id, product)
        return updated_product
    except ProductNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating product: {str(e)}"
        )


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Products"])
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Delete a product.
    
    Args:
        product_id (int): ID of product to delete
        
    Raises:
        HTTPException: 404 if product not found
        
    Example:
        DELETE /products/1
    """
    try:
        product_repo = SQLProductRepository(db)
        service = ProductService(product_repo)
        deleted = service.delete_product(product_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product {product_id} not found"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting product: {str(e)}"
        )


# ==================== Chat Endpoints ====================

@app.post("/chat", response_model=ChatMessageResponseDTO, tags=["Chat"])
async def process_chat_message(request: ChatMessageRequestDTO, db: Session = Depends(get_db)):
    """
    Process a chat message from the user.
    
    Takes a user message, retrieves relevant products, generates an AI response,
    and saves the conversation history.
    
    Args:
        request (ChatMessageRequestDTO): User's message and session ID
        
    Returns:
        ChatMessageResponseDTO: AI response with user message and assistant response
        
    Raises:
        HTTPException: 400 if request data invalid, 500 for processing errors
        
    Example:
        POST /chat
        {
            "session_id": "user_123",
            "message": "I want running shoes from Nike under $150"
        }
    """
    try:
        product_repo = SQLProductRepository(db)
        chat_repo = SQLChatRepository(db)
        
        service = ChatService(product_repo, chat_repo)
        response = service.process_message(request)
        return response
    except ChatServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat message: {str(e)}"
        )


@app.get("/chat/history/{session_id}", response_model=ChatHistoryDTO, tags=["Chat"])
async def get_chat_history(session_id: str, limit: int = 10, db: Session = Depends(get_db)):
    """
    Get chat history for a specific session.
    
    Retrieves all messages for a conversation session, ordered from oldest to newest.
    
    Args:
        session_id (str): The conversation session ID
        limit (int): Maximum number of messages to return (default: 10)
        
    Returns:
        ChatHistoryDTO: List of messages in the session
        
    Example:
        GET /chat/history/user_123?limit=20
    """
    try:
        product_repo = SQLProductRepository(db)
        chat_repo = SQLChatRepository(db)
        
        service = ChatService(product_repo, chat_repo)
        history = service.get_session_history(session_id, limit)
        return history
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chat history: {str(e)}"
        )


@app.delete("/chat/history/{session_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Chat"])
async def clear_chat_history(session_id: str, db: Session = Depends(get_db)):
    """
    Clear all chat history for a specific session.
    
    Deletes all messages associated with the given session ID.
    
    Args:
        session_id (str): The conversation session ID to clear
        
    Example:
        DELETE /chat/history/user_123
    """
    try:
        product_repo = SQLProductRepository(db)
        chat_repo = SQLChatRepository(db)
        
        service = ChatService(product_repo, chat_repo)
        service.clear_session_history(session_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error clearing chat history: {str(e)}"
        )


# ==================== Main Entry Point ====================

if __name__ == "__main__":
    import uvicorn
    
    # Run the API server
    # Access at http://localhost:8000
    # Docs at http://localhost:8000/docs
    uvicorn.run(
        "src.infrastructure.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
