# Inicio Rápido - Sistema de Gestión de Proyectos

## 🚀 Opción 1: Inicio Inmediato (Recomendado)

Si ya tienes Python instalado, simplemente ejecuta:

```bash
python start.py
```

Este script:
- ✅ Verifica dependencias automáticamente
- ✅ Crea la base de datos si no existe
- ✅ Inicia la aplicación en http://localhost:5000
- ✅ Muestra mensajes de error útiles si algo falla

## 🛠️ Opción 2: Instalación Completa

### Windows:
```cmd
install.bat
```

### Linux/Mac:
```bash
python install.py
```

## 📋 Requisitos Mínimos

- Python 3.8 o superior
- Conexión a internet (para instalar dependencias)

## 🔧 Instalación Manual de Dependencias

Si `start.py` falla, instala las dependencias manualmente:

```bash
pip install flask flask-sqlalchemy flask-migrate flask-wtf wtforms python-dotenv
```

Luego ejecuta:
```bash
python start.py
```

## 🌐 Acceso a la Aplicación

Una vez iniciada, abre tu navegador en:
**http://localhost:5000**

## 📊 Datos de Ejemplo

La aplicación incluye datos de ejemplo:
- 3 empresas de muestra
- Proyectos con diferentes estados
- Tareas de varios tipos
- Eventos de agenda programados

## 🆘 Solución de Problemas

### Error: "No module named 'flask'"
```bash
pip install flask flask-sqlalchemy flask-migrate flask-wtf wtforms python-dotenv
```

### Error: "Permission denied"
- En Windows: Ejecutar como administrador
- En Linux/Mac: Usar `sudo` si es necesario

### Error: "Port already in use"
- Cambiar puerto en `start.py` (línea con `port=5000`)
- O cerrar otras aplicaciones que usen el puerto 5000

### La aplicación no carga
1. Verificar que Python esté instalado: `python --version`
2. Verificar dependencias: `pip list`
3. Revisar mensajes de error en la consola

## 📚 Documentación Completa

- `README.md` - Guía completa de usuario
- `PRD.md` - Documentación técnica detallada

## ✨ ¡Listo para usar!

El sistema incluye todas las funcionalidades principales:
- Gestión de empresas
- Administración de proyectos  
- Sistema de tickets/tareas
- Calendario de eventos
- Dashboard con métricas