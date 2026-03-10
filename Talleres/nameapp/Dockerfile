# Dockerfile - Container configuration for Django app

# Imagen base: Python 3.11 slim (150MB, balanceado)
FROM python:3.11-slim

# Variables de entorno para optimizar Python
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Instalar dependencias del sistema para PostgreSQL
# --no-install-recommends: solo paquetes esenciales
# rm -rf /var/lib/apt/lists/*: limpiar cache para reducir tamaño
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no-root para seguridad (UID 1000)
RUN useradd -m -u 1000 appuser

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiar solo requirements primero (optimización de cache)
COPY requirements.txt .

# Instalar dependencias Python
# --no-cache-dir: no guardar cache de pip (reduce tamaño)
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo el código y asignar permisos al usuario
COPY --chown=appuser:appuser . .

# Cambiar a usuario no-root
USER appuser

# Puerto expuesto (Django default)
EXPOSE 8000

# Comando por defecto al iniciar el contenedor
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
