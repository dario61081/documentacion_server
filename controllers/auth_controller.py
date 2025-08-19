from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from sqlalchemy.orm import joinedload
from models import db, Usuario, Rol, Permiso
from forms.auth_forms import LoginForm, RegistroForm, CambiarPasswordForm, UsuarioForm, RolForm, EditarPerfilForm
from datetime import datetime
from functools import wraps

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def permission_required(permission):
    """Decorador para verificar permisos específicos"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Debe iniciar sesión para acceder a esta página.', 'warning')
                return redirect(url_for('auth.login'))
            
            if not current_user.has_permission(permission):
                flash('No tiene permisos para acceder a esta página.', 'error')
                return redirect(url_for('main.dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def role_required(role):
    """Decorador para verificar roles específicos"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Debe iniciar sesión para acceder a esta página.', 'warning')
                return redirect(url_for('auth.login'))
            
            if not current_user.has_role(role):
                flash('No tiene el rol necesario para acceder a esta página.', 'error')
                return redirect(url_for('main.dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de inicio de sesión"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(username=form.username.data).first()
        
        if usuario and usuario.check_password(form.password.data):
            if not usuario.activo:
                flash('Su cuenta está desactivada. Contacte al administrador.', 'error')
                return render_template('auth/login.html', form=form)
            
            # Actualizar último login
            usuario.ultimo_login = datetime.utcnow()
            db.session.commit()
            
            login_user(usuario, remember=form.remember_me.data)
            flash(f'Bienvenido, {usuario.nombre_completo}!', 'success')
            
            # Redirigir a la página solicitada o al dashboard
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Usuario o contraseña incorrectos.', 'error')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Cerrar sesión"""
    logout_user()
    flash('Sesión cerrada exitosamente.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    """Registro de nuevos usuarios (solo para admins)"""
    if not current_user.is_authenticated or not current_user.has_permission('usuario.create'):
        flash('No tiene permisos para registrar usuarios.', 'error')
        return redirect(url_for('auth.login'))
    
    form = RegistroForm()
    if form.validate_on_submit():
        usuario = Usuario(
            username=form.username.data,
            email=form.email.data,
            nombre=form.nombre.data,
            apellido=form.apellido.data
        )
        usuario.set_password(form.password.data)
        
        # Asignar rol básico por defecto
        rol_usuario = Rol.query.filter_by(nombre='usuario').first()
        if rol_usuario:
            usuario.roles.append(rol_usuario)
        
        db.session.add(usuario)
        db.session.commit()
        
        flash(f'Usuario {usuario.username} registrado exitosamente.', 'success')
        return redirect(url_for('auth.usuarios'))
    
    return render_template('auth/registro.html', form=form)

@auth_bp.route('/perfil')
@login_required
def perfil():
    """Perfil del usuario actual"""
    return render_template('auth/perfil.html', usuario=current_user)

@auth_bp.route('/editar-perfil', methods=['GET', 'POST'])
@login_required
def editar_perfil():
    """Editar perfil del usuario actual"""
    form = EditarPerfilForm(usuario_original=current_user)
    
    if form.validate_on_submit():
        import os
        from werkzeug.utils import secure_filename
        import uuid
        
        # Actualizar datos básicos
        current_user.nombre = form.nombre.data
        current_user.apellido = form.apellido.data
        current_user.email = form.email.data
        
        # Manejar avatar
        if form.eliminar_avatar.data and current_user.avatar:
            # Eliminar avatar actual
            avatar_path = os.path.join('static/avatars', current_user.avatar)
            if os.path.exists(avatar_path):
                os.remove(avatar_path)
            current_user.avatar = None
        
        if form.avatar.data:
            # Eliminar avatar anterior si existe
            if current_user.avatar:
                old_avatar_path = os.path.join('static/avatars', current_user.avatar)
                if os.path.exists(old_avatar_path):
                    os.remove(old_avatar_path)
            
            # Guardar nuevo avatar
            filename = secure_filename(form.avatar.data.filename)
            # Generar nombre único
            name, ext = os.path.splitext(filename)
            unique_filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}{ext}"
            
            avatar_path = os.path.join('static/avatars', unique_filename)
            form.avatar.data.save(avatar_path)
            current_user.avatar = unique_filename
        
        db.session.commit()
        flash('Perfil actualizado exitosamente.', 'success')
        return redirect(url_for('auth.perfil'))
    
    # Pre-llenar formulario
    if request.method == 'GET':
        form.nombre.data = current_user.nombre
        form.apellido.data = current_user.apellido
        form.email.data = current_user.email
    
    return render_template('auth/editar_perfil.html', form=form, usuario=current_user)

@auth_bp.route('/cambiar-password', methods=['GET', 'POST'])
@login_required
def cambiar_password():
    """Cambiar contraseña del usuario actual"""
    form = CambiarPasswordForm()
    if form.validate_on_submit():
        if current_user.check_password(form.password_actual.data):
            current_user.set_password(form.password_nueva.data)
            db.session.commit()
            flash('Contraseña cambiada exitosamente.', 'success')
            return redirect(url_for('auth.perfil'))
        else:
            flash('La contraseña actual es incorrecta.', 'error')
    
    return render_template('auth/cambiar_password.html', form=form)

@auth_bp.route('/usuarios')
@login_required
@permission_required('usuario.view')
def usuarios():
    """Lista de usuarios"""
    page = request.args.get('page', 1, type=int)
    activo_filter = request.args.get('activo', '')
    rol_filter = request.args.get('rol', '')
    q = (request.args.get('q', '') or '').strip()
    
    # Eager loading de roles para evitar N+1
    query = Usuario.query.options(joinedload(Usuario.roles))
    
    if activo_filter:
        query = query.filter_by(activo=activo_filter == 'true')
    if rol_filter:
        query = query.join(Usuario.roles).filter(Rol.nombre == rol_filter)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            Usuario.username.ilike(like),
            Usuario.nombre.ilike(like),
            Usuario.apellido.ilike(like),
            Usuario.email.ilike(like)
        ))
    
    usuarios = query.order_by(Usuario.fecha_creacion.desc()).paginate(
        page=page, per_page=15, error_out=False)
    
    roles = Rol.query.filter_by(activo=True).all()
    return render_template('auth/usuarios.html', usuarios=usuarios, roles=roles, q=q, activo_filter=activo_filter, rol_filter=rol_filter)

@auth_bp.route('/usuarios/<int:id>')
@login_required
@permission_required('usuario.view')
def usuario_detalle(id):
    """Detalle de usuario"""
    usuario = Usuario.query.get_or_404(id)
    return render_template('auth/usuario_detalle.html', usuario=usuario)

@auth_bp.route('/roles')
@login_required
@permission_required('rol.view')
def roles():
    """Lista de roles"""
    page = request.args.get('page', 1, type=int)
    activo_filter = request.args.get('activo', '')
    
    query = Rol.query
    
    if activo_filter:
        query = query.filter_by(activo=activo_filter == 'true')
    
    roles = query.order_by(Rol.fecha_creacion.desc()).paginate(
        page=page, per_page=15, error_out=False)
    
    return render_template('auth/roles.html', roles=roles)

@auth_bp.route('/permisos')
@login_required
@permission_required('permiso.view')
def permisos():
    """Lista de permisos"""
    permisos = Permiso.query.order_by(Permiso.modulo, Permiso.accion).all()
    
    # Agrupar permisos por módulo
    permisos_por_modulo = {}
    for permiso in permisos:
        if permiso.modulo not in permisos_por_modulo:
            permisos_por_modulo[permiso.modulo] = []
        permisos_por_modulo[permiso.modulo].append(permiso)
    
    return render_template('auth/permisos.html', permisos_por_modulo=permisos_por_modulo)

@auth_bp.route('/api/usuarios')
@login_required
@permission_required('usuario.view')
def api_usuarios():
    """API para obtener usuarios"""
    usuarios = Usuario.query.all()
    return jsonify([usuario.to_dict() for usuario in usuarios])

@auth_bp.route('/api/roles')
@login_required
@permission_required('rol.view')
def api_roles():
    """API para obtener roles"""
    roles = Rol.query.all()
    return jsonify([rol.to_dict() for rol in roles])

@auth_bp.route('/api/permisos')
@login_required
@permission_required('permiso.view')
def api_permisos():
    """API para obtener permisos"""
    permisos = Permiso.query.all()
    return jsonify([permiso.to_dict() for permiso in permisos])

# =====================
# Preferencias de Usuario (API)
# =====================

@auth_bp.route('/api/preferences', methods=['GET'])
@login_required
def api_get_preferences():
    """Obtiene las preferencias del usuario autenticado"""
    prefs = {
        'theme_preference': current_user.theme_preference,
        'sidebar_collapsed': bool(current_user.sidebar_collapsed),
    }
    return jsonify(prefs)

@auth_bp.route('/api/preferences', methods=['POST'])
@login_required
def api_set_preferences():
    """Actualiza parcial o totalmente las preferencias del usuario autenticado"""
    data = request.get_json(silent=True) or {}
    changed = False
    theme = data.get('theme_preference')
    if theme in ('light', 'dark'):
        current_user.theme_preference = theme
        changed = True
    if 'sidebar_collapsed' in data:
        try:
            current_user.sidebar_collapsed = bool(data['sidebar_collapsed'])
            changed = True
        except Exception:
            pass
    if changed:
        db.session.commit()
    return jsonify({
        'ok': True,
        'theme_preference': current_user.theme_preference,
        'sidebar_collapsed': bool(current_user.sidebar_collapsed)
    })