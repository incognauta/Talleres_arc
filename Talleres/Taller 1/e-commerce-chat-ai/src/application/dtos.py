"""
Data Transfer Objects (DTOs) - Capa de Aplicación

Los DTOs son objetos para transferir datos entre capas con validación automática.

¿Por qué DTOs y no usar directamente las entidades del dominio?
- Las entidades del dominio NO deben exponerse al exterior
- Los DTOs validan y transforman datos
- Separación clara entre lo que entra (API) y la lógica interna (dominio)

Flujo:
1. Cliente envía JSON → FastAPI deserializa a DTO
2. DTO valida automáticamente con Pydantic
3. Aplicación convierte DTO → Entidad del dominio
4. Dominio procesa lógica de negocio
5. Aplicación convierte Entidad → DTO de respuesta
6. FastAPI serializa DTO → JSON → Cliente

Ejemplo:
    # Cliente envía
    {"name": "Nike", "price": "abc"}  # ← inválido
    
    # Pydantic lo valida en ProductDTO
    → ValidationError: price debe ser número
    
    # Si es válido
    {"name": "Nike", "price": 120.0}  # ← válido
    
    # Se convierte a Product (entidad)
    → product = Product(name="Nike", price=120.0)
    
    # Se procesa en aplicación
    → saved_product = repo.save(product)
    
    # Se convierte a ProductDTO (respuesta)
    → ProductDTO(id=1, name="Nike", ...)
    
    # Se envía al cliente
    {"id": 1, "name": "Nike", "price": 120.0}
"""

from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


# ============================================================================
# DTOs DE PRODUCTOS
# ============================================================================

class ProductDTO(BaseModel):
    """
    DTO para crear/actualizar un producto.
    
    Usado cuando el cliente envía un producto para crear o actualizar.
    
    Validaciones automáticas con Pydantic:
    - price > 0 (validación personalizada)
    - stock >= 0 (validación personalizada)
    - name no vacío
    
    Ejemplo (válido):
        {
            "name": "Nike Air Zoom",
            "brand": "Nike",
            "category": "Running",
            "size": 42,
            "color": "Negro",
            "price": 120.0,
            "stock": 5
        }
    
    Ejemplo (inválido - price negativo):
        {
            "name": "Nike",
            "price": -50.0  # ← Pydantic lanzará error
        }
    """
    
    name: str
    brand: str
    category: str
    size: int
    color: str
    price: float
    stock: int
    
    class Config:
        """Configuración de Pydantic"""
        # Permitir que se muestre bien en documentación
        title = "Product"
        description = "Schema para crear/actualizar un producto"
    
    @field_validator('price')
    @classmethod
    def validate_price(cls, v):
        """
        Validador personalizado: el precio debe ser > 0.
        
        Pydantic lo llama automáticamente.
        """
        if v <= 0:
            raise ValueError('Price debe ser mayor a 0')
        return v
    
    @field_validator('stock')
    @classmethod
    def validate_stock(cls, v):
        """
        Validador personalizado: el stock no puede ser negativo.
        """
        if v < 0:
            raise ValueError('Stock no puede ser negativo')
        return v
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        """
        Validador personalizado: el nombre no puede estar vacío.
        """
        if not v or not v.strip():
            raise ValueError('Name no puede estar vacío')
        return v.strip()


class ProductResponseDTO(BaseModel):
    """
    DTO para la respuesta de un producto (cuando se retorna al cliente).
    
    Es parecido a ProductDTO pero incluye el ID (que solo existe después de guardar).
    
    Ejemplo de respuesta:
        {
            "id": 1,
            "name": "Nike Air Zoom",
            "brand": "Nike",
            "category": "Running",
            "size": 42,
            "color": "Negro",
            "price": 120.0,
            "stock": 5
        }
    """
    
    id: int
    name: str
    brand: str
    category: str
    size: int
    color: str
    price: float
    stock: int
    
    class Config:
        """Permitir crear DTO desde cualquier objeto con estos atributos"""
        from_attributes = True  # Permite pasar objetos (no solo dicts)


# ============================================================================
# DTOs DE CHAT
# ============================================================================

class ChatMessageRequestDTO(BaseModel):
    """
    DTO para recibir un mensaje del cliente.
    
    Cuando el cliente envía un mensaje de chat, llega en este formato.
    
    Atributos:
    - session_id: identificador del usuario (ej: "user123")
    - message: contenido del mensaje
    
    Validaciones:
    - message no puede estar vacío
    - session_id no puede estar vacío
    
    Ejemplo (válido):
        {
            "session_id": "user123",
            "message": "¿Qué zapatos me recomiendas para correr?"
        }
    
    Ejemplo (inválido - message vacío):
        {
            "session_id": "user123",
            "message": ""  # ← Pydantic lanzará error
        }
    """
    
    session_id: str
    message: str
    
    @field_validator('message')
    @classmethod
    def validate_message(cls, v):
        """El mensaje no puede estar vacío."""
        if not v or not v.strip():
            raise ValueError('Message no puede estar vacío')
        return v.strip()
    
    @field_validator('session_id')
    @classmethod
    def validate_session_id(cls, v):
        """session_id no puede estar vacío."""
        if not v or not v.strip():
            raise ValueError('session_id no puede estar vacío')
        return v.strip()


class ChatMessageResponseDTO(BaseModel):
    """
    DTO para enviar una respuesta de chat al cliente.
    
    Cuando el servicio procesa un mensaje, retorna esto al cliente.
    
    Atributos:
    - user_message: el mensaje que envió el usuario
    - assistant_response: la respuesta de Gemini AI
    - timestamp: cuándo se procesó
    
    Ejemplo de respuesta:
        {
            "user_message": "¿Qué zapatos me recomiendas para correr?",
            "assistant_response": "Te recomiendo Nike Air Zoom Pegasus...",
            "timestamp": "2024-01-15T10:30:00"
        }
    """
    
    user_message: str
    assistant_response: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


class ChatHistoryDTO(BaseModel):
    """
    DTO para mostrar el historial completo de chat de una sesión.
    
    Cuando queremos retornar todo el historial de una conversación.
    
    Atributos:
    - session_id: identificador del usuario
    - messages: lista de todos los mensajes (usuario y asistente)
    
    Estructura de cada mensaje:
        {
            "role": "user",  # o "assistant"
            "message": "¿Qué zapatos...?",
            "timestamp": "2024-01-15T10:30:00"
        }
    
    Ejemplo de respuesta:
        {
            "session_id": "user123",
            "messages": [
                {
                    "role": "user",
                    "message": "¿Qué zapatos me recomiendas?",
                    "timestamp": "2024-01-15T10:30:00"
                },
                {
                    "role": "assistant",
                    "message": "Te recomiendo Nike Air Zoom...",
                    "timestamp": "2024-01-15T10:30:02"
                },
                ...
            ]
        }
    """
    
    session_id: str
    messages: List[dict]  # Lista de {"role": "user"/"assistant", "message": "...", "timestamp": "..."}


class ChatMessageHistoryDTO(BaseModel):
    """
    DTO para cada mensaje individual en el historial.
    
    Estructura simple para cada mensaje del historial.
    """
    
    role: str  # "user" o "assistant"
    message: str
    timestamp: datetime


# ============================================================================
# DTOs PARA BÚSQUEDA Y FILTRADO
# ============================================================================

class ProductSearchFiltersDTO(BaseModel):
    """
    DTO para parámetros de búsqueda de productos.
    
    Todos los filtros son opcionales. Si no se especifica, se ignora.
    
    Ejemplo:
        {
            "brand": "Nike",
            "category": "Running",
            "min_price": 100.0,
            "max_price": 200.0
        }
    """
    
    brand: Optional[str] = None
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    available_only: Optional[bool] = True  # Solo productos con stock
    
    @field_validator('min_price', 'max_price')
    @classmethod
    def validate_prices(cls, v):
        """Los precios deben ser positivos."""
        if v is not None and v < 0:
            raise ValueError('Precio no puede ser negativo')
        return v
