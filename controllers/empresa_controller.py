from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Empresa
from forms.empresa_forms import EmpresaForm

empresa_bp = Blueprint('empresa', __name__, url_prefix='/empresas')

@empresa_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    empresas = Empresa.query.order_by(Empresa.nombre).paginate(
        page=page, per_page=10, error_out=False)
    return render_template('empresa/index.html', empresas=empresas)

@empresa_bp.route('/nueva', methods=['GET', 'POST'])
def nueva():
    form = EmpresaForm()
    if form.validate_on_submit():
        empresa = Empresa(
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            direccion=form.direccion.data,
            telefono=form.telefono.data,
            email=form.email.data,
            activa=form.activa.data
        )
        db.session.add(empresa)
        db.session.commit()
        flash('Empresa creada exitosamente.', 'success')
        return redirect(url_for('empresa.index'))
    return render_template('empresa/form.html', form=form, title='Nueva Empresa')

@empresa_bp.route('/<int:id>')
def detalle(id):
    empresa = Empresa.query.get_or_404(id)
    return render_template('empresa/detalle.html', empresa=empresa)

@empresa_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    empresa = Empresa.query.get_or_404(id)
    form = EmpresaForm(obj=empresa)
    if form.validate_on_submit():
        form.populate_obj(empresa)
        db.session.commit()
        flash('Empresa actualizada exitosamente.', 'success')
        return redirect(url_for('empresa.detalle', id=empresa.id))
    return render_template('empresa/form.html', form=form, title='Editar Empresa', empresa=empresa)

@empresa_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    empresa = Empresa.query.get_or_404(id)
    try:
        db.session.delete(empresa)
        db.session.commit()
        flash('Empresa eliminada exitosamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar la empresa. Puede tener proyectos asociados.', 'error')
    return redirect(url_for('empresa.index'))

@empresa_bp.route('/api')
def api_empresas():
    empresas = Empresa.query.filter_by(activa=True).all()
    return jsonify([empresa.to_dict() for empresa in empresas])