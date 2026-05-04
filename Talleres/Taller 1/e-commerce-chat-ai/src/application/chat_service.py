"""
Servicio de Aplicación para Chat (Chat Service Layer)

Este módulo contiene la lógica de casos de uso relacionados con el chat inteligente.
Orquesta entre múltiples componentes:
- ProductRepository: para obtener inventario
- ChatRepository: para guardar/obtener historial
- GeminiService: para generar respuestas con IA (futuro)

Responsabilidades:
- Procesar mensajes del usuario
- Generar contexto conversacional
- Guardar historial de chat
- Obtener/limpiar historial por sesión

Flujo típico de procesamiento de mensaje:
    1. Cliente envía mensaje: "¿Zapatos Nike para correr?"
    2. Endpoint recibe → deserializa a ChatMessageRequestDTO
    3. Endpoint llama ChatService.process_message(dto)
    4. ChatService obtiene productos del inventario
    5. ChatService obtiene últimos 6 mensajes de la sesión
    6. ChatService crea contexto conversacional
    7. ChatService llama GeminiService (futuro) con: mensaje + productos + contexto
    8. IA retorna: "Te recomiendo Nike Air Zoom Pegasus..."
    9. ChatService guarda: mensaje del usuario
    10. ChatService guarda: respuesta del asistente
    11. ChatService retorna ChatMessageResponseDTO
    12. Endpoint serializa → JSON → cliente

Ejemplo de uso:
    # Con inyección de dependencias
    service = ChatService(
        product_repo=product_repo,
        chat_repo=chat_repo,
        ai_service=gemini_service  # Futuro
    )
    
    # Procesar mensaje
    request = ChatMessageRequestDTO(
        session_id="user123",
        message="¿Zapatos Nike?"
    )
    response = service.process_message(request)
    
    # Obtener historial
    history = service.get_session_history("user123", limit=6)
"""

from typing import List
from datetime import datetime
from src.domain.entities import ChatMessage, ChatContext, Product
from src.domain.repositories import IProductRepository, IChatRepository
from src.domain.exceptions import ChatServiceError
from src.application.dtos import (
    ChatMessageRequestDTO,
    ChatMessageResponseDTO,
    ChatHistoryDTO
)


class ChatService:
    """
    Servicio de aplicación para gestionar el chat con IA.
    
    Orquesta la interacción entre repositorios y servicios externos para
    proporcionar una experiencia de chat inteligente con contexto.
    
    Attributes:
        product_repo (IProductRepository): Repositorio de productos
        chat_repo (IChatRepository): Repositorio de mensajes de chat
        ai_service (object): Servicio de IA (futuro: GeminiService)
    
    Example:
        >>> service = ChatService(
        ...     product_repo=product_repo,
        ...     chat_repo=chat_repo,
        ...     ai_service=None  # Por ahora None, futuro GeminiService
        ... )
        >>> request = ChatMessageRequestDTO(
        ...     session_id="user123",
        ...     message="¿Zapatos para correr?"
        ... )
        >>> response = service.process_message(request)
    """
    
    def __init__(
        self,
        product_repo: IProductRepository,
        chat_repo: IChatRepository,
        ai_service=None  # Por ahora opcional, será GeminiService en futuro
    ):
        """
        Inicializa el servicio de chat.
        
        Args:
            product_repo (IProductRepository): Inyección de repositorio de productos
            chat_repo (IChatRepository): Inyección de repositorio de chat
            ai_service (optional): Servicio de IA (futuro)
        
        Raises:
            ValueError: Si los repositorios son None
        
        Example:
            >>> service = ChatService(product_repo, chat_repo)
        """
        if not product_repo or not chat_repo:
            raise ValueError("product_repo y chat_repo no pueden ser None")
        
        self.product_repo = product_repo
        self.chat_repo = chat_repo
        self.ai_service = ai_service
    
    def process_message(self, request: ChatMessageRequestDTO) -> ChatMessageResponseDTO:
        """
        Procesa un mensaje del usuario y genera una respuesta.
        
        Flujo completo:
        1. Obtiene todos los productos del inventario
        2. Obtiene el historial reciente (últimos 6 mensajes)
        3. Crea contexto conversacional con el historial
        4. Llama al servicio de IA (futuro) con mensaje + productos + contexto
        5. Crea entidad ChatMessage para el mensaje del usuario
        6. Crea entidad ChatMessage para la respuesta del asistente
        7. Guarda ambos mensajes en el repositorio
        8. Retorna ChatMessageResponseDTO
        
        Args:
            request (ChatMessageRequestDTO): Mensaje del usuario
        
        Returns:
            ChatMessageResponseDTO: Respuesta generada
        
        Raises:
            ChatServiceError: Si hay error al procesar el mensaje
        
        Example:
            >>> request = ChatMessageRequestDTO(
            ...     session_id="user123",
            ...     message="Hola, busco zapatos Nike para correr"
            ... )
            >>> response = service.process_message(request)
            >>> print(response.assistant_response)
            'Te recomiendo Nike Air Zoom Pegasus...'
        """
        try:
            # PASO 1: Obtener productos disponibles
            products = self.product_repo.get_all()
            
            # PASO 2: Obtener historial reciente (últimos 6 mensajes)
            history_messages = self.chat_repo.get_recent_messages(
                session_id=request.session_id,
                limit=6
            )
            
            # PASO 3: Crear contexto conversacional
            chat_context = ChatContext(messages=history_messages)
            
            # PASO 4: Preparar respuesta (por ahora simulada, futuro: IA real)
            assistant_response = self._generate_response(
                user_message=request.message,
                products=products,
                context=chat_context
            )
            
            # PASO 5: Crear entidades de mensajes
            user_message = ChatMessage(
                session_id=request.session_id,
                role="user",
                message=request.message,
                timestamp=datetime.utcnow()
            )
            
            assistant_message = ChatMessage(
                session_id=request.session_id,
                role="assistant",
                message=assistant_response,
                timestamp=datetime.utcnow()
            )
            
            # PASO 6: Guardar mensajes en repositorio
            self.chat_repo.save_message(request.session_id, user_message)
            self.chat_repo.save_message(request.session_id, assistant_message)
            
            # PASO 7: Retornar respuesta
            return ChatMessageResponseDTO(
                user_message=request.message,
                assistant_response=assistant_response,
                timestamp=datetime.utcnow()
            )
        
        except Exception as e:
            raise ChatServiceError(f"Error al procesar mensaje: {str(e)}")
    
    def get_session_history(
        self,
        session_id: str,
        limit: int = 10
    ) -> ChatHistoryDTO:
        """
        Obtiene el historial completo de una sesión de chat.
        
        Args:
            session_id (str): Identificador de la sesión/usuario
            limit (int): Cantidad máxima de mensajes a retornar (default: 10)
        
        Returns:
            ChatHistoryDTO: Historial con todos los mensajes
        
        Raises:
            ChatServiceError: Si hay error al obtener el historial
        
        Example:
            >>> history = service.get_session_history("user123", limit=20)
            >>> print(f"Total de mensajes: {len(history.messages)}")
            >>> for msg in history.messages:
            ...     print(f"[{msg['role']}] {msg['message']}")
        """
        try:
            messages = self.chat_repo.get_messages_by_session(
                session_id=session_id
            )
            
            # Convertir mensajes a diccionarios
            messages_dict = [
                {
                    "role": msg.role,
                    "message": msg.message,
                    "timestamp": msg.timestamp
                }
                for msg in messages
            ]
            
            return ChatHistoryDTO(
                session_id=session_id,
                messages=messages_dict
            )
        
        except Exception as e:
            raise ChatServiceError(f"Error al obtener historial: {str(e)}")
    
    def clear_session_history(self, session_id: str) -> bool:
        """
        Elimina todo el historial de chat de una sesión.
        
        Útil para:
        - Iniciar una conversación nueva
        - Limpiar datos después de logoff
        - Borrar información sensible
        
        Args:
            session_id (str): Identificador de la sesión a limpiar
        
        Returns:
            bool: True si se limpió, False si no encontró historial
        
        Example:
            >>> cleared = service.clear_session_history("user123")
            >>> print("Historial limpiado" if cleared else "No había historial")
        """
        try:
            self.chat_repo.delete_session(session_id)
            return True
        except Exception as e:
            raise ChatServiceError(f"Error al limpiar historial: {str(e)}")
    
    # ========================================================================
    # Métodos auxiliares privados
    # ========================================================================
    
    def _generate_response(
        self,
        user_message: str,
        products: List[Product],
        context: ChatContext
    ) -> str:
        """
        Genera una respuesta al mensaje del usuario.
        
        Por ahora, retorna una respuesta simulada.
        Futuro: Integrar con GeminiService para IA real.
        
        Args:
            user_message (str): Mensaje del usuario
            products (List[Product]): Productos disponibles para recomendar
            context (ChatContext): Contexto de conversación anterior
        
        Returns:
            str: Respuesta generada
        
        Example:
            >>> response = self._generate_response(
            ...     "¿Zapatos Nike?",
            ...     products,
            ...     context
            ... )
            >>> print(response)
            'Tenemos Nike Air Zoom Pegasus...'
        """
        # POR AHORA: Respuesta simulada
        # FUTURO: Aquí iría self.ai_service.generate_response(...)
        
        if not products:
            return "Lo siento, no tenemos productos disponibles en este momento."
        
        # Respuesta genérica
        response = "Hola! Tenemos disponibles:\n"
        for product in products[:3]:  # Mostrar solo los primeros 3
            response += f"- {product.name} ({product.brand}) - ${product.price}\n"
        response += "\n¿Te interesa alguno de estos?"
        
        return response
    
    def _format_context_for_ai(self, context: ChatContext) -> str:
        """
        Formatea el contexto conversacional para enviar a la IA.
        
        Convierte la lista de mensajes en un string legible para el modelo.
        
        Args:
            context (ChatContext): Contexto conversacional
        
        Returns:
            str: Contexto formateado
        
        Example:
            >>> formatted = self._format_context_for_ai(context)
            >>> print(formatted)
            'Usuario: ¿Zapatos Nike?\\nAsistente: Tenemos...'
        """
        if not context.messages:
            return ""
        
        formatted = "Contexto de la conversación:\n"
        for msg in context.messages:
            role = msg.role.capitalize()
            formatted += f"{role}: {msg.message}\n"
        
        return formatted
    
    def _format_products_for_ai(self, products: List[Product]) -> str:
        """
        Formatea la lista de productos para enviar a la IA.
        
        Args:
            products (List[Product]): Productos disponibles
        
        Returns:
            str: Productos formateados
        
        Example:
            >>> formatted = self._format_products_for_ai(products)
            >>> print(formatted)
            'Productos disponibles:\\n1. Nike Air Zoom...'
        """
        if not products:
            return "No hay productos disponibles."
        
        formatted = "Productos disponibles:\n"
        for i, product in enumerate(products, 1):
            formatted += (
                f"{i}. {product.name} ({product.brand}) - "
                f"${product.price} - Stock: {product.stock}\n"
            )
        
        return formatted
