"""
Servicio de Aplicación para Productos (Product Service Layer)

Este módulo contiene la lógica de casos de uso relacionados con productos.
Orquesta entre la capa de infraestructura (repositorios) y la capa de dominio (entidades).

Responsabilidades:
- Obtener productos (todos, por ID, por filtros)
- Crear, actualizar, eliminar productos
- Convertir entre DTOs y Entidades
- Manejar excepciones de negocio

Flujo típico:
    1. Endpoint FastAPI recibe request
    2. FastAPI deserializa JSON → ProductDTO
    3. Endpoint llama ProductService.create_product(dto)
    4. ProductService convierte ProductDTO → Product (entidad)
    5. ProductService llama repository.save(product)
    6. Repository interactúa con BD
    7. ProductService convierte resultado → ProductResponseDTO
    8. Endpoint serializa respuesta → JSON
    9. FastAPI envía respuesta al cliente

Ejemplo de uso:
    # Con inyección de dependencias
    service = ProductService(product_repo)
    
    # Crear producto
    dto = ProductDTO(name="Nike", price=120.0, ...)
    response = service.create_product(dto)
    
    # Obtener todos
    products = service.get_all_products()
    
    # Obtener por ID
    product = service.get_product_by_id(1)
"""

from typing import List, Optional
from src.domain.entities import Product
from src.domain.repositories import IProductRepository
from src.domain.exceptions import ProductNotFoundError, InvalidProductDataError
from src.application.dtos import (
    ProductDTO,
    ProductResponseDTO,
    ProductSearchFiltersDTO
)


class ProductService:
    """
    Servicio de aplicación para productos.
    
    Implementa los casos de uso relacionados con productos.
    
    Attributes:
        product_repo (IProductRepository): Repositorio inyectado para acceso a datos
    
    Example:
        >>> repo = ProductRepository(session)
        >>> service = ProductService(repo)
        >>> products = service.get_all_products()
        >>> product = service.get_product_by_id(1)
    """
    
    def __init__(self, product_repo: IProductRepository):
        """
        Inicializa el servicio con un repositorio.
        
        Args:
            product_repo (IProductRepository): Repositorio que será inyectado.
                No creamos el repositorio aquí, lo recibimos (inversión de dependencias).
        
        Raises:
            TypeError: Si product_repo no es IProductRepository
        
        Example:
            >>> from src.infrastructure.repositories import ProductRepository
            >>> repo = ProductRepository(db_session)
            >>> service = ProductService(repo)
        """
        if not product_repo:
            raise ValueError("product_repo no puede ser None")
        self.product_repo = product_repo
    
    def get_all_products(self) -> List[ProductResponseDTO]:
        """
        Obtiene TODOS los productos disponibles.
        
        Returns:
            List[ProductResponseDTO]: Lista de todos los productos
        
        Raises:
            Exception: Si hay error al acceder a la base de datos
        
        Example:
            >>> service = ProductService(repo)
            >>> products = service.get_all_products()
            >>> print(len(products))  # Cantidad total de productos
            >>> for p in products:
            ...     print(p.name, p.price)
        """
        try:
            products = self.product_repo.get_all()
            return [self._entity_to_response_dto(p) for p in products]
        except Exception as e:
            raise Exception(f"Error al obtener productos: {str(e)}")
    
    def get_product_by_id(self, product_id: int) -> ProductResponseDTO:
        """
        Obtiene un producto por su ID.
        
        Args:
            product_id (int): ID del producto a buscar
        
        Returns:
            ProductResponseDTO: El producto encontrado
        
        Raises:
            ProductNotFoundError: Si el producto no existe
            ValueError: Si el ID es inválido
        
        Example:
            >>> service = ProductService(repo)
            >>> product = service.get_product_by_id(1)
            >>> print(product.name)
            'Nike Air Zoom'
        """
        if not isinstance(product_id, int) or product_id <= 0:
            raise ValueError(f"product_id debe ser un entero positivo, recibido: {product_id}")
        
        try:
            product = self.product_repo.get_by_id(product_id)
            if not product:
                raise ProductNotFoundError(product_id)
            return self._entity_to_response_dto(product)
        except ProductNotFoundError:
            raise
        except Exception as e:
            raise Exception(f"Error al obtener producto {product_id}: {str(e)}")
    
    def get_available_products(self) -> List[ProductResponseDTO]:
        """
        Obtiene solo los productos que tienen stock disponible.
        
        Un producto es "disponible" si stock > 0.
        
        Returns:
            List[ProductResponseDTO]: Productos con stock > 0
        
        Example:
            >>> service = ProductService(repo)
            >>> available = service.get_available_products()
            >>> print(f"Productos disponibles: {len(available)}")
        """
        try:
            all_products = self.product_repo.get_all()
            available = [p for p in all_products if p.is_available()]
            return [self._entity_to_response_dto(p) for p in available]
        except Exception as e:
            raise Exception(f"Error al obtener productos disponibles: {str(e)}")
    
    def search_products(self, filters: ProductSearchFiltersDTO) -> List[ProductResponseDTO]:
        """
        Busca productos aplicando filtros.
        
        Filtros soportados:
        - brand: marca (ej: "Nike", "Adidas")
        - category: categoría (ej: "Running", "Casual")
        - min_price / max_price: rango de precio
        - available_only: solo productos con stock
        
        Args:
            filters (ProductSearchFiltersDTO): Filtros a aplicar
        
        Returns:
            List[ProductResponseDTO]: Productos que coinciden con los filtros
        
        Example:
            >>> filters = ProductSearchFiltersDTO(
            ...     brand="Nike",
            ...     category="Running",
            ...     available_only=True
            ... )
            >>> results = service.search_products(filters)
            >>> for p in results:
            ...     print(f"{p.brand} {p.name} - ${p.price}")
        """
        try:
            # Obtener todos los productos
            all_products = self.product_repo.get_all()
            
            # Aplicar filtros uno a uno
            filtered = all_products
            
            if filters.brand:
                filtered = [p for p in filtered if p.brand.lower() == filters.brand.lower()]
            
            if filters.category:
                filtered = [p for p in filtered if p.category.lower() == filters.category.lower()]
            
            if filters.min_price is not None:
                filtered = [p for p in filtered if p.price >= filters.min_price]
            
            if filters.max_price is not None:
                filtered = [p for p in filtered if p.price <= filters.max_price]
            
            if filters.available_only:
                filtered = [p for p in filtered if p.is_available()]
            
            return [self._entity_to_response_dto(p) for p in filtered]
        
        except Exception as e:
            raise Exception(f"Error al buscar productos: {str(e)}")
    
    def create_product(self, product_dto: ProductDTO) -> ProductResponseDTO:
        """
        Crea un nuevo producto.
        
        Args:
            product_dto (ProductDTO): Datos del producto a crear
        
        Returns:
            ProductResponseDTO: Producto creado (con ID asignado)
        
        Raises:
            InvalidProductDataError: Si los datos son inválidos
        
        Example:
            >>> dto = ProductDTO(
            ...     name="Adidas Ultra Boost",
            ...     brand="Adidas",
            ...     category="Running",
            ...     size=42,
            ...     color="Blanco",
            ...     price=150.0,
            ...     stock=10
            ... )
            >>> new_product = service.create_product(dto)
            >>> print(f"Producto creado con ID: {new_product.id}")
        """
        try:
            # Convertir DTO a Entidad
            product = self._dto_to_entity(product_dto)
            
            # Guardar en repositorio
            saved_product = self.product_repo.save(product)
            
            # Convertir respuesta
            return self._entity_to_response_dto(saved_product)
        
        except ValueError as e:
            raise InvalidProductDataError(str(e))
        except Exception as e:
            raise Exception(f"Error al crear producto: {str(e)}")
    
    def update_product(self, product_id: int, product_dto: ProductDTO) -> ProductResponseDTO:
        """
        Actualiza un producto existente.
        
        Args:
            product_id (int): ID del producto a actualizar
            product_dto (ProductDTO): Nuevos datos del producto
        
        Returns:
            ProductResponseDTO: Producto actualizado
        
        Raises:
            ProductNotFoundError: Si el producto no existe
            InvalidProductDataError: Si los datos son inválidos
        
        Example:
            >>> dto = ProductDTO(name="Nike New Name", price=125.0, ...)
            >>> updated = service.update_product(1, dto)
            >>> print(updated.name)
            'Nike New Name'
        """
        try:
            # Verificar que el producto existe
            existing = self.product_repo.get_by_id(product_id)
            if not existing:
                raise ProductNotFoundError(product_id)
            
            # Convertir DTO a Entidad
            product = self._dto_to_entity(product_dto)
            product.id = product_id  # Asignar ID para actualizar
            
            # Guardar cambios
            updated = self.product_repo.save(product)
            
            return self._entity_to_response_dto(updated)
        
        except ProductNotFoundError:
            raise
        except ValueError as e:
            raise InvalidProductDataError(str(e))
        except Exception as e:
            raise Exception(f"Error al actualizar producto: {str(e)}")
    
    def delete_product(self, product_id: int) -> bool:
        """
        Elimina un producto.
        
        Args:
            product_id (int): ID del producto a eliminar
        
        Returns:
            bool: True si se eliminó, False si no existía
        
        Raises:
            ProductNotFoundError: Si el producto no existe
        
        Example:
            >>> service = ProductService(repo)
            >>> deleted = service.delete_product(1)
            >>> print("Producto eliminado" if deleted else "No encontrado")
        """
        try:
            # Verificar que existe
            existing = self.product_repo.get_by_id(product_id)
            if not existing:
                raise ProductNotFoundError(product_id)
            
            # Eliminar
            self.product_repo.delete(product_id)
            return True
        
        except ProductNotFoundError:
            raise
        except Exception as e:
            raise Exception(f"Error al eliminar producto: {str(e)}")
    
    # ========================================================================
    # Métodos auxiliares privados (conversión de objetos)
    # ========================================================================
    
    def _dto_to_entity(self, dto: ProductDTO) -> Product:
        """
        Convierte ProductDTO (entrada) a Product (entidad de dominio).
        
        Args:
            dto (ProductDTO): DTO con validación Pydantic
        
        Returns:
            Product: Entidad de dominio con lógica de negocio
        
        Raises:
            ValueError: Si hay error en la conversión
        """
        return Product(
            name=dto.name,
            brand=dto.brand,
            category=dto.category,
            size=dto.size,
            color=dto.color,
            price=dto.price,
            stock=dto.stock
        )
    
    def _entity_to_response_dto(self, product: Product) -> ProductResponseDTO:
        """
        Convierte Product (entidad) a ProductResponseDTO (salida).
        
        Args:
            product (Product): Entidad de dominio
        
        Returns:
            ProductResponseDTO: DTO para respuesta al cliente
        """
        return ProductResponseDTO(
            id=product.id,
            name=product.name,
            brand=product.brand,
            category=product.category,
            size=product.size,
            color=product.color,
            price=product.price,
            stock=product.stock
        )
