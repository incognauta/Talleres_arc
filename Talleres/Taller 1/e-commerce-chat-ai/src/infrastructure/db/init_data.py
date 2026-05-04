"""
Initial data loading module for populating the database.

This module provides functions to load sample product data into the database
for development, testing, and demonstration purposes.

The sample data includes:
- 10 shoe products from major brands (Nike, Adidas, Puma)
- Various categories (Running, Casual, Formal, Sports)
- Multiple sizes, colors, and price points

Author: E-Commerce Chat AI Project
"""

from sqlalchemy.orm import Session
from src.infrastructure.db.models import ProductModel


def load_initial_data(db: Session):
    """
    Load 10 sample shoe products into the database.
    
    Creates a diverse set of products to demonstrate the system with realistic data.
    Products include various brands, categories, and price ranges.
    
    Sample products:
    1. Nike Air Max 90 - Running shoe
    2. Adidas Ultraboost - Running shoe
    3. Puma RS-X - Casual shoe
    4. Nike React Infinity Run - Running shoe
    5. Adidas NMD R1 - Casual shoe
    6. Puma Future Rider - Casual shoe
    7. Nike Court Legacy - Formal shoe
    8. Adidas Stan Smith - Formal shoe
    9. Puma Suede Classic - Casual shoe
    10. Nike SB Dunk Low - Sports shoe
    
    Args:
        db (Session): SQLAlchemy database session for saving records
        
    Returns:
        list: List of created ProductModel instances
        
    Raises:
        Exception: If database insertion fails
    """
    
    sample_products = [
        ProductModel(
            name="Nike Air Max 90",
            brand="Nike",
            category="Running",
            size="10",
            color="White",
            price=129.99,
            stock=15,
            description="Classic Nike running shoe with Air Max cushioning technology. Perfect for daily jogging and training."
        ),
        ProductModel(
            name="Adidas Ultraboost 21",
            brand="Adidas",
            category="Running",
            size="10",
            color="Black",
            price=189.99,
            stock=12,
            description="High-performance running shoe with Boost cushioning. Designed for maximum comfort and energy return."
        ),
        ProductModel(
            name="Puma RS-X",
            brand="Puma",
            category="Casual",
            size="9",
            color="Red",
            price=99.99,
            stock=20,
            description="Retro-inspired casual shoe with modern design. Great for everyday wear and casual outings."
        ),
        ProductModel(
            name="Nike React Infinity Run",
            brand="Nike",
            category="Running",
            size="11",
            color="Blue",
            price=159.99,
            stock=8,
            description="Advanced running shoe with React foam technology. Provides responsive cushioning for long-distance runs."
        ),
        ProductModel(
            name="Adidas NMD R1",
            brand="Adidas",
            category="Casual",
            size="10",
            color="Gray",
            price=139.99,
            stock=18,
            description="Modern casual shoe with Boost sole. Trendy design perfect for street style and casual occasions."
        ),
        ProductModel(
            name="Puma Future Rider",
            brand="Puma",
            category="Casual",
            size="8",
            color="White",
            price=89.99,
            stock=25,
            description="Lightweight casual shoe with retro vibes. Comfortable for all-day wear and casual activities."
        ),
        ProductModel(
            name="Nike Court Legacy",
            brand="Nike",
            category="Formal",
            size="10",
            color="Black",
            price=119.99,
            stock=10,
            description="Classic formal shoe inspired by basketball courts. Versatile design suitable for formal and smart casual."
        ),
        ProductModel(
            name="Adidas Stan Smith",
            brand="Adidas",
            category="Formal",
            size="9",
            color="White",
            price=99.99,
            stock=22,
            description="Iconic formal shoe with minimalist design. Timeless classic perfect for formal events and business casual."
        ),
        ProductModel(
            name="Puma Suede Classic",
            brand="Puma",
            category="Casual",
            size="11",
            color="Brown",
            price=79.99,
            stock=16,
            description="Vintage-style casual shoe made with suede material. Perfect for retro-inspired outfits and everyday wear."
        ),
        ProductModel(
            name="Nike SB Dunk Low",
            brand="Nike",
            category="Sports",
            size="10",
            color="Red",
            price=109.99,
            stock=14,
            description="Skateboarding-inspired sports shoe with durable design. Great for skateboarding and sports activities."
        ),
    ]
    
    # Add all products to database session
    for product in sample_products:
        db.add(product)
    
    # Commit the transaction to save all products
    db.commit()
    
    # Refresh each product to get database-generated fields (id, timestamps)
    for product in sample_products:
        db.refresh(product)
    
    return sample_products
