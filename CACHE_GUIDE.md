# 🚀 Guía Rápida: Django sin Problemas de Caché

## Problema Resuelto ✅

Django estaba cacheando templates compilados, causando errores al cambiar archivos. Hemos optimizado la configuración para **desarrollo sin caché**.

## Tres Formas de Ejecutar el Servidor

### Opción 1: Script Automático (Recomendado) 🎯
```bash
cd /home/incognauta/Escritorio/Arc_Software/djangocourse
bash run_server.sh
```
- ✅ Limpia caché automáticamente
- ✅ Mata procesos anteriores
- ✅ Inicia servidor limpio

### Opción 2: Comando Django Personalizado
```bash
# Limpiar caché primero
python manage.py clearcache

# Luego iniciar servidor
python manage.py runserver
```

### Opción 3: Manual (Solo para emergencias)
```bash
# Limpiar caché
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null

# Matar procesos anteriores
lsof -ti :8000 | xargs kill -9 2>/dev/null

# Iniciar servidor
python manage.py runserver
```

## Cambios Realizados

### 1. **settings.py** (Desactivar caché en desarrollo)
- Configurado template loaders para no cachear en DEBUG=True
- Django ahora recarga templates automáticamente

### 2. **run_server.sh** (Script de inicio)
- Limpia todo automáticamente
- Mata procesos anteriores
- Inicia servidor fresco

### 3. **Comando personalizado** (pages/management/commands/clearcache.py)
- Comando: `python manage.py clearcache`
- Elimina __pycache__ y .pyc files
- Interfaz amigable con colores

## ¿Por qué ocurre esto?

Django compila templates (.pyc) para optimizar. En desarrollo:
- ❌ Archivos compilados viejos causan errores
- ✅ Solución: No cachear ni usar AUTO-reload

## Próximas Veces

Solo necesitas:
```bash
bash run_server.sh
```

Y todo se limpia automáticamente. ¡Simple! 🎉
