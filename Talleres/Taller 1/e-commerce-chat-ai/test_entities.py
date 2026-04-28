"""
Script de prueba para las entidades del dominio.
Verifica que las validaciones funcionan correctamente.
"""

import sys
sys.path.insert(0, '/home/incognauta/Escritorio/Arc_Software/Talleres/Taller 1/e-commerce-chat-ai')

from src.domain.entities import Product, ChatMessage, ChatContext
from datetime import datetime

print("=" * 60)
print("PRUEBAS DE ENTIDADES DEL DOMINIO")
print("=" * 60)

# TEST 1: Crear un producto válido
print("\n✅ TEST 1: Crear un producto válido")
try:
    product = Product(
        name="Nike Air Zoom Pegasus",
        brand="Nike",
        category="Running",
        size=42,
        color="Negro",
        price=120.0,
        stock=5
    )
    print(f"   Producto creado: {product.name}")
    print(f"   Disponible: {product.is_available()}")
    print(f"   Stock: {product.stock}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 2: Intentar crear un producto con precio negativo (DEBE FALLAR)
print("\n❌ TEST 2: Intentar precio negativo (DEBE FALLAR)")
try:
    product_invalid = Product(
        name="Adidas",
        brand="Adidas",
        category="Running",
        size=40,
        color="Blanco",
        price=-50.0,
        stock=10
    )
except ValueError as e:
    print(f"   ✅ Validación funcionó. Error capturado: {e}")

# TEST 3: Intentar crear un producto con stock negativo (DEBE FALLAR)
print("\n❌ TEST 3: Intentar stock negativo (DEBE FALLAR)")
try:
    product_invalid = Product(
        name="Puma",
        brand="Puma",
        category="Casual",
        size=39,
        color="Azul",
        price=80.0,
        stock=-5
    )
except ValueError as e:
    print(f"   ✅ Validación funcionó. Error capturado: {e}")

# TEST 4: Reducir stock
print("\n✅ TEST 4: Reducir stock")
try:
    product.reduce_stock(2)
    print(f"   Stock después de reduce_stock(2): {product.stock}")
    print(f"   Disponible: {product.is_available()}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 5: Intentar reducir más stock del que hay (DEBE FALLAR)
print("\n❌ TEST 5: Reducir más stock del que hay (DEBE FALLAR)")
try:
    product.reduce_stock(100)
except ValueError as e:
    print(f"   ✅ Validación funcionó. Error capturado: {e}")

# TEST 6: Aumentar stock
print("\n✅ TEST 6: Aumentar stock")
try:
    product.increase_stock(10)
    print(f"   Stock después de increase_stock(10): {product.stock}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 7: Crear un mensaje válido del usuario
print("\n✅ TEST 7: Crear mensaje del usuario")
try:
    msg_user = ChatMessage(
        session_id="user123",
        role="user",
        message="¿Qué zapatos me recomiendas para correr?"
    )
    print(f"   Mensaje: '{msg_user.message}'")
    print(f"   Es mensaje del usuario: {msg_user.is_user_message()}")
    print(f"   Es mensaje de la IA: {msg_user.is_assistant_message()}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 8: Intentar crear mensaje con role inválido (DEBE FALLAR)
print("\n❌ TEST 8: Role inválido (DEBE FALLAR)")
try:
    msg_invalid = ChatMessage(
        session_id="user123",
        role="invalid_role",
        message="Mensaje"
    )
except ValueError as e:
    print(f"   ✅ Validación funcionó. Error capturado: {e}")

# TEST 9: Crear mensaje de la IA
print("\n✅ TEST 9: Crear mensaje de la IA")
try:
    msg_assistant = ChatMessage(
        session_id="user123",
        role="assistant",
        message="Te recomiendo Nike Air Zoom Pegasus para running"
    )
    print(f"   Mensaje: '{msg_assistant.message}'")
    print(f"   Es mensaje del usuario: {msg_assistant.is_user_message()}")
    print(f"   Es mensaje de la IA: {msg_assistant.is_assistant_message()}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 10: Crear contexto y añadir mensajes
print("\n✅ TEST 10: ChatContext - Añadir y formatear mensajes")
try:
    context = ChatContext(session_id="user123")
    context.add_message(msg_user)
    context.add_message(msg_assistant)
    
    print(f"   Mensajes en contexto: {len(context.messages)}")
    print(f"\n   Contexto formateado para Gemini:")
    print("   " + "="*50)
    print(context.format_for_prompt().replace("\n", "\n   "))
    print("   " + "="*50)
except Exception as e:
    print(f"   ❌ Error: {e}")

# TEST 11: Intentar añadir mensaje de otra sesión (DEBE FALLAR)
print("\n❌ TEST 11: Mensaje de otra sesión (DEBE FALLAR)")
try:
    msg_other_session = ChatMessage(
        session_id="user456",  # Diferente
        role="user",
        message="Otro mensaje"
    )
    context.add_message(msg_other_session)
except ValueError as e:
    print(f"   ✅ Validación funcionó. Error capturado: {e}")

# TEST 12: Verificar que max_messages funciona
print("\n✅ TEST 12: max_messages - Elimina mensajes antiguos")
try:
    context2 = ChatContext(session_id="user456", max_messages=3)
    
    for i in range(5):
        msg = ChatMessage(
            session_id="user456",
            role="user" if i % 2 == 0 else "assistant",
            message=f"Mensaje {i+1}"
        )
        context2.add_message(msg)
    
    print(f"   Se añadieron 5 mensajes pero max_messages=3")
    print(f"   Mensajes en contexto: {len(context2.messages)}")
    print(f"   Mensajes recientes: {[m.message for m in context2.get_recent_messages()]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 60)
print("✅ TODAS LAS PRUEBAS COMPLETADAS")
print("=" * 60)
