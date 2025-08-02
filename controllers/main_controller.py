from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import db, Empresa, Proyecto, Tarea, Agenda

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Estadísticas para el dashboard
    total_empresas = Empresa.query.filter_by(activa=True).count()
    total_proyectos = Proyecto.query.count()
    proyectos_activos = Proyecto.query.filter(Proyecto.estado.in_(['planificacion', 'en_progreso'])).count()
    total_tareas = Tarea.query.count()
    tareas_pendientes = Tarea.query.filter_by(estado='pendiente').count()
    tareas_en_progreso = Tarea.query.filter_by(estado='en_progreso').count()
    
    # Próximos eventos de agenda
    proximos_eventos = Agenda.query.filter_by(estado='programado').order_by(Agenda.fecha_evento).limit(5).all()
    
    # Proyectos recientes
    proyectos_recientes = Proyecto.query.order_by(Proyecto.fecha_creacion.desc()).limit(5).all()
    
    # Tareas de alta prioridad
    tareas_alta_prioridad = Tarea.query.filter(
        Tarea.prioridad.in_(['alta', 'critica']),
        Tarea.estado.in_(['pendiente', 'en_progreso'])
    ).order_by(Tarea.fecha_fin_estimada).limit(5).all()
    
    return render_template('dashboard.html',
                         total_empresas=total_empresas,
                         total_proyectos=total_proyectos,
                         proyectos_activos=proyectos_activos,
                         total_tareas=total_tareas,
                         tareas_pendientes=tareas_pendientes,
                         tareas_en_progreso=tareas_en_progreso,
                         proximos_eventos=proximos_eventos,
                         proyectos_recientes=proyectos_recientes,
                         tareas_alta_prioridad=tareas_alta_prioridad)