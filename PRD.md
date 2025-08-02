# Product Requirements Document (PRD)
## Sistema de Gestión de Proyectos y Tickets

### Versión: 1.0
### Fecha: Diciembre 2024

---

## 1. RESUMEN EJECUTIVO

### 1.1 Visión del Producto
El Sistema de Gestión de Proyectos (SGP) es una aplicación web integral diseñada para facilitar la administración de proyectos empresariales, gestión de tickets/tareas y programación de eventos. El sistema permite a las organizaciones centralizar la información de sus clientes, proyectos, tareas y agenda en una plataforma unificada.

### 1.2 Objetivos del Producto
- **Centralización**: Unificar la gestión de empresas, proyectos, tareas y agenda
- **Eficiencia**: Reducir el tiempo de administración mediante automatización
- **Visibilidad**: Proporcionar dashboards y reportes para toma de decisiones
- **Escalabilidad**: Arquitectura modular que permita crecimiento futuro
- **Usabilidad**: Interfaz intuitiva y responsive para diferentes dispositivos

### 1.3 Alcance
- Gestión completa de empresas clientes
- Administración de proyectos con seguimiento de progreso
- Sistema de tickets/tareas con workflow configurable
- Calendario y agenda de eventos
- Dashboard ejecutivo con métricas clave
- API REST para integraciones

---

## 2. ANÁLISIS DE MERCADO Y USUARIOS

### 2.1 Usuarios Objetivo
- **Gerentes de Proyecto**: Supervisión y control de proyectos
- **Desarrolladores/Técnicos**: Gestión de tareas asignadas
- **Administradores**: Configuración del sistema y empresas
- **Ejecutivos**: Visualización de métricas y reportes
- **Clientes**: Seguimiento de proyectos (futuro)

### 2.2 Casos de Uso Principales
1. **Administrador crea nueva empresa cliente**
2. **Gerente inicia nuevo proyecto para empresa**
3. **Desarrollador actualiza estado de tarea**
4. **Equipo programa reunión de seguimiento**
5. **Ejecutivo revisa dashboard de progreso**

---

## 3. ARQUITECTURA DEL SISTEMA

### 3.1 Arquitectura Técnica
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   Base de       │
│   (Bootstrap)   │◄──►│    (Flask)      │◄──►│   Datos         │
│   - Templates   │    │   - Controllers │    │   (SQLite/      │
│   - Forms       │    │   - Models      │    │    PostgreSQL)  │
│   - JavaScript  │    │   - API         │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 3.2 Componentes del Sistema
- **Modelos de Datos**: Empresa, Proyecto, Tarea, Agenda
- **Controladores**: Blueprints para cada módulo
- **Formularios**: Validación con Flask-WTF
- **Templates**: Interfaz responsive con Bootstrap
- **API**: Endpoints REST para integración

### 3.3 Base de Datos
```sql
-- Estructura principal de tablas
empresas (id, nombre, descripcion, direccion, telefono, email, activa, fechas)
proyectos (id, nombre, descripcion, estado, prioridad, fechas, presupuesto, progreso, empresa_id)
tareas (id, titulo, descripcion, estado, prioridad, tipo, asignado_a, horas, fechas, proyecto_id)
agendas (id, titulo, descripcion, tipo, fecha_evento, duracion, ubicacion, participantes, proyecto_id)
```

---

## 4. ESPECIFICACIONES FUNCIONALES

### 4.1 Módulo de Empresas

#### 4.1.1 Funcionalidades
- **Crear Empresa**: Registro de nueva empresa cliente
- **Listar Empresas**: Vista paginada con filtros
- **Editar Empresa**: Modificación de datos existentes
- **Eliminar Empresa**: Baja lógica con validaciones
- **Ver Detalle**: Información completa y proyectos asociados

#### 4.1.2 Campos de Datos
- Nombre (obligatorio, único)
- Descripción (opcional)
- Dirección (opcional)
- Teléfono (opcional)
- Email (opcional, validado)
- Estado activo/inactivo
- Fechas de creación y actualización

#### 4.1.3 Reglas de Negocio
- No se puede eliminar empresa con proyectos activos
- Nombre debe ser único en el sistema
- Email debe tener formato válido si se proporciona

### 4.2 Módulo de Proyectos

#### 4.2.1 Funcionalidades
- **Crear Proyecto**: Nuevo proyecto asociado a empresa
- **Listar Proyectos**: Vista con filtros por empresa y estado
- **Editar Proyecto**: Actualización de información
- **Eliminar Proyecto**: Baja con validación de dependencias
- **Seguimiento**: Control de progreso y fechas

#### 4.2.2 Estados del Proyecto
- **Planificación**: Proyecto en fase de diseño
- **En Progreso**: Proyecto en desarrollo activo
- **Completado**: Proyecto finalizado exitosamente
- **Cancelado**: Proyecto cancelado o suspendido

#### 4.2.3 Campos de Datos
- Nombre (obligatorio)
- Descripción (opcional)
- Estado (obligatorio)
- Prioridad (baja, media, alta, crítica)
- Fechas (inicio, fin estimada, fin real)
- Presupuesto (opcional)
- Progreso (0-100%)
- Empresa asociada (obligatorio)

### 4.3 Módulo de Tareas

#### 4.3.1 Funcionalidades
- **Crear Tarea**: Nueva tarea asociada a proyecto
- **Listar Tareas**: Vista con múltiples filtros
- **Editar Tarea**: Actualización de estado y datos
- **Eliminar Tarea**: Baja de tarea
- **Asignación**: Asignar responsable

#### 4.3.2 Tipos de Tarea
- **Tarea**: Trabajo general del proyecto
- **Bug**: Corrección de errores
- **Mejora**: Optimización o nueva funcionalidad
- **Historia**: Historia de usuario (metodologías ágiles)

#### 4.3.3 Estados de Tarea
- **Pendiente**: Tarea creada, no iniciada
- **En Progreso**: Tarea siendo trabajada
- **Completada**: Tarea finalizada
- **Cancelada**: Tarea cancelada

#### 4.3.4 Campos de Datos
- Título (obligatorio)
- Descripción (opcional)
- Estado (obligatorio)
- Prioridad (baja, media, alta, crítica)
- Tipo (tarea, bug, mejora, historia)
- Asignado a (opcional)
- Estimación de horas (opcional)
- Horas trabajadas (opcional)
- Fechas (inicio, fin estimada, fin real)
- Comentarios (opcional)
- Proyecto asociado (obligatorio)

### 4.4 Módulo de Agenda

#### 4.4.1 Funcionalidades
- **Crear Evento**: Nuevo evento asociado a proyecto
- **Listar Eventos**: Vista cronológica con filtros
- **Vista Calendario**: Visualización mensual
- **Editar Evento**: Modificación de detalles
- **Eliminar Evento**: Baja de evento
- **Recordatorios**: Sistema de notificaciones

#### 4.4.2 Tipos de Evento
- **Reunión**: Reuniones de equipo o cliente
- **Hito**: Puntos importantes del proyecto
- **Entrega**: Entregas de fases o productos
- **Revisión**: Revisiones técnicas o de calidad

#### 4.4.3 Estados de Evento
- **Programado**: Evento planificado
- **En Curso**: Evento en desarrollo
- **Completado**: Evento finalizado
- **Cancelado**: Evento cancelado

#### 4.4.4 Campos de Datos
- Título (obligatorio)
- Descripción (opcional)
- Tipo (obligatorio)
- Fecha y hora del evento (obligatorio)
- Duración en minutos (opcional, default 60)
- Ubicación (opcional)
- Participantes (opcional)
- Estado (obligatorio)
- Notas (opcional)
- Recordatorio (boolean)
- Minutos de recordatorio (opcional, default 15)
- Proyecto asociado (obligatorio)

### 4.5 Dashboard

#### 4.5.1 Métricas Principales
- Total de empresas activas
- Proyectos totales y activos
- Tareas pendientes y en progreso
- Próximos eventos (5 más cercanos)

#### 4.5.2 Widgets
- **Estadísticas Generales**: Contadores principales
- **Próximos Eventos**: Lista de eventos programados
- **Tareas Alta Prioridad**: Tareas críticas y altas
- **Proyectos Recientes**: Últimos proyectos creados

---

## 5. ESPECIFICACIONES NO FUNCIONALES

### 5.1 Rendimiento
- Tiempo de respuesta < 2 segundos para operaciones CRUD
- Soporte para 100 usuarios concurrentes
- Base de datos optimizada con índices apropiados

### 5.2 Seguridad
- Validación de entrada en formularios
- Protección CSRF en formularios
- Sanitización de datos de salida
- Configuración segura de sesiones

### 5.3 Usabilidad
- Interfaz responsive para móviles y tablets
- Navegación intuitiva con breadcrumbs
- Mensajes de confirmación para acciones destructivas
- Feedback visual para acciones del usuario

### 5.4 Compatibilidad
- Navegadores: Chrome, Firefox, Safari, Edge (últimas 2 versiones)
- Dispositivos: Desktop, tablet, móvil
- Resoluciones: 320px - 1920px+

### 5.5 Escalabilidad
- Arquitectura modular con blueprints
- Separación de responsabilidades (MVC)
- API REST para futuras integraciones
- Base de datos normalizada

---

## 6. API REST

### 6.1 Endpoints Disponibles

#### 6.1.1 Empresas
```
GET /empresas/api
- Descripción: Lista todas las empresas activas
- Respuesta: JSON array con datos de empresas
- Formato: {id, nombre, descripcion, direccion, telefono, email, activa, fechas}
```

#### 6.1.2 Proyectos
```
GET /proyectos/api
- Descripción: Lista todos los proyectos
- Respuesta: JSON array con datos de proyectos
- Formato: {id, nombre, descripcion, estado, prioridad, fechas, presupuesto, progreso, empresa_id}
```

#### 6.1.3 Tareas
```
GET /tareas/api
- Descripción: Lista todas las tareas
- Respuesta: JSON array con datos de tareas
- Formato: {id, titulo, descripcion, estado, prioridad, tipo, asignado_a, horas, fechas, proyecto_id}
```

#### 6.1.4 Agenda
```
GET /agenda/api
- Descripción: Lista todos los eventos
- Respuesta: JSON array con datos de eventos
- Formato: {id, titulo, descripcion, tipo, fecha_evento, duracion, ubicacion, participantes, estado, proyecto_id}
```

### 6.2 Códigos de Respuesta
- 200: Operación exitosa
- 400: Error en la solicitud
- 404: Recurso no encontrado
- 500: Error interno del servidor

---

## 7. PLAN DE DESARROLLO

### 7.1 Fases de Implementación

#### Fase 1: Core (Completada)
- ✅ Modelos de datos
- ✅ Controladores básicos
- ✅ Formularios de entrada
- ✅ Templates básicos
- ✅ Dashboard inicial

#### Fase 2: Mejoras UX (Futuro)
- [ ] Validaciones JavaScript en tiempo real
- [ ] Búsqueda avanzada con AJAX
- [ ] Notificaciones en tiempo real
- [ ] Exportación de reportes (PDF, Excel)

#### Fase 3: Funcionalidades Avanzadas (Futuro)
- [ ] Sistema de usuarios y autenticación
- [ ] Roles y permisos
- [ ] Comentarios en tareas
- [ ] Archivos adjuntos
- [ ] Integración con email

#### Fase 4: Integraciones (Futuro)
- [ ] API completa (CRUD)
- [ ] Webhooks
- [ ] Integración con calendarios externos
- [ ] Sincronización con herramientas de desarrollo

### 7.2 Tecnologías Futuras
- **Frontend**: Posible migración a React/Vue.js
- **Base de Datos**: PostgreSQL para producción
- **Cache**: Redis para optimización
- **Monitoreo**: Logging y métricas avanzadas

---

## 8. TESTING Y CALIDAD

### 8.1 Estrategia de Testing
- **Unit Tests**: Modelos y funciones utilitarias
- **Integration Tests**: Controladores y formularios
- **UI Tests**: Selenium para flujos críticos
- **API Tests**: Validación de endpoints

### 8.2 Criterios de Calidad
- Cobertura de código > 80%
- Tiempo de respuesta < 2s
- Cero errores críticos en producción
- Compatibilidad cross-browser

---

## 9. DEPLOYMENT Y MANTENIMIENTO

### 9.1 Requisitos de Servidor
- **Python**: 3.8+
- **RAM**: Mínimo 512MB, recomendado 2GB
- **Almacenamiento**: 1GB para aplicación + datos
- **Base de Datos**: SQLite (desarrollo), PostgreSQL (producción)

### 9.2 Configuración de Producción
```bash
# Variables de entorno requeridas
SECRET_KEY=<clave-secreta-segura>
DATABASE_URL=postgresql://user:pass@host:port/dbname
FLASK_ENV=production
```

### 9.3 Backup y Recuperación
- Backup diario de base de datos
- Versionado de código con Git
- Documentación de procedimientos de recuperación

---

## 10. MÉTRICAS Y MONITOREO

### 10.1 KPIs del Sistema
- **Disponibilidad**: > 99.5%
- **Tiempo de Respuesta**: < 2 segundos promedio
- **Usuarios Activos**: Tracking mensual
- **Errores**: < 1% de las transacciones

### 10.2 Métricas de Negocio
- Número de empresas gestionadas
- Proyectos completados vs planificados
- Tiempo promedio de resolución de tareas
- Utilización del sistema por módulo

---

## 11. ROADMAP Y EVOLUCIÓN

## 12. MÓDULO DE DOCUMENTACIÓN/KB ✅ IMPLEMENTADO

### 12.1 Descripción General
Módulo completo de gestión de conocimiento (Knowledge Base) integrado al sistema, que permite crear, organizar y mantener documentación técnica y empresarial de manera estructurada.

### 12.2 Funcionalidades Implementadas

#### 12.2.1 Editor Markdown Completo
- Editor con vista previa en tiempo real
- Soporte completo para sintaxis Markdown (tablas, código, listas, enlaces)
- Renderizado automático a HTML con estilos optimizados
- Atajos de teclado para formato (Ctrl+B, Ctrl+I, Ctrl+K)

#### 12.2.2 Sistema de Organización
- **Agrupación por proyectos** para contexto organizacional
- **Categorías jerárquicas** con colores e iconos personalizables
- **Tags flexibles** para palabras clave y clasificación cruzada
- **Jerarquía de documentos** padre-hijo para estructuras complejas

#### 12.2.3 Búsqueda Avanzada
- Búsqueda de texto completo en título, contenido y resumen
- Filtros múltiples: proyecto, categoría, estado, autor, tags
- API de búsqueda para integración programática (`/documentacion/api/buscar`)
- Autocompletado de tags (`/documentacion/api/tags/autocompletar`)

#### 12.2.4 Índices y Navegación
- Generación automática de índices (TOC) en documentos
- Navegación breadcrumb para ubicación contextual
- Sidebar organizado con categorías jerárquicas
- Tags populares para descubrimiento de contenido

#### 12.2.5 Control de Versiones
- Historial completo de cambios con comentarios
- Comparación entre versiones
- Trazabilidad de autores y fechas
- Restauración de versiones anteriores

#### 12.2.6 Sistema de Colaboración
- Comentarios en documentos con respuestas anidadas
- Control de acceso granular por documento
- Documentos públicos/privados
- Permisos específicos por rol

### 12.3 Arquitectura Técnica

#### 12.3.1 Modelos de Base de Datos
- `documentos` - Contenido principal con relaciones
- `categorias_doc` - Organización jerárquica
- `tags` - Sistema de etiquetado flexible
- `versiones_documento` - Control de versiones
- `comentarios_documento` - Sistema de colaboración

#### 12.3.2 Permisos Implementados
- `documentacion.view` - Ver documentos públicos y propios
- `documentacion.view_all` - Ver todos los documentos
- `documentacion.create` - Crear documentos
- `documentacion.edit` - Editar documentos propios
- `documentacion.edit_all` - Editar todos los documentos
- `documentacion.delete` - Eliminar documentos propios
- `documentacion.delete_all` - Eliminar todos los documentos
- `documentacion.manage_categories` - Gestionar categorías
- `documentacion.manage_tags` - Gestionar tags

#### 12.3.3 Rutas Principales
- `/documentacion/` - Página principal con búsqueda
- `/documentacion/nuevo` - Crear documento
- `/documentacion/<id>` - Ver documento
- `/documentacion/<id>/editar` - Editar documento
- `/documentacion/categorias` - Gestión de categorías
- `/documentacion/tags` - Gestión de tags

### 12.4 Estado de Implementación
- ✅ **Completamente implementado** (Agosto 2025)
- ✅ **18 archivos nuevos** creados
- ✅ **5 tablas de base de datos** configuradas
- ✅ **9 permisos específicos** asignados por rol
- ✅ **7 templates** completamente funcionales
- ✅ **2 APIs** para búsqueda e integración

---

## 13. CORRECCIONES Y MEJORAS RECIENTES

### 13.1 Correcciones Aplicadas (Agosto 2025)

#### 13.1.1 Filtros de Proyectos
- **Problema**: URL `/proyectos/?estado=&empresa=1` no funcionaba
- **Solución**: Compatibilidad con parámetros `empresa` y `empresa_id`
- **Estado**: ✅ Corregido

#### 13.1.2 Edición de Documentos
- **Problema**: Error en relaciones many-to-many al editar documentos
- **Solución**: Actualización manual de campos evitando `populate_obj()`
- **Estado**: ✅ Corregido

#### 13.1.3 Relaciones de Modelos
- **Problema**: Relaciones faltantes en modelos de documentación
- **Solución**: Agregadas relaciones `autor`, `proyecto`, `categoria`
- **Estado**: ✅ Corregido

#### 13.1.4 Formularios SelectField
- **Problema**: Error de coerción con valores vacíos
- **Solución**: Coerción `lambda x: int(x) if x else None`
- **Estado**: ✅ Corregido

### 13.2 Métricas del Sistema Actualizado
- **8 módulos principales** completamente funcionales
- **20+ modelos de datos** con relaciones complejas
- **60+ rutas** disponibles en la aplicación
- **100+ permisos** granulares configurados
- **35+ templates** para interfaz completa

---

## 14. INSTRUCCIONES PARA AGENTES DE DESARROLLO

### 14.1 Contexto del Proyecto
Este sistema está en **estado de producción** con todas las funcionalidades implementadas y probadas. El módulo de documentación/KB fue agregado recientemente y está **100% funcional**.

### 14.2 Patrones de Desarrollo Establecidos

#### 14.2.1 Estructura de Archivos
```
/
├── models/nombre_modulo.py          # Modelos de datos
├── controllers/nombre_controller.py  # Lógica de negocio
├── forms/nombre_forms.py            # Formularios WTF
├── templates/nombre_modulo/         # Templates HTML
└── migrations/descripcion.py        # Scripts de migración
```

#### 14.2.2 Convenciones de Código
- **Blueprints**: Prefijo URL descriptivo (`/documentacion`, `/proyectos`)
- **Permisos**: Formato `modulo.accion` (ej: `documentacion.create`)
- **Relaciones**: Usar `lazy=True` y `backref` descriptivos
- **Formularios**: Validaciones con `Optional()` para campos opcionales

#### 14.2.3 Errores Comunes Evitados
1. **Relaciones many-to-many**: No usar `populate_obj()` directamente
2. **SelectField**: Usar coerción `lambda x: int(x) if x else None`
3. **Filtros URL**: Mantener compatibilidad con parámetros existentes
4. **Paginación**: Incluir `**request.args` para mantener filtros

### 14.3 Módulos Disponibles
1. **Empresas** - Gestión de clientes/empresas
2. **Proyectos** - Gestión de proyectos (filtros corregidos)
3. **Tareas** - Gestión de tareas por proyecto
4. **Agenda** - Sistema de calendario y eventos
5. **Git Integration** - Sincronización con repositorios
6. **Facturación** - Sistema de facturación completo
7. **Usuarios y Roles** - Sistema de permisos granular
8. **🆕 Documentación/KB** - Sistema completo de gestión de conocimiento

### 14.4 Dependencias Críticas
- `markdown==3.5.1` - Para renderizado de documentación
- `Flask-Login` - Sistema de autenticación
- `WTForms` - Formularios y validaciones
- `SQLAlchemy` - ORM para base de datos

### 14.5 Documentación Técnica Disponible
- `MODULO_DOCUMENTACION.md` - Documentación técnica completa
- `STATUS_DOCUMENTACION.md` - Estado actual del módulo
- `CORRECCION_*.md` - Historial de correcciones
- `RESUMEN_*.md` - Resúmenes de implementación

---

### 11.1 Versión 1.1 (Q1 2025)
- Sistema de autenticación y usuarios
- Roles y permisos granulares
- Mejoras en la interfaz de usuario
- Reportes básicos en PDF

### 11.2 Versión 1.2 (Q2 2025)
- API REST completa (CRUD)
- Notificaciones por email
- Comentarios y colaboración en tareas
- Archivos adjuntos

### 11.3 Versión 2.0 (Q3 2025)
- Refactorización con frontend moderno (React/Vue)
- Aplicación móvil nativa
- Integraciones con herramientas externas
- Analytics avanzados

---

## 12. CONCLUSIONES

El Sistema de Gestión de Proyectos proporciona una base sólida para la administración de proyectos empresariales. La arquitectura modular permite escalabilidad futura, mientras que la interfaz intuitiva garantiza adopción rápida por parte de los usuarios.

### Fortalezas del Sistema:
- Arquitectura modular y escalable
- Interfaz responsive y moderna
- API REST para integraciones
- Código bien documentado y mantenible

### Áreas de Mejora Futuras:
- Sistema de autenticación robusto
- Notificaciones en tiempo real
- Reportes avanzados
- Integraciones con herramientas externas

Este PRD servirá como guía para el desarrollo continuo y evolución del sistema, asegurando que se mantengan los objetivos originales mientras se adapta a las necesidades cambiantes del negocio.