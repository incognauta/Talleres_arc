"""
Product repository implementation using SQLAlchemy ORM.

This module provides the concrete implementation of IProductRepository
that interacts with the database using SQLAlchemy ORM models.

It handles:
- CRUD operations (Create, Read, Update, Delete)
- Search and filter operations
- Conversion between ORM models and domain entities

Author: E-Commerce Chat AI Project
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from src.domain.entities import Product
from src.domain.repositories import IProductRepository
from src.domain.exceptions import ProductNotFoundError
from src.infrastructure.db.models import ProductModel


class SQLProductRepository(IProductRepository):
    """
    SQL implementation of the Product repository.
    
    Uses SQLAlchemy ORM to persist and retrieve Product entities
    from the database. Handles all CRUD operations and search functionality.
    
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
    
    def get_all(self) -> List[Product]:
        """
        Retrieve all products from the database.
        
        Returns:
            List[Product]: List of all Product entities
        """
        product_models = self.db.query(ProductModel).all()
        return [self._model_to_entity(model) for model in product_models]
    
    def get_by_id(self, product_id: int) -> Product:
        """
        Retrieve a single product by ID.
        
        Args:
            product_id (int): Product ID to retrieve
            
        Returns:
            Product: The requested Product entity
            
        Raises:
            ProductNotFoundError: If product with given ID doesn't exist
        """
        product_model = self.db.query(ProductModel).filter(
            ProductModel.id == product_id
        ).first()
        
        if not product_model:
            raise ProductNotFoundError(f"Product with ID {product_id} not found")
        
        return self._model_to_entity(product_model)
    
    def find_by_brand(self, brand: str) -> List[Product]:
        """
        Retrieve all products from a specific brand.
        
        Args:
            brand (str): Brand name to filter by
            
        Returns:
            List[Product]: List of products matching the brand
        """
        product_models = self.db.query(ProductModel).filter(
            ProductModel.brand.ilike(f"%{brand}%")
        ).all()
        
        return [self._model_to_entity(model) for model in product_models]
    
    def find_by_category(self, category: str) -> List[Product]:
        """
        Retrieve all products from a specific category.
        
        Args:
            category (str): Category name to filter by
            
        Returns:
            List[Product]: List of products in the category
        """
        product_models = self.db.query(ProductModel).filter(
            ProductModel.category.ilike(f"%{category}%")
        ).all()
        
        return [self._model_to_entity(model) for model in product_models]
    
    def save(self, product: Product) -> Product:
        """
        Save or update a product in the database.
        
        If product has an ID, updates existing record.
        If product has no ID (None), creates a new record.
        
        Args:
            product (Product): Product entity to save
            
        Returns:
            Product: The saved product with ID populated
        """
        # Convert entity to ORM model
        product_model = self._entity_to_model(product)
        
        # If product has an ID, it's an update
        if product.id:
            # Merge to update existing
            self.db.merge(product_model)
        else:
            # Add new product
            self.db.add(product_model)
        
        # Commit changes to database
        self.db.commit()
        
        # Refresh to get database-generated values
        self.db.refresh(product_model)
        
        # Convert back to entity
        return self._model_to_entity(product_model)
    
    def delete(self, product_id: int) -> bool:
        """
        Delete a product from the database.
        
        Args:
            product_id (int): ID of product to delete
            
        Returns:
            bool: True if deletion was successful, False if not found
        """
        product_model = self.db.query(ProductModel).filter(
            ProductModel.id == product_id
        ).first()
        
        if not product_model:
            return False
        
        self.db.delete(product_model)
        self.db.commit()
        return True
    
    def update(self, product_id: int, product: Product) -> Product:
        
        # Check if product exists
        product_model = self.db.query(ProductModel).filter(
            ProductModel.id == product_id
        ).first()
        
        if not product_model:
            raise ProductNotFoundError(f"Product with ID {product_id} not found")
        
        # Update fields from the provided product entity
        product_model.name = product.name
        product_model.brand = product.brand
        product_model.category = product.category
        product_model.size = product.size
        product_model.color = product.color
        product_model.price = product.price
        product_model.stock = product.stock
        product_model.description = product.description
        
        # Commit changes
        self.db.commit()
        
        # Refresh to ensure we have latest data
        self.db.refresh(product_model)
        
        # Convert back to entity
        return self._model_to_entity(product_model)
    
    def find_available(self) -> List[Product]:
        """
        Retrieve only products that have stock available (stock > 0).
        
        Returns:
            List[Product]: List of products with stock > 0
        """
        product_models = self.db.query(ProductModel).filter(
            ProductModel.stock > 0
        ).all()
        
        return [self._model_to_entity(model) for model in product_models]
    
    def find_by_filters(self, filters: dict) -> List[Product]:
        
        query = self.db.query(ProductModel)
        
        # Apply brand filter
        if "brand" in filters and filters["brand"]:
            query = query.filter(ProductModel.brand.ilike(f"%{filters['brand']}%"))
        
        # Apply category filter
        if "category" in filters and filters["category"]:
            query = query.filter(ProductModel.category.ilike(f"%{filters['category']}%"))
        
        # Apply min price filter
        if "min_price" in filters and filters["min_price"] is not None:
            query = query.filter(ProductModel.price >= filters["min_price"])
        
        # Apply max price filter
        if "max_price" in filters and filters["max_price"] is not None:
            query = query.filter(ProductModel.price <= filters["max_price"])
        
        product_models = query.all()
        return [self._model_to_entity(model) for model in product_models]
    
    # ==================== Conversion Methods ====================
    
    def _model_to_entity(self, model: ProductModel) -> Product:
        """
        Convert an ORM ProductModel to a domain Product entity.
        
        Args:
            model (ProductModel): ORM model instance
            
        Returns:
            Product: Domain entity
        """
        return Product(
            id=model.id,
            name=model.name,
            brand=model.brand,
            category=model.category,
            size=int(model.size) if model.size else 0,  # Convert string to int
            color=model.color,
            price=model.price,
            stock=model.stock,
            description=model.description or ""
        )
    
    def _entity_to_model(self, entity: Product) -> ProductModel:
        """
        Convert a domain Product entity to an ORM ProductModel.
        
        Args:
            entity (Product): Domain entity
            
        Returns:
            ProductModel: ORM model instance
        """
        return ProductModel(
            id=entity.id if entity.id else None,
            name=entity.name,
            brand=entity.brand,
            category=entity.category,
            size=str(entity.size),  # Convert int to string for DB
            color=entity.color,
            price=entity.price,
            stock=entity.stock,
            description=entity.description
        )
