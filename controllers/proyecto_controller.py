from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Proyecto, Empresa
from forms.proyecto_forms import ProyectoForm

proyecto_bp = Blueprint('proyecto', __name__, url_prefix='/proyectos')

@proyecto_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    estado_filter = request.args.get('estado', '')
    empresa_filter = request.args.get('empresa_id', request.args.get('empresa', ''), type=int)
    
    query = Proyecto.query
    
    if estado_filter:
        query = query.filter_by(estado=estado_filter)
    if empresa_filter:
        query = query.filter_by(empresa_id=empresa_filter)
    
    proyectos = query.order_by(Proyecto.fecha_creacion.desc()).paginate(
        page=page, per_page=10, error_out=False)
    
    empresas = Empresa.query.filter_by(activa=True).all()
    return render_template('proyecto/index.html', proyectos=proyectos, empresas=empresas)

@proyecto_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    form = ProyectoForm()
    form.empresa_id.choices = [(e.id, e.nombre) for e in Empresa.query.filter_by(activa=True).all()]
    
    if form.validate_on_submit():
        proyecto = Proyecto(
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            estado=form.estado.data,
            prioridad=form.prioridad.data,
            fecha_inicio=form.fecha_inicio.data,
            fecha_fin_estimada=form.fecha_fin_estimada.data,
            fecha_fin_real=form.fecha_fin_real.data,
            presupuesto=form.presupuesto.data,
            progreso=form.progreso.data,
            empresa_id=form.empresa_id.data
        )
        db.session.add(proyecto)
        db.session.commit()
        flash('Proyecto creado exitosamente.', 'success')
        return redirect(url_for('proyecto.index'))
    return render_template('proyecto/form.html', form=form, title='Nuevo Proyecto')

@proyecto_bp.route('/<int:id>')
def detalle(id):
    proyecto = Proyecto.query.get_or_404(id)
    return render_template('proyecto/detalle.html', proyecto=proyecto)

@proyecto_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    proyecto = Proyecto.query.get_or_404(id)
    form = ProyectoForm(obj=proyecto)
    form.empresa_id.choices = [(e.id, e.nombre) for e in Empresa.query.filter_by(activa=True).all()]
    
    if form.validate_on_submit():
        form.populate_obj(proyecto)
        db.session.commit()
        flash('Proyecto actualizado exitosamente.', 'success')
        return redirect(url_for('proyecto.detalle', id=proyecto.id))
    return render_template('proyecto/form.html', form=form, title='Editar Proyecto', proyecto=proyecto)

@proyecto_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    proyecto = Proyecto.query.get_or_404(id)
    try:
        db.session.delete(proyecto)
        db.session.commit()
        flash('Proyecto eliminado exitosamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar el proyecto. Puede tener tareas o eventos asociados.', 'error')
    return redirect(url_for('proyecto.index'))

@proyecto_bp.route('/api')
def api_proyectos():
    proyectos = Proyecto.query.all()
    return jsonify([proyecto.to_dict() for proyecto in proyectos])