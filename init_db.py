#!/usr/bin/env python3
"""
Script para inicializar la base de datos con datos de ejemplo
"""

from app import app
from models import db, Empresa, Proyecto, Tarea, Agenda, GitRepository, GitIssue
from datetime import datetime, date, timedelta

def init_database():
    """Inicializa la base de datos con datos de ejemplo"""
    with app.app_context():
        # Crear todas las tablas
        db.create_all()
        
        # Verificar si ya hay datos
        if Empresa.query.first():
            print("La base de datos ya contiene datos.")
            return
        
        # Crear empresas de ejemplo
        empresas = [
            Empresa(
                nombre="TechCorp Solutions",
                descripcion="Empresa de desarrollo de software",
                direccion="Av. Tecnológica 123, Ciudad Tech",
                telefono="+1-555-0101",
                email="info@techcorp.com",
                activa=True
            ),
            Empresa(
                nombre="Innovate Digital",
                descripcion="Agencia de marketing digital y desarrollo web",
                direccion="Calle Innovación 456, Digital City",
                telefono="+1-555-0202",
                email="contacto@innovatedigital.com",
                activa=True
            ),
            Empresa(
                nombre="StartUp Ventures",
                descripcion="Incubadora de startups tecnológicas",
                direccion="Plaza Emprendimiento 789, Startup Valley",
                telefono="+1-555-0303",
                email="hello@startupventures.com",
                activa=True
            )
        ]
        
        for empresa in empresas:
            db.session.add(empresa)
        
        db.session.commit()
        print("Empresas creadas exitosamente.")
        
        # Crear proyectos de ejemplo
        proyectos = [
            Proyecto(
                nombre="Sistema de Gestión Empresarial",
                descripcion="Desarrollo de un ERP completo para gestión empresarial",
                estado="en_progreso",
                prioridad="alta",
                fecha_inicio=date.today() - timedelta(days=30),
                fecha_fin_estimada=date.today() + timedelta(days=90),
                presupuesto=50000.00,
                progreso=35,
                empresa_id=1
            ),
            Proyecto(
                nombre="Aplicación Móvil E-commerce",
                descripcion="App móvil para tienda online con integración de pagos",
                estado="planificacion",
                prioridad="media",
                fecha_inicio=date.today() + timedelta(days=15),
                fecha_fin_estimada=date.today() + timedelta(days=120),
                presupuesto=30000.00,
                progreso=10,
                empresa_id=2
            ),
            Proyecto(
                nombre="Portal Web Corporativo",
                descripcion="Sitio web institucional con CMS personalizado",
                estado="completado",
                prioridad="baja",
                fecha_inicio=date.today() - timedelta(days=60),
                fecha_fin_estimada=date.today() - timedelta(days=10),
                fecha_fin_real=date.today() - timedelta(days=5),
                presupuesto=15000.00,
                progreso=100,
                empresa_id=3
            )
        ]
        
        for proyecto in proyectos:
            db.session.add(proyecto)
        
        db.session.commit()
        print("Proyectos creados exitosamente.")
        
        # Crear tareas de ejemplo
        tareas = [
            Tarea(
                titulo="Análisis de Requerimientos",
                descripcion="Documentar todos los requerimientos funcionales y no funcionales",
                estado="completada",
                prioridad="alta",
                tipo="tarea",
                asignado_a="Ana García",
                estimacion_horas=40,
                horas_trabajadas=38,
                fecha_inicio=date.today() - timedelta(days=30),
                fecha_fin_estimada=date.today() - timedelta(days=25),
                fecha_fin_real=date.today() - timedelta(days=26),
                proyecto_id=1
            ),
            Tarea(
                titulo="Diseño de Base de Datos",
                descripcion="Crear el modelo de datos y esquema de la base de datos",
                estado="en_progreso",
                prioridad="alta",
                tipo="tarea",
                asignado_a="Carlos López",
                estimacion_horas=32,
                horas_trabajadas=20,
                fecha_inicio=date.today() - timedelta(days=20),
                fecha_fin_estimada=date.today() + timedelta(days=5),
                proyecto_id=1
            ),
            Tarea(
                titulo="Corrección Bug Login",
                descripcion="Solucionar problema de autenticación en el sistema",
                estado="pendiente",
                prioridad="critica",
                tipo="bug",
                asignado_a="María Rodríguez",
                estimacion_horas=8,
                horas_trabajadas=0,
                fecha_inicio=date.today(),
                fecha_fin_estimada=date.today() + timedelta(days=2),
                proyecto_id=1
            )
        ]
        
        for tarea in tareas:
            db.session.add(tarea)
        
        db.session.commit()
        print("Tareas creadas exitosamente.")
        
        # Crear eventos de agenda de ejemplo
        eventos = [
            Agenda(
                titulo="Reunión de Kick-off del Proyecto",
                descripcion="Reunión inicial para definir alcance y objetivos",
                tipo="reunion",
                fecha_evento=datetime.now() + timedelta(days=1, hours=10),
                duracion_minutos=120,
                ubicacion="Sala de Conferencias A",
                participantes="Ana García, Carlos López, María Rodríguez, Cliente",
                estado="programado",
                recordatorio=True,
                minutos_recordatorio=30,
                proyecto_id=1
            ),
            Agenda(
                titulo="Entrega Primera Fase",
                descripcion="Presentación de avances de la primera fase del proyecto",
                tipo="entrega",
                fecha_evento=datetime.now() + timedelta(days=7, hours=14),
                duracion_minutos=90,
                ubicacion="Oficina del Cliente",
                participantes="Equipo de desarrollo, Stakeholders",
                estado="programado",
                recordatorio=True,
                minutos_recordatorio=60,
                proyecto_id=1
            ),
            Agenda(
                titulo="Revisión de Código",
                descripcion="Revisión técnica del código desarrollado",
                tipo="revision",
                fecha_evento=datetime.now() + timedelta(days=3, hours=16),
                duracion_minutos=60,
                ubicacion="Sala de Desarrollo",
                participantes="Desarrolladores Senior, Tech Lead",
                estado="programado",
                recordatorio=True,
                minutos_recordatorio=15,
                proyecto_id=1
            )
        ]
        
        for evento in eventos:
            db.session.add(evento)
        
        db.session.commit()
        print("Eventos de agenda creados exitosamente.")
        
        # Crear repositorios Git de ejemplo
        create_git_repositories()
        
        print("\n¡Base de datos inicializada con datos de ejemplo!")
        print("Puede acceder a la aplicación y explorar los datos creados.")

def create_git_repositories():
    """Crear repositorios Git de ejemplo"""
    print("Creando repositorios Git de ejemplo...")
    
    # Obtener proyectos existentes
    proyecto_web = Proyecto.query.filter_by(nombre="Sitio Web Corporativo").first()
    proyecto_app = Proyecto.query.filter_by(nombre="App Móvil de Gestión").first()
    
    if not proyecto_web or not proyecto_app:
        print("⚠️  Proyectos no encontrados, saltando creación de repositorios Git")
        return
    
    # Repositorio GitHub para proyecto web
    repo_github = GitRepository(
        nombre="Repositorio Principal Web",
        propietario="empresa-ejemplo",
        repositorio="sitio-web-corporativo",
        tipo="github",
        token_acceso="ghp_ejemplo_token_github_aqui",
        activo=True,
        proyecto_id=proyecto_web.id
    )
    
    # Repositorio Gitea para proyecto app
    repo_gitea = GitRepository(
        nombre="Repositorio App Móvil",
        propietario="dev-team",
        repositorio="app-movil-gestion",
        tipo="gitea",
        url_base="https://git.empresa.com",
        token_acceso="gitea_ejemplo_token_aqui",
        activo=True,
        proyecto_id=proyecto_app.id
    )
    
    db.session.add(repo_github)
    db.session.add(repo_gitea)
    db.session.flush()  # Para obtener los IDs
    
    # Issues de ejemplo
    issues = [
        GitIssue(
            numero_issue=1,
            titulo_git="Implementar diseño responsive",
            descripcion_git="El sitio web necesita ser completamente responsive.",
            estado_git="open",
            etiquetas='["enhancement", "frontend", "alta"]',
            asignado_git="frontend-dev",
            url_issue="https://github.com/empresa-ejemplo/sitio-web-corporativo/issues/1",
            fecha_creacion_git=datetime.now() - timedelta(days=5),
            fecha_actualizacion_git=datetime.now() - timedelta(days=1),
            repositorio_id=repo_github.id
        ),
        GitIssue(
            numero_issue=2,
            titulo_git="Bug en formulario de contacto",
            descripcion_git="El formulario no envía emails correctamente.",
            estado_git="open",
            etiquetas='["bug", "backend", "critica"]',
            asignado_git="backend-dev",
            url_issue="https://github.com/empresa-ejemplo/sitio-web-corporativo/issues/2",
            fecha_creacion_git=datetime.now() - timedelta(days=3),
            fecha_actualizacion_git=datetime.now() - timedelta(hours=6),
            repositorio_id=repo_github.id
        ),
        GitIssue(
            numero_issue=1,
            titulo_git="Implementar autenticación biométrica",
            descripcion_git="Agregar soporte para huella dactilar.",
            estado_git="open",
            etiquetas='["feature", "security", "mobile"]',
            asignado_git="mobile-dev",
            url_issue="https://git.empresa.com/dev-team/app-movil-gestion/issues/1",
            fecha_creacion_git=datetime.now() - timedelta(days=7),
            fecha_actualizacion_git=datetime.now() - timedelta(days=1),
            repositorio_id=repo_gitea.id
        )
    ]
    
    db.session.add_all(issues)
    
    # Actualizar fechas de sincronización
    repo_github.ultima_sincronizacion = datetime.now() - timedelta(hours=2)
    repo_gitea.ultima_sincronizacion = datetime.now() - timedelta(hours=1)
    
    db.session.commit()
    print(f"✅ Creados 2 repositorios Git con 3 issues de ejemplo")

if __name__ == "__main__":
    init_database()