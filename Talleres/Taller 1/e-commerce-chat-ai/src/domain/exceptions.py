"""
Excepciones específicas del dominio.
Representan errores de negocio, no errores técnicos.

IMPORTANTE: Las excepciones del dominio son diferentes a excepciones técnicas.
- Excepción técnica: "Database connection failed"
- Excepción de dominio: "Producto no encontrado" o "Precio inválido"

Las excepciones de dominio comunican problemas de negocio de manera clara.
"""


class ProductNotFoundError(Exception):
    """
    Se lanza cuando se intenta acceder a un producto que no existe.
    
    Esta es una excepción de negocio: el usuario pidió un producto
    que no existe en el inventario.
    
    Ejemplo:
        try:
            product = repo.get_by_id(999)  # No existe
        except ProductNotFoundError as e:
            print(f"Error: {e}")  # "Producto con ID 999 no encontrado"
    """
    
    def __init__(self, product_id: int = None):
        """
        Inicializa la excepción con un mensaje claro.
        
        Args:
            product_id: ID del producto no encontrado (opcional)
        """
        if product_id is not None:
            self.message = f"Producto con ID {product_id} no encontrado"
        else:
            self.message = "Producto no encontrado"
        
        super().__init__(self.message)


class InvalidProductDataError(Exception):
    """
    Se lanza cuando los datos del producto son inválidos.
    
    Ejemplos de datos inválidos:
    - Precio negativo o cero
    - Stock negativo
    - Nombre vacío
    
    Esta es una excepción de dominio: los datos violan reglas de negocio.
    
    Ejemplo:
        try:
            product = Product(name="Nike", price=-50)  # Precio negativo
        except InvalidProductDataError as e:
            print(f"Error: {e}")  # "Precio debe ser > 0"
    """
    
    def __init__(self, field: str = None, reason: str = None):
        """
        Inicializa la excepción con detalles del campo inválido.
        
        Args:
            field: nombre del campo inválido (ej: "price", "stock")
            reason: razón por la que es inválido (ej: "debe ser > 0")
        """
        if field and reason:
            self.message = f"Datos inválidos en campo '{field}': {reason}"
        elif field:
            self.message = f"Datos inválidos en campo '{field}'"
        elif reason:
            self.message = f"Datos inválidos: {reason}"
        else:
            self.message = "Datos del producto inválidos"
        
        super().__init__(self.message)


class ChatServiceError(Exception):
    """
    Se lanza cuando hay un error en el servicio de chat.
    
    Ejemplos:
    - Error al conectar con Gemini AI
    - Error al guardar mensaje en BD
    - Contexto conversacional inválido
    
    Esta es una excepción de dominio: representa un error en la lógica
    de negocio del chat (no un error técnico de la BD).
    
    Ejemplo:
        try:
            response = chat_service.process_message(message)
        except ChatServiceError as e:
            print(f"Error en chat: {e}")
    """
    
    def __init__(self, reason: str = None):
        """
        Inicializa la excepción con la razón del error.
        
        Args:
            reason: descripción del error (ej: "No se pudo procesar el mensaje")
        """
        if reason:
            self.message = f"Error en servicio de chat: {reason}"
        else:
            self.message = "Error en servicio de chat"
        
        super().__init__(self.message)


class ChatMessageValidationError(Exception):
    """
    Se lanza cuando un mensaje de chat tiene datos inválidos.
    
    Ejemplos:
    - Role no es 'user' o 'assistant'
    - Mensaje vacío
    - session_id vacío
    
    Ejemplo:
        try:
            msg = ChatMessage(
                session_id="user123",
                role="invalid",  # Role inválido
                message="Hola"
            )
        except ChatMessageValidationError as e:
            print(f"Error: {e}")
    """
    
    def __init__(self, field: str = None, reason: str = None):
        """
        Inicializa la excepción con detalles de la validación.
        
        Args:
            field: campo que falló la validación
            reason: razón específica
        """
        if field and reason:
            self.message = f"Validación fallida en mensaje - campo '{field}': {reason}"
        elif field:
            self.message = f"Validación fallida en mensaje - campo '{field}'"
        elif reason:
            self.message = f"Validación fallida en mensaje: {reason}"
        else:
            self.message = "Validación fallida en mensaje de chat"
        
        super().__init__(self.message)


class InsufficientStockError(Exception):
    """
    Se lanza cuando no hay suficiente stock para una operación.
    
    Ejemplo:
        try:
            product.reduce_stock(100)  # Solo hay 5
        except InsufficientStockError as e:
            print(f"Error: {e}")  # "Stock insuficiente..."
    """
    
    def __init__(self, available: int = None, requested: int = None):
        """
        Inicializa la excepción con información del stock.
        
        Args:
            available: stock disponible
            requested: stock solicitado
        """
        if available is not None and requested is not None:
            self.message = (
                f"Stock insuficiente. Disponible: {available}, "
                f"solicitado: {requested}"
            )
        else:
            self.message = "Stock insuficiente"
        
        super().__init__(self.message)
