from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Tarea, Proyecto
from forms.tarea_forms import TareaForm

tarea_bp = Blueprint('tarea', __name__, url_prefix='/tareas')

@tarea_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    estado_filter = request.args.get('estado', '')
    proyecto_filter = request.args.get('proyecto', '', type=int)
    prioridad_filter = request.args.get('prioridad', '')
    
    query = Tarea.query
    
    if estado_filter:
        query = query.filter_by(estado=estado_filter)
    if proyecto_filter:
        query = query.filter_by(proyecto_id=proyecto_filter)
    if prioridad_filter:
        query = query.filter_by(prioridad=prioridad_filter)
    
    tareas = query.order_by(Tarea.fecha_creacion.desc()).paginate(
        page=page, per_page=15, error_out=False)
    
    proyectos = Proyecto.query.all()
    return render_template('tarea/index.html', tareas=tareas, proyectos=proyectos)

@tarea_bp.route('/nueva', methods=['GET', 'POST'])
def nueva():
    form = TareaForm()
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        tarea = Tarea(
            titulo=form.titulo.data,
            descripcion=form.descripcion.data,
            estado=form.estado.data,
            prioridad=form.prioridad.data,
            tipo=form.tipo.data,
            asignado_a=form.asignado_a.data,
            estimacion_horas=form.estimacion_horas.data,
            horas_trabajadas=form.horas_trabajadas.data,
            fecha_inicio=form.fecha_inicio.data,
            fecha_fin_estimada=form.fecha_fin_estimada.data,
            fecha_fin_real=form.fecha_fin_real.data,
            comentarios=form.comentarios.data,
            proyecto_id=form.proyecto_id.data
        )
        db.session.add(tarea)
        db.session.commit()
        flash('Tarea creada exitosamente.', 'success')
        return redirect(url_for('tarea.index'))
    return render_template('tarea/form.html', form=form, title='Nueva Tarea')

@tarea_bp.route('/<int:id>')
def detalle(id):
    tarea = Tarea.query.get_or_404(id)
    return render_template('tarea/detalle.html', tarea=tarea)

@tarea_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    tarea = Tarea.query.get_or_404(id)
    form = TareaForm(obj=tarea)
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        form.populate_obj(tarea)
        db.session.commit()
        flash('Tarea actualizada exitosamente.', 'success')
        return redirect(url_for('tarea.detalle', id=tarea.id))
    return render_template('tarea/form.html', form=form, title='Editar Tarea', tarea=tarea)

@tarea_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    tarea = Tarea.query.get_or_404(id)
    db.session.delete(tarea)
    db.session.commit()
    flash('Tarea eliminada exitosamente.', 'success')
    return redirect(url_for('tarea.index'))

@tarea_bp.route('/api')
def api_tareas():
    tareas = Tarea.query.all()
    return jsonify([tarea.to_dict() for tarea in tareas])