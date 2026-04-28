"""
Interfaces de Repositorios del Dominio

IMPORTANTE: Estas son INTERFACES (contratos), NO implementaciones.
Definen CÓMO acceder a datos, pero NO CÓMO almacenarlos.

¿Por qué?
- El dominio es independiente de la base de datos
- Podemos cambiar de SQLite a PostgreSQL sin modificar el dominio
- Es el patrón "Dependency Inversion Principle"

Analógía:
- Interface IProductRepository = "Contrato de almacén"
- Implementación ProductRepository = "Almacén real de SQLite"
- Si cambias de almacén, sigues cumpliendo el mismo contrato
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from .entities import Product, ChatMessage


class IProductRepository(ABC):
    """
    Interface (contrato) para acceder a productos.
    
    Define QUÉ operaciones podemos hacer con productos,
    pero NO CÓMO las implementamos.
    
    Ejemplo de implementación:
        class ProductRepository(IProductRepository):
            def get_all(self) -> List[Product]:
                # Consultar base de datos SQLite
                products = session.query(ProductModel).all()
                # Convertir a entidades de dominio
                return [self._to_entity(p) for p in products]
    """
    
    @abstractmethod
    def get_all(self) -> List[Product]:
        """
        Obtiene TODOS los productos disponibles.
        
        Retorna:
            List[Product]: lista de todas las entidades Product
            
        Ejemplo:
            repo = ProductRepository()
            products = repo.get_all()
            # Retorna: [Product(id=1, name="Nike"...), Product(id=2, name="Adidas"...), ...]
        """
        pass
    
    @abstractmethod
    def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Obtiene un producto por su ID.
        
        Args:
            product_id: identificador único del producto
            
        Retorna:
            Optional[Product]: el producto si existe, None en caso contrario
            
        Raises:
            ProductNotFoundError: si se prefiere lanzar excepción en lugar de retornar None
            
        Ejemplo:
            product = repo.get_by_id(1)
            # Retorna: Product(id=1, name="Nike Air Zoom", price=120.0, ...)
            
            product = repo.get_by_id(999)
            # Retorna: None (no existe)
        """
        pass
    
    @abstractmethod
    def save(self, product: Product) -> Product:
        """
        Guarda un NUEVO producto en la base de datos.
        
        Args:
            product: entidad Product a guardar
            
        Retorna:
            Product: el producto guardado (con ID asignado por la BD)
            
        Ejemplo:
            new_product = Product(
                name="Nike Air Zoom",
                brand="Nike",
                price=120.0,
                stock=5
                # id=None porque es nuevo
            )
            
            saved = repo.save(new_product)
            # saved.id es ahora 1 (asignado por la BD)
        """
        pass
    
    @abstractmethod
    def update(self, product_id: int, product: Product) -> Product:
        """
        Actualiza un producto existente.
        
        Args:
            product_id: ID del producto a actualizar
            product: entidad Product con los nuevos datos
            
        Retorna:
            Product: el producto actualizado
            
        Raises:
            ProductNotFoundError: si el producto no existe
            
        Ejemplo:
            updated_product = Product(
                name="Nike Air Zoom Pegasus",
                price=130.0,
                stock=10
            )
            
            result = repo.update(1, updated_product)
            # Producto con ID 1 ahora tiene estos nuevos datos
        """
        pass
    
    @abstractmethod
    def delete(self, product_id: int) -> None:
        """
        Elimina un producto de la base de datos.
        
        Args:
            product_id: ID del producto a eliminar
            
        Raises:
            ProductNotFoundError: si el producto no existe
            
        Ejemplo:
            repo.delete(1)
            # El producto con ID 1 ha sido eliminado
        """
        pass
    
    @abstractmethod
    def find_available(self) -> List[Product]:
        """
        Obtiene SOLO los productos que tienen stock > 0.
        
        Retorna:
            List[Product]: lista de productos disponibles
            
        Ejemplo:
            available = repo.find_available()
            # Retorna solo productos con stock > 0
        """
        pass
    
    @abstractmethod
    def find_by_brand(self, brand: str) -> List[Product]:
        """
        Filtra productos por marca.
        
        Args:
            brand: nombre de la marca (ej: "Nike", "Adidas")
            
        Retorna:
            List[Product]: productos de esa marca
            
        Ejemplo:
            nike_products = repo.find_by_brand("Nike")
            # Retorna: [Product(brand="Nike"), Product(brand="Nike"), ...]
        """
        pass
    
    @abstractmethod
    def find_by_category(self, category: str) -> List[Product]:
        """
        Filtra productos por categoría.
        
        Args:
            category: categoría (ej: "Running", "Casual", "Formal")
            
        Retorna:
            List[Product]: productos de esa categoría
            
        Ejemplo:
            running = repo.find_by_category("Running")
            # Retorna: [Product(category="Running"), ...]
        """
        pass
    
    @abstractmethod
    def find_by_filters(self, filters: Dict[str, Any]) -> List[Product]:
        """
        Búsqueda avanzada con múltiples filtros.
        
        Args:
            filters: diccionario con criterios de búsqueda
                    Ejemplo: {"brand": "Nike", "category": "Running", "min_price": 100}
            
        Retorna:
            List[Product]: productos que coinciden con los filtros
            
        Ejemplo:
            results = repo.find_by_filters({
                "brand": "Nike",
                "category": "Running",
                "min_price": 100,
                "max_price": 150
            })
        """
        pass


class IChatRepository(ABC):
    """
    Interface (contrato) para acceder a mensajes de chat.
    
    Define QUÉ operaciones podemos hacer con mensajes,
    pero NO CÓMO las almacenamos.
    
    Relación con ChatMessage:
    - ChatMessage es la entidad (qué es un mensaje)
    - IChatRepository define cómo guardarlo y recuperarlo
    """
    
    @abstractmethod
    def save_message(self, message: ChatMessage) -> ChatMessage:
        """
        Guarda un mensaje en la base de datos.
        
        Args:
            message: entidad ChatMessage a guardar
            
        Retorna:
            ChatMessage: el mensaje guardado (con ID asignado)
            
        Ejemplo:
            msg = ChatMessage(
                session_id="user123",
                role="user",
                message="¿Qué zapatos me recomiendas?"
                # id=None
            )
            
            saved = repo.save_message(msg)
            # saved.id es ahora 1 (asignado por la BD)
        """
        pass
    
    @abstractmethod
    def get_messages_by_session(self, session_id: str) -> List[ChatMessage]:
        """
        Obtiene TODOS los mensajes de una sesión (usuario).
        
        Args:
            session_id: identificador único del usuario
            
        Retorna:
            List[ChatMessage]: todos los mensajes de esa sesión
            
        Nota:
            Retorna todos los mensajes. Para limitar, usa get_recent_messages.
            
        Ejemplo:
            messages = repo.get_messages_by_session("user123")
            # Retorna: [ChatMessage(...), ChatMessage(...), ...]
        """
        pass
    
    @abstractmethod
    def get_recent_messages(self, session_id: str, limit: int = 6) -> List[ChatMessage]:
        """
        Obtiene los ÚLTIMOS N mensajes de una sesión.
        
        Útil para mantener contexto conversacional sin cargar
        TODOS los mensajes del historial.
        
        Args:
            session_id: identificador del usuario
            limit: número máximo de mensajes a retornar (default: 6)
            
        Retorna:
            List[ChatMessage]: los últimos N mensajes, ordenados por antigüedad
            
        Ejemplo:
            recent = repo.get_recent_messages("user123", limit=6)
            # Retorna: los últimos 6 mensajes
        """
        pass
    
    @abstractmethod
    def delete_session(self, session_id: str) -> None:
        """
        Elimina TODOS los mensajes de una sesión.
        
        Útil cuando un usuario cierra sesión o queremos resetear su historial.
        
        Args:
            session_id: identificador del usuario
            
        Ejemplo:
            repo.delete_session("user123")
            # Todos los mensajes de user123 han sido eliminados
        """
        pass
    
    @abstractmethod
    def get_all_sessions(self) -> List[str]:
        """
        Obtiene la lista de todos los session_ids (usuarios).
        
        Retorna:
            List[str]: lista de identificadores de sesión únicos
            
        Ejemplo:
            sessions = repo.get_all_sessions()
            # Retorna: ["user123", "user456", "user789"]
        """
        pass
    
    @abstractmethod
    def message_count_by_session(self, session_id: str) -> int:
        """
        Cuenta cuántos mensajes tiene una sesión.
        
        Args:
            session_id: identificador del usuario
            
        Retorna:
            int: número total de mensajes
            
        Ejemplo:
            count = repo.message_count_by_session("user123")
            # Retorna: 42 (tiene 42 mensajes en total)
        """
        pass
