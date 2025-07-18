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
        
        print("\n¡Base de datos inicializada con datos de ejemplo!")
        print("Puede acceder a la aplicación y explorar los datos creados.")

if __name__ == "__main__":
    init_database()