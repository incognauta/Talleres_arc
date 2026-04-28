"""
Test para validar que los DTOs funcionan correctamente.
"""

import sys
sys.path.insert(0, '/home/incognauta/Escritorio/Arc_Software/Talleres/Taller 1/e-commerce-chat-ai')

from src.application.dtos import (
    ProductDTO, ProductResponseDTO,
    ChatMessageRequestDTO, ChatMessageResponseDTO
)
from pydantic import ValidationError
from datetime import datetime

print("=" * 70)
print("PRUEBAS DE DTOs (Data Transfer Objects)")
print("=" * 70)

# TEST 1: Crear un ProductDTO válido
print("\n✅ TEST 1: Crear ProductDTO válido")
try:
    product_dto = ProductDTO(
        name="Nike Air Zoom",
        brand="Nike",
        category="Running",
        size=42,
        color="Negro",
        price=120.0,
        stock=5
    )
    print(f"   ProductDTO creado exitosamente")
    print(f"   Nombre: {product_dto.name}")
    print(f"   Precio: {product_dto.price}")
    print(f"   Stock: {product_dto.stock}")
except ValidationError as e:
    print(f"   ❌ Error: {e}")

# TEST 2: Intentar crear ProductDTO con precio negativo (DEBE FALLAR)
print("\n❌ TEST 2: ProductDTO con precio negativo (DEBE FALLAR)")
try:
    invalid_dto = ProductDTO(
        name="Adidas",
        brand="Adidas",
        category="Running",
        size=40,
        color="Blanco",
        price=-50.0,  # ← Inválido
        stock=10
    )
except ValidationError as e:
    print(f"   ✅ Validación funcionó. Error capturado:")
    print(f"   {e.errors()[0]['msg']}")

# TEST 3: Intentar crear ProductDTO con stock negativo (DEBE FALLAR)
print("\n❌ TEST 3: ProductDTO con stock negativo (DEBE FALLAR)")
try:
    invalid_dto = ProductDTO(
        name="Puma",
        brand="Puma",
        category="Casual",
        size=39,
        color="Azul",
        price=80.0,
        stock=-5  # ← Inválido
    )
except ValidationError as e:
    print(f"   ✅ Validación funcionó. Error capturado:")
    print(f"   {e.errors()[0]['msg']}")

# TEST 4: Intentar crear ProductDTO con nombre vacío (DEBE FALLAR)
print("\n❌ TEST 4: ProductDTO con nombre vacío (DEBE FALLAR)")
try:
    invalid_dto = ProductDTO(
        name="",  # ← Inválido
        brand="Nike",
        category="Running",
        size=42,
        color="Negro",
        price=120.0,
        stock=5
    )
except ValidationError as e:
    print(f"   ✅ Validación funcionó. Error capturado:")
    print(f"   {e.errors()[0]['msg']}")

# TEST 5: Crear ProductResponseDTO (con ID)
print("\n✅ TEST 5: Crear ProductResponseDTO (con ID)")
try:
    response_dto = ProductResponseDTO(
        id=1,
        name="Nike Air Zoom",
        brand="Nike",
        category="Running",
        size=42,
        color="Negro",
        price=120.0,
        stock=5
    )
    print(f"   ProductResponseDTO creado exitosamente")
    print(f"   ID: {response_dto.id}")
    print(f"   Nombre: {response_dto.name}")
except ValidationError as e:
    print(f"   ❌ Error: {e}")

# TEST 6: Crear ChatMessageRequestDTO válido
print("\n✅ TEST 6: Crear ChatMessageRequestDTO válido")
try:
    chat_request = ChatMessageRequestDTO(
        session_id="user123",
        message="¿Qué zapatos me recomiendas para correr?"
    )
    print(f"   ChatMessageRequestDTO creado exitosamente")
    print(f"   Session ID: {chat_request.session_id}")
    print(f"   Mensaje: {chat_request.message}")
except ValidationError as e:
    print(f"   ❌ Error: {e}")

# TEST 7: Intentar crear ChatMessageRequestDTO con mensaje vacío (DEBE FALLAR)
print("\n❌ TEST 7: ChatMessageRequestDTO con mensaje vacío (DEBE FALLAR)")
try:
    invalid_chat = ChatMessageRequestDTO(
        session_id="user123",
        message=""  # ← Inválido
    )
except ValidationError as e:
    print(f"   ✅ Validación funcionó. Error capturado:")
    print(f"   {e.errors()[0]['msg']}")

# TEST 8: Intentar crear ChatMessageRequestDTO con session_id vacío (DEBE FALLAR)
print("\n❌ TEST 8: ChatMessageRequestDTO con session_id vacío (DEBE FALLAR)")
try:
    invalid_chat = ChatMessageRequestDTO(
        session_id="",  # ← Inválido
        message="Hola"
    )
except ValidationError as e:
    print(f"   ✅ Validación funcionó. Error capturado:")
    print(f"   {e.errors()[0]['msg']}")

# TEST 9: Crear ChatMessageResponseDTO
print("\n✅ TEST 9: Crear ChatMessageResponseDTO")
try:
    chat_response = ChatMessageResponseDTO(
        user_message="¿Qué zapatos me recomiendas?",
        assistant_response="Te recomiendo Nike Air Zoom Pegasus...",
        timestamp=datetime.now()
    )
    print(f"   ChatMessageResponseDTO creado exitosamente")
    print(f"   Usuario: {chat_response.user_message}")
    print(f"   Asistente: {chat_response.assistant_response[:50]}...")
except ValidationError as e:
    print(f"   ❌ Error: {e}")

# TEST 10: Convertir DTO a dict (para JSON)
print("\n✅ TEST 10: Convertir DTO a dict para JSON")
try:
    product_dto = ProductDTO(
        name="Nike Air Zoom",
        brand="Nike",
        category="Running",
        size=42,
        color="Negro",
        price=120.0,
        stock=5
    )
    # Convertir a dict
    product_dict = product_dto.model_dump()
    print(f"   DTO convertido a dict:")
    print(f"   {product_dict}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 11: Convertir JSON a DTO (JSON parsing)
print("\n✅ TEST 11: Convertir JSON a DTO (JSON parsing)")
try:
    import json
    
    # Simular JSON del cliente
    json_data = {
        "session_id": "user456",
        "message": "¿Zapatos para caminar?"
    }
    
    # Pydantic lo valida automáticamente
    chat_dto = ChatMessageRequestDTO(**json_data)
    print(f"   JSON parseado exitosamente a ChatMessageRequestDTO")
    print(f"   Session: {chat_dto.session_id}")
    print(f"   Mensaje: {chat_dto.message}")
except ValidationError as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 70)
print("✅ TODAS LAS PRUEBAS DE DTOs COMPLETADAS")
print("=" * 70)
