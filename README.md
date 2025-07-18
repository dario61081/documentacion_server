# Sistema de Gestión de Proyectos (SGP)

Sistema web completo para la gestión de tickets y proyectos empresariales, desarrollado con Flask y Bootstrap.

## Características Principales

- **Gestión de Empresas**: Administración completa de empresas clientes
- **Gestión de Proyectos**: Control de proyectos con seguimiento de progreso
- **Gestión de Tareas**: Sistema de tickets con diferentes tipos y prioridades
- **Agenda**: Calendario de eventos y reuniones relacionadas con proyectos
- **Dashboard**: Panel de control con estadísticas y resúmenes
- **API REST**: Endpoints para integración con otros sistemas

## Tecnologías Utilizadas

- **Backend**: Flask (Python)
- **Base de Datos**: SQLAlchemy (SQLite por defecto)
- **Frontend**: Bootstrap 5, Font Awesome
- **Formularios**: Flask-WTF
- **Migraciones**: Flask-Migrate

## Instalación

1. **Clonar el repositorio**
```bash
git clone <repository-url>
cd sistema-gestion-proyectos
```

2. **Crear entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
```bash
cp .env.example .env
# Editar .env con sus configuraciones
```

5. **Inicializar base de datos**
```bash
python init_db.py
```

6. **Ejecutar la aplicación**
```bash
python run.py
```

La aplicación estará disponible en `http://localhost:5000`

## Estructura del Proyecto

```
├── app.py                 # Aplicación principal
├── config.py             # Configuraciones
├── requirements.txt      # Dependencias
├── init_db.py           # Script de inicialización
├── run.py               # Script de ejecución
├── models/              # Modelos de datos
│   ├── __init__.py
│   ├── empresa.py
│   ├── proyecto.py
│   ├── tarea.py
│   └── agenda.py
├── controllers/         # Controladores (Blueprints)
│   ├── __init__.py
│   ├── main_controller.py
│   ├── empresa_controller.py
│   ├── proyecto_controller.py
│   ├── tarea_controller.py
│   └── agenda_controller.py
├── forms/              # Formularios WTF
│   ├── __init__.py
│   ├── empresa_forms.py
│   ├── proyecto_forms.py
│   ├── tarea_forms.py
│   └── agenda_forms.py
└── templates/          # Plantillas HTML
    ├── base.html
    ├── dashboard.html
    ├── empresa/
    ├── proyecto/
    ├── tarea/
    └── agenda/
```

## Uso

### Dashboard
- Acceso rápido a estadísticas generales
- Vista de tareas de alta prioridad
- Próximos eventos de agenda
- Proyectos recientes

### Gestión de Empresas
- Crear, editar y eliminar empresas
- Ver detalles y proyectos asociados
- Control de estado activo/inactivo

### Gestión de Proyectos
- Crear proyectos asociados a empresas
- Seguimiento de progreso y estados
- Control de fechas y presupuestos
- Filtrado por empresa y estado

### Gestión de Tareas
- Crear tareas asociadas a proyectos
- Diferentes tipos: Tarea, Bug, Mejora, Historia
- Niveles de prioridad y estados
- Asignación a responsables
- Control de horas estimadas vs trabajadas

### Agenda
- Programar eventos relacionados con proyectos
- Tipos: Reunión, Hito, Entrega, Revisión
- Sistema de recordatorios
- Vista de lista y calendario

## API REST

Endpoints disponibles:
- `GET /empresas/api` - Lista de empresas
- `GET /proyectos/api` - Lista de proyectos
- `GET /tareas/api` - Lista de tareas
- `GET /agenda/api` - Lista de eventos

## Contribución

1. Fork del proyecto
2. Crear rama para nueva característica
3. Commit de cambios
4. Push a la rama
5. Crear Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT.