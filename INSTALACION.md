# 🚀 Guía de Instalación - Sistema de Gestión de Proyectos

## ✅ Aplicación Completada

Se ha creado una aplicación completa de gestión de tickets de proyectos con:

### 📋 Módulos Implementados:
- ✅ **Empresas**: CRUD completo con gestión de clientes
- ✅ **Proyectos**: Administración con estados, progreso y presupuestos
- ✅ **Tareas**: Sistema de tickets con tipos, prioridades y asignaciones
- ✅ **Agenda**: Calendario de eventos y reuniones
- ✅ **Dashboard**: Panel de control con métricas y estadísticas

### 🏗️ Arquitectura:
- ✅ **Backend**: Flask con SQLAlchemy
- ✅ **Frontend**: Bootstrap 5 responsive
- ✅ **Base de Datos**: SQLite (fácil de usar)
- ✅ **Formularios**: Flask-WTF con validaciones
- ✅ **API**: Endpoints REST para cada módulo

## 🛠️ Instalación

### Opción 1: Windows (Recomendada)
```cmd
# Doble clic en install.bat
# O desde cmd:
install.bat
```

### Opción 2: Multiplataforma
```bash
# Instalar dependencias
pip install flask flask-sqlalchemy flask-migrate flask-wtf wtforms python-dotenv

# Inicializar base de datos
python init_db.py

# Ejecutar aplicación
python start.py
```

### Opción 3: Entorno Virtual (Producción)
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Inicializar base de datos
python init_db.py

# Ejecutar aplicación
python start.py
```

## 🌐 Acceso

Una vez instalado, acceder a: **http://localhost:5000**

## 📊 Datos de Ejemplo

La aplicación incluye datos de muestra:
- 3 empresas ejemplo
- Proyectos en diferentes estados
- Tareas de varios tipos y prioridades
- Eventos de agenda programados

## 📁 Estructura de Archivos Creados

```
├── app.py                    # Aplicación principal
├── config.py                 # Configuraciones
├── requirements.txt          # Dependencias Python
├── start.py                  # Script de inicio simple
├── init_db.py               # Inicialización con datos
├── install.py               # Instalador multiplataforma
├── install.bat              # Instalador Windows
├── run.bat                  # Ejecutor Windows
├── test_app.py              # Script de pruebas
├── README.md                # Documentación usuario
├── PRD.md                   # Documentación técnica completa
├── INSTALACION.md           # Esta guía
├── quick_start.md           # Inicio rápido
├── .env                     # Variables de entorno
├── models/                  # Modelos de datos
│   ├── __init__.py
│   ├── empresa.py
│   ├── proyecto.py
│   ├── tarea.py
│   └── agenda.py
├── controllers/             # Controladores
│   ├── __init__.py
│   ├── main_controller.py
│   ├── empresa_controller.py
│   ├── proyecto_controller.py
│   ├── tarea_controller.py
│   └── agenda_controller.py
├── forms/                   # Formularios
│   ├── __init__.py
│   ├── empresa_forms.py
│   ├── proyecto_forms.py
│   ├── tarea_forms.py
│   └── agenda_forms.py
└── templates/               # Plantillas HTML
    ├── base.html
    ├── dashboard.html
    ├── empresa/
    │   ├── index.html
    │   ├── form.html
    │   └── detalle.html
    ├── proyecto/
    │   ├── index.html
    │   ├── form.html
    │   └── detalle.html
    ├── tarea/
    │   ├── index.html
    │   ├── form.html
    │   └── detalle.html
    └── agenda/
        ├── index.html
        ├── form.html
        └── detalle.html
```

## 🔧 Solución de Problemas

### Error: "No module named 'flask'"
```bash
pip install flask flask-sqlalchemy flask-migrate flask-wtf wtforms python-dotenv
```

### Error: "python no reconocido"
- Instalar Python desde https://python.org
- Asegurarse de marcar "Add to PATH" durante instalación

### Error: "Permission denied"
- Windows: Ejecutar como administrador
- Linux/Mac: Usar sudo si es necesario

### Puerto ocupado
- Cambiar puerto en start.py (línea port=5000)

## 📚 Documentación

- **README.md**: Guía completa de usuario
- **PRD.md**: Documentación técnica detallada (70+ páginas)
- **quick_start.md**: Inicio rápido

## 🎯 Características Principales

### Dashboard
- Estadísticas generales
- Próximos eventos
- Tareas de alta prioridad
- Proyectos recientes

### Gestión de Empresas
- CRUD completo
- Información de contacto
- Estado activo/inactivo
- Vista de proyectos asociados

### Gestión de Proyectos
- Estados: Planificación, En Progreso, Completado, Cancelado
- Prioridades: Baja, Media, Alta, Crítica
- Control de progreso (0-100%)
- Gestión de fechas y presupuestos
- Filtros avanzados

### Sistema de Tareas (Tickets)
- Tipos: Tarea, Bug, Mejora, Historia de Usuario
- Estados: Pendiente, En Progreso, Completada, Cancelada
- Sistema de asignación
- Control de horas estimadas vs trabajadas
- Comentarios y seguimiento

### Agenda
- Tipos: Reunión, Hito, Entrega, Revisión
- Sistema de recordatorios
- Gestión de participantes
- Vista de calendario (preparada)

### API REST
- GET /empresas/api
- GET /proyectos/api
- GET /tareas/api
- GET /agenda/api

## ✨ ¡Listo para Usar!

La aplicación está completamente funcional y lista para producción. Incluye todas las funcionalidades solicitadas y está preparada para futuras expansiones según el roadmap en PRD.md.