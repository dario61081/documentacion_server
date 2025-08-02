from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Usuario, Rol, Permiso
from forms.auth_forms import UsuarioForm, RolForm
from controllers.auth_controller import permission_required

usuario_bp = Blueprint('usuario', __name__, url_prefix='/usuarios')

@usuario_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
@permission_required('usuario.create')
def nuevo():
    """Crear nuevo usuario"""
    form = UsuarioForm()
    
    if form.validate_on_submit():
        usuario = Usuario(
            username=form.username.data,
            email=form.email.data,
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            activo=form.activo.data
        )
        
        # Establecer contraseña temporal
        usuario.set_password('admin')  # Contraseña temporal
        
        # Asignar roles seleccionados
        roles_seleccionados = Rol.query.filter(Rol.id.in_(form.roles.data)).all()
        usuario.roles = roles_seleccionados
        
        db.session.add(usuario)
        db.session.commit()
        
        flash(f'Usuario {usuario.username} creado exitosamente. Contraseña temporal: admin', 'success')
        return redirect(url_for('auth.usuarios'))
    
    return render_template('auth/usuario_form.html', form=form, title='Nuevo Usuario')

@usuario_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@permission_required('usuario.edit')
def editar(id):
    """Editar usuario"""
    usuario = Usuario.query.get_or_404(id)
    form = UsuarioForm(usuario_original=usuario, obj=usuario)
    
    # Pre-seleccionar roles actuales
    if request.method == 'GET':
        form.roles.data = [rol.id for rol in usuario.roles]
    
    if form.validate_on_submit():
        form.populate_obj(usuario)
        
        # Actualizar roles
        roles_seleccionados = Rol.query.filter(Rol.id.in_(form.roles.data)).all()
        usuario.roles = roles_seleccionados
        
        db.session.commit()
        flash(f'Usuario {usuario.username} actualizado exitosamente.', 'success')
        return redirect(url_for('auth.usuario_detalle', id=usuario.id))
    
    return render_template('auth/usuario_form.html', form=form, title='Editar Usuario', usuario=usuario)

@usuario_bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
@permission_required('usuario.delete')
def eliminar(id):
    """Eliminar usuario"""
    usuario = Usuario.query.get_or_404(id)
    
    if usuario.id == current_user.id:
        flash('No puede eliminar su propio usuario.', 'error')
        return redirect(url_for('auth.usuarios'))
    
    if usuario.is_admin and Usuario.query.join(Usuario.roles).filter(Rol.nombre == 'admin').count() <= 1:
        flash('No puede eliminar el último administrador del sistema.', 'error')
        return redirect(url_for('auth.usuarios'))
    
    username = usuario.username
    db.session.delete(usuario)
    db.session.commit()
    
    flash(f'Usuario {username} eliminado exitosamente.', 'success')
    return redirect(url_for('auth.usuarios'))

@usuario_bp.route('/<int:id>/toggle-activo', methods=['POST'])
@login_required
@permission_required('usuario.edit')
def toggle_activo(id):
    """Activar/desactivar usuario"""
    usuario = Usuario.query.get_or_404(id)
    
    if usuario.id == current_user.id:
        flash('No puede desactivar su propio usuario.', 'error')
        return redirect(url_for('auth.usuarios'))
    
    usuario.activo = not usuario.activo
    db.session.commit()
    
    estado = 'activado' if usuario.activo else 'desactivado'
    flash(f'Usuario {usuario.username} {estado} exitosamente.', 'success')
    return redirect(url_for('auth.usuarios'))

@usuario_bp.route('/<int:id>/reset-password', methods=['POST'])
@login_required
@permission_required('usuario.edit')
def reset_password(id):
    """Resetear contraseña de usuario"""
    usuario = Usuario.query.get_or_404(id)
    
    nueva_password = 'admin'  # Contraseña temporal
    usuario.set_password(nueva_password)
    db.session.commit()
    
    flash(f'Contraseña de {usuario.username} reseteada. Nueva contraseña: {nueva_password}', 'success')
    return redirect(url_for('auth.usuario_detalle', id=usuario.id))

# Controlador para roles
rol_bp = Blueprint('rol', __name__, url_prefix='/roles')

@rol_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
@permission_required('rol.create')
def nuevo():
    """Crear nuevo rol"""
    form = RolForm()
    
    if form.validate_on_submit():
        rol = Rol(
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            activo=form.activo.data
        )
        
        # Asignar permisos seleccionados
        permisos_seleccionados = Permiso.query.filter(Permiso.id.in_(form.permisos.data)).all()
        rol.permisos = permisos_seleccionados
        
        db.session.add(rol)
        db.session.commit()
        
        flash(f'Rol {rol.nombre} creado exitosamente.', 'success')
        return redirect(url_for('auth.roles'))
    
    return render_template('auth/rol_form.html', form=form, title='Nuevo Rol')

@rol_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@permission_required('rol.edit')
def editar(id):
    """Editar rol"""
    rol = Rol.query.get_or_404(id)
    form = RolForm(rol_original=rol, obj=rol)
    
    # Pre-seleccionar permisos actuales
    if request.method == 'GET':
        form.permisos.data = [permiso.id for permiso in rol.permisos]
    
    if form.validate_on_submit():
        form.populate_obj(rol)
        
        # Actualizar permisos
        permisos_seleccionados = Permiso.query.filter(Permiso.id.in_(form.permisos.data)).all()
        rol.permisos = permisos_seleccionados
        
        db.session.commit()
        flash(f'Rol {rol.nombre} actualizado exitosamente.', 'success')
        return redirect(url_for('auth.roles'))
    
    return render_template('auth/rol_form.html', form=form, title='Editar Rol', rol=rol)

@rol_bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
@permission_required('rol.delete')
def eliminar(id):
    """Eliminar rol"""
    rol = Rol.query.get_or_404(id)
    
    if rol.nombre == 'admin':
        flash('No puede eliminar el rol de administrador.', 'error')
        return redirect(url_for('auth.roles'))
    
    if len(rol.usuarios) > 0:
        flash(f'No puede eliminar el rol {rol.nombre} porque tiene usuarios asignados.', 'error')
        return redirect(url_for('auth.roles'))
    
    nombre = rol.nombre
    db.session.delete(rol)
    db.session.commit()
    
    flash(f'Rol {nombre} eliminado exitosamente.', 'success')
    return redirect(url_for('auth.roles'))

@rol_bp.route('/<int:id>/toggle-activo', methods=['POST'])
@login_required
@permission_required('rol.edit')
def toggle_activo(id):
    """Activar/desactivar rol"""
    rol = Rol.query.get_or_404(id)
    
    if rol.nombre == 'admin':
        flash('No puede desactivar el rol de administrador.', 'error')
        return redirect(url_for('auth.roles'))
    
    rol.activo = not rol.activo
    db.session.commit()
    
    estado = 'activado' if rol.activo else 'desactivado'
    flash(f'Rol {rol.nombre} {estado} exitosamente.', 'success')
    return redirect(url_for('auth.roles'))