"""
Entidades del Dominio - Lógica de Negocio Pura

Este módulo contiene las entidades principales que representan
conceptos del negocio: Producto, Mensaje de Chat y Contexto.

IMPORTANTE: Estas entidades NO dependen de frameworks externos,
bases de datos o APIs. Son lógica de negocio pura.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Product:
    """
    Representa un producto (zapato) en el e-commerce.
    
    Esta es una entidad de dominio que contiene:
    - Datos del producto (nombre, precio, stock, etc.)
    - Validaciones de negocio (precio > 0, stock >= 0)
    - Comportamiento (is_available, reduce_stock, etc.)
    
    Ejemplo:
        product = Product(
            name="Nike Air Zoom",
            brand="Nike",
            category="Running",
            size=42,
            color="Negro",
            price=120.0,
            stock=5
        )
        
        # Verificar disponibilidad
        if product.is_available():
            product.reduce_stock(1)  # Reduce a 4
    """
    
    id: Optional[int] = None  # None cuando es nuevo, se genera en BD
    name: str = ""
    brand: str = ""
    category: str = ""
    size: int = 0
    color: str = ""
    price: float = 0.0
    stock: int = 0
    description: str = ""
    
    def __post_init__(self):
        """
        Validaciones después de crear la instancia.
        
        Python llama automáticamente a este método después de __init__.
        Aquí validamos las reglas de negocio.
        
        ¿Por qué aquí y no en __init__?
        Porque dataclasses genera __init__ automáticamente,
        así que usamos __post_init__ para validaciones.
        """
        # Validación 1: El nombre no puede estar vacío
        if not self.name or not self.name.strip():
            raise ValueError("El nombre del producto no puede estar vacío")
        
        # Validación 2: El precio debe ser positivo
        # Regla de negocio: no permitimos precios <= 0
        if self.price <= 0:
            raise ValueError(f"El precio debe ser mayor a 0, recibido: {self.price}")
        
        # Validación 3: El stock no puede ser negativo
        # Regla de negocio: no permitimos stock negativo
        if self.stock < 0:
            raise ValueError(f"El stock no puede ser negativo, recibido: {self.stock}")
        
        # Validación 4: La talla debe ser válida
        if self.size <= 0 or self.size > 50:
            raise ValueError(f"Talla inválida: {self.size}. Debe estar entre 1 y 50")
    
    def is_available(self) -> bool:
        """
        Verifica si el producto está disponible (tiene stock).
        
        Retorna:
            bool: True si stock > 0, False en caso contrario
            
        Ejemplo:
            product = Product(..., stock=5)
            product.is_available()  # Retorna True
            
            product = Product(..., stock=0)
            product.is_available()  # Retorna False
        """
        return self.stock > 0
    
    def reduce_stock(self, quantity: int) -> None:
        """
        Reduce el stock del producto.
        
        Validaciones:
        - quantity debe ser positivo
        - no permitimos stock negativo
        
        Args:
            quantity: cantidad a reducir
            
        Raises:
            ValueError: si la cantidad es inválida o dejaría stock negativo
            
        Ejemplo:
            product = Product(..., stock=10)
            product.reduce_stock(3)  # stock ahora es 7
            product.reduce_stock(10)  # Lanza ValueError: stock insuficiente
        """
        if quantity <= 0:
            raise ValueError(f"Cantidad a reducir debe ser positiva, recibido: {quantity}")
        
        if self.stock - quantity < 0:
            raise ValueError(
                f"Stock insuficiente. Disponible: {self.stock}, "
                f"solicitado: {quantity}"
            )
        
        self.stock -= quantity
    
    def increase_stock(self, quantity: int) -> None:
        """
        Aumenta el stock del producto (para reabastecimiento).
        
        Args:
            quantity: cantidad a aumentar
            
        Raises:
            ValueError: si la cantidad es inválida (negativa o cero)
            
        Ejemplo:
            product = Product(..., stock=5)
            product.increase_stock(10)  # stock ahora es 15
        """
        if quantity <= 0:
            raise ValueError(f"Cantidad a aumentar debe ser positiva, recibido: {quantity}")
        
        self.stock += quantity


@dataclass
class ChatMessage:
    """
    Representa un mensaje en la conversación usuario-IA.
    
    Cada mensaje pertenece a una sesión (usuario) y tiene:
    - session_id: identifica al usuario
    - role: quién envía ("user" o "assistant")
    - message: contenido del mensaje
    - timestamp: cuándo se envió
    
    Ejemplo:
        # Mensaje del usuario
        msg_user = ChatMessage(
            session_id="user123",
            role="user",
            message="¿Qué zapatos me recomiendas para correr?"
        )
        
        # Respuesta de la IA
        msg_assistant = ChatMessage(
            session_id="user123",
            role="assistant",
            message="Te recomiendo Nike Air Zoom..."
        )
    """
    
    id: Optional[int] = None
    session_id: str = ""
    role: str = ""  # "user" o "assistant"
    message: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """
        Validaciones de reglas de negocio para mensajes.
        """
        # Validación 1: session_id no puede estar vacío
        if not self.session_id or not self.session_id.strip():
            raise ValueError("session_id no puede estar vacío")
        
        # Validación 2: role debe ser "user" o "assistant"
        valid_roles = {"user", "assistant"}
        if self.role not in valid_roles:
            raise ValueError(
                f"Role inválido: '{self.role}'. Debe ser 'user' o 'assistant'"
            )
        
        # Validación 3: message no puede estar vacío
        if not self.message or not self.message.strip():
            raise ValueError("El mensaje no puede estar vacío")
    
    def is_user_message(self) -> bool:
        """
        Verifica si el mensaje es del usuario.
        
        Retorna:
            bool: True si role == "user"
            
        Ejemplo:
            msg = ChatMessage(..., role="user", ...)
            msg.is_user_message()  # Retorna True
        """
        return self.role == "user"
    
    def is_assistant_message(self) -> bool:
        """
        Verifica si el mensaje es de la IA.
        
        Retorna:
            bool: True si role == "assistant"
            
        Ejemplo:
            msg = ChatMessage(..., role="assistant", ...)
            msg.is_assistant_message()  # Retorna True
        """
        return self.role == "assistant"


@dataclass
class ChatContext:
    """
    Representa el contexto conversacional (memoria de la conversación).
    
    Problema: Si el usuario pregunta "Talla 42" sin decir qué busca,
    la IA no entiende el contexto. Necesita recordar que antes
    preguntó "¿zapatos para correr?"
    
    Solución: ChatContext mantiene los últimos N mensajes para que
    Gemini AI tenga "memoria" de la conversación.
    
    Ejemplo:
        context = ChatContext(session_id="user123")
        
        # Añadir mensajes
        context.add_message(ChatMessage(
            session_id="user123",
            role="user",
            message="Busco zapatos para correr"
        ))
        
        context.add_message(ChatMessage(
            session_id="user123",
            role="assistant",
            message="Te recomiendo Nike Air Zoom..."
        ))
        
        # Enviar contexto a Gemini
        prompt = context.format_for_prompt()
    """
    
    session_id: str = ""
    messages: List[ChatMessage] = field(default_factory=list)
    max_messages: int = 6  # Recordar los últimos 6 mensajes
    
    def __post_init__(self):
        """Validar que max_messages sea válido."""
        if self.max_messages <= 0:
            raise ValueError("max_messages debe ser mayor a 0")
    
    def add_message(self, message: ChatMessage) -> None:
        """
        Añade un mensaje al contexto.
        
        Si se supera max_messages, se elimina el más antiguo
        (FIFO: First In, First Out).
        
        Args:
            message: ChatMessage a añadir
            
        Raises:
            ValueError: si el mensaje no pertenece a esta sesión
            
        Ejemplo:
            context = ChatContext(session_id="user123")
            msg = ChatMessage(session_id="user123", role="user", message="Hola")
            context.add_message(msg)
        """
        # Validar que el mensaje pertenece a esta sesión
        if message.session_id != self.session_id:
            raise ValueError(
                f"El mensaje pertenece a otra sesión. "
                f"Esperado: {self.session_id}, recibido: {message.session_id}"
            )
        
        # Añadir el mensaje
        self.messages.append(message)
        
        # Si excedemos el máximo, eliminar el más antiguo
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)  # Elimina el primer elemento (más antiguo)
    
    def get_recent_messages(self, n: Optional[int] = None) -> List[ChatMessage]:
        """
        Obtiene los últimos N mensajes.
        
        Si n no se especifica, usa max_messages.
        
        Args:
            n: número de mensajes a retornar (opcional)
            
        Retorna:
            List[ChatMessage]: lista con los últimos N mensajes
            
        Ejemplo:
            context = ChatContext(session_id="user123", max_messages=6)
            # Si hay 10 mensajes, retorna los últimos 6
            recent = context.get_recent_messages()
            
            # O específicamente los últimos 3
            last_3 = context.get_recent_messages(3)
        """
        if n is None:
            n = self.max_messages
        
        # Retorna los últimos N mensajes usando slicing
        return self.messages[-n:] if len(self.messages) > 0 else []
    
    def format_for_prompt(self) -> str:
        """
        Formatea todos los mensajes para enviar a Gemini.
        
        Convierte la lista de mensajes en un string legible
        que podemos incluir en el prompt para Gemini.
        
        Formato:
            User: mensaje del usuario
            Assistant: respuesta de la IA
            User: siguiente pregunta
            ...
        
        Retorna:
            str: mensajes formateados como texto
            
        Ejemplo:
            context = ChatContext(session_id="user123")
            # ... añadir mensajes ...
            formatted = context.format_for_prompt()
            # Retorna:
            # User: ¿Zapatos para correr?
            # Assistant: Te recomiendo Nike...
            # User: Talla 42
        """
        if not self.messages:
            return ""
        
        formatted_messages = []
        for msg in self.messages:
            # Capitalizar el role (user -> User, assistant -> Assistant)
            role_formatted = msg.role.capitalize()
            formatted_messages.append(f"{role_formatted}: {msg.message}")
        
        # Unir todos los mensajes con saltos de línea
        return "\n".join(formatted_messages)
    
    def clear(self) -> None:
        """
        Limpia todo el historial de mensajes.
        
        Útil cuando una sesión termina o queremos reset.
        """
        self.messages.clear()
