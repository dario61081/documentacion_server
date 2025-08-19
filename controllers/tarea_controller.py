from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Tarea, Proyecto, GitIssue
from sqlalchemy import text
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
        # Asignar numero_ticket secuencial por proyecto para estados abiertos
        if tarea.estado in ('pendiente', 'en_progreso'):
            try:
                # Obtener siguiente numero por proyecto (ignora NULLs)
                next_num = db.session.execute(
                    text("SELECT COALESCE(MAX(numero_ticket), 0) + 1 FROM tareas WHERE proyecto_id = :pid"),
                    {"pid": tarea.proyecto_id}
                ).scalar()
                db.session.execute(
                    text("UPDATE tareas SET numero_ticket = :num WHERE id = :tid AND (numero_ticket IS NULL OR numero_ticket = 0)"),
                    {"num": next_num, "tid": tarea.id}
                )
                db.session.commit()
            except Exception:
                db.session.rollback()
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
    # Bloquear edicion de tareas facturadas
    if getattr(tarea, 'facturada', False) or tarea.estado == 'facturada':
        flash('Esta tarea está facturada y no se puede editar.', 'warning')
        return redirect(url_for('tarea.detalle', id=tarea.id))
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

@tarea_bp.route('/crear-desde-issue', methods=['POST'])
def crear_desde_issue():
    """Crear una tarea desde un issue de Git"""
    issue_id = request.form.get('issue_id', type=int)
    proyecto_id = request.form.get('proyecto_id', type=int)
    titulo = request.form.get('titulo', '')
    descripcion = request.form.get('descripcion', '')
    
    if not issue_id or not proyecto_id:
        flash('Datos incompletos para crear la tarea.', 'error')
        return redirect(url_for('git.issues'))
    
    # Verificar que el issue existe y no tiene tarea asociada
    issue = GitIssue.query.get_or_404(issue_id)
    if issue.tarea_id:
        flash('Este issue ya tiene una tarea asociada.', 'warning')
        return redirect(url_for('git.issues'))
    
    # Verificar que el proyecto existe
    proyecto = Proyecto.query.get_or_404(proyecto_id)
    
    try:
        # Crear la tarea
        tarea = Tarea(
            titulo=titulo or issue.titulo_git,
            descripcion=descripcion or f"Tarea creada desde issue #{issue.numero_issue}\n\n{issue.descripcion_git or ''}",
            estado='pendiente' if issue.estado_git == 'open' else 'completada',
            prioridad='media',  # Prioridad por defecto
            tipo='tarea',
            asignado_a=issue.asignado_git,
            proyecto_id=proyecto_id
        )
        
        db.session.add(tarea)
        db.session.flush()  # Para obtener el ID de la tarea
        
        # Vincular el issue con la tarea
        issue.tarea_id = tarea.id
        
        db.session.commit()
        
        flash(f'Tarea creada exitosamente desde issue #{issue.numero_issue}.', 'success')
        return redirect(url_for('tarea.detalle', id=tarea.id))
        
    except Exception as e:
        db.session.rollback()
        flash('Error al crear la tarea desde el issue.', 'error')
        return redirect(url_for('git.issues'))

@tarea_bp.route('/api')
def api_tareas():
    tareas = Tarea.query.all()
    return jsonify([tarea.to_dict() for tarea in tareas])