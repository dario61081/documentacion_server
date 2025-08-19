from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, make_response
import io
import csv
from openpyxl import Workbook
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
    per_page = max(1, min(request.args.get('per_page', 15, type=int), 100))
    activo_filter = request.args.get('activo', '')
    rol_filter = request.args.get('rol', '')
    q = (request.args.get('q', '') or '').strip()
    sort = (request.args.get('sort', 'fecha_creacion') or 'fecha_creacion').strip()
    direction = (request.args.get('dir', 'desc') or 'desc').lower()
    export = (request.args.get('export', '') or '').lower()
    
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
    # Orden permitido
    order_map = {
        'username': Usuario.username,
        'nombre': Usuario.nombre,
        'apellido': Usuario.apellido,
        'email': Usuario.email,
        'fecha_creacion': Usuario.fecha_creacion,
        'ultimo_login': Usuario.ultimo_login,
        'activo': Usuario.activo,
    }
    col = order_map.get(sort, Usuario.fecha_creacion)
    if direction == 'asc':
        query = query.order_by(col.asc())
    else:
        query = query.order_by(col.desc())

    # Export CSV/XLSX sin paginar
    if export == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID', 'Username', 'Nombre', 'Apellido', 'Email', 'Activo', 'Último login', 'Creado', 'Roles'])
        for u in query.all():
            writer.writerow([
                u.id,
                u.username or '',
                u.nombre or '',
                u.apellido or '',
                u.email or '',
                'sí' if u.activo else 'no',
                (u.ultimo_login.isoformat() if getattr(u, 'ultimo_login', None) else ''),
                (u.fecha_creacion.isoformat() if getattr(u, 'fecha_creacion', None) else ''),
                ', '.join(sorted([r.nombre for r in (u.roles or [])]))
            ])
        resp = make_response(output.getvalue())
        resp.headers['Content-Type'] = 'text/csv; charset=utf-8'
        resp.headers['Content-Disposition'] = 'attachment; filename=usuarios.csv'
        return resp
    elif export == 'xlsx':
        wb = Workbook()
        ws = wb.active
        ws.title = 'Usuarios'
        headers = ['ID', 'Username', 'Nombre', 'Apellido', 'Email', 'Activo', 'Último login', 'Creado', 'Roles']
        ws.append(headers)
        for u in query.all():
            ws.append([
                u.id,
                u.username or '',
                u.nombre or '',
                u.apellido or '',
                u.email or '',
                'sí' if u.activo else 'no',
                (u.ultimo_login.isoformat() if getattr(u, 'ultimo_login', None) else ''),
                (u.fecha_creacion.isoformat() if getattr(u, 'fecha_creacion', None) else ''),
                ', '.join(sorted([r.nombre for r in (u.roles or [])]))
            ])
        output = io.BytesIO()
        wb.save(output)
        resp = make_response(output.getvalue())
        resp.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        resp.headers['Content-Disposition'] = 'attachment; filename=usuarios.xlsx'
        return resp

    usuarios = query.paginate(page=page, per_page=per_page, error_out=False)
    
    roles = Rol.query.filter_by(activo=True).all()
    return render_template(
        'auth/usuarios.html',
        usuarios=usuarios,
        roles=roles,
        q=q,
        activo_filter=activo_filter,
        rol_filter=rol_filter,
        sort=sort,
        direction=direction,
        per_page=per_page,
    )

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
# API CRUD JSON Usuarios y Roles (seguro)
# =====================

def _count_active_admins():
    admin_role = Rol.query.filter_by(nombre='admin', activo=True).first()
    if not admin_role:
        return 0
    return Usuario.query.join(Usuario.roles).filter(
        Rol.id == admin_role.id,
        Usuario.activo.is_(True)
    ).count()

def _is_last_active_admin(usuario: Usuario):
    if not usuario.activo:
        return False
    admin_role = Rol.query.filter_by(nombre='admin', activo=True).first()
    if not admin_role:
        return False
    has_admin = any(r.id == admin_role.id for r in usuario.roles)
    if not has_admin:
        return False
    return _count_active_admins() == 1

@auth_bp.route('/api/usuarios', methods=['POST'])
@login_required
@permission_required('usuario.create')
def api_usuarios_create():
    data = request.get_json(silent=True) or {}
    required = ['username', 'email', 'nombre', 'apellido', 'password']
    missing = [k for k in required if not data.get(k)]
    if missing:
        return jsonify({'ok': False, 'error': f'Campos requeridos faltantes: {", ".join(missing)}'}), 400
    if Usuario.query.filter(Usuario.username.ilike(data['username'])).first():
        return jsonify({'ok': False, 'error': 'El nombre de usuario ya existe.'}), 409
    if Usuario.query.filter(Usuario.email.ilike(data['email'])).first():
        return jsonify({'ok': False, 'error': 'El email ya está registrado.'}), 409
    usuario = Usuario(
        username=data['username'].strip(),
        email=data['email'].strip(),
        nombre=data['nombre'].strip(),
        apellido=data['apellido'].strip(),
        activo=bool(data.get('activo', True))
    )
    usuario.set_password(data['password'])
    # Roles opcionales
    role_ids = data.get('roles', []) or []
    if role_ids:
        roles = Rol.query.filter(Rol.id.in_(role_ids), Rol.activo.is_(True)).all()
        usuario.roles = roles
    db.session.add(usuario)
    db.session.commit()
    return jsonify({'ok': True, 'usuario': usuario.to_dict()}), 201

@auth_bp.route('/api/usuarios/<int:uid>', methods=['PUT'])
@login_required
@permission_required('usuario.edit')
def api_usuarios_update(uid):
    usuario = Usuario.query.get_or_404(uid)
    data = request.get_json(silent=True) or {}
    # Cambios básicos
    for field in ('username', 'email', 'nombre', 'apellido'):
        if field in data and isinstance(data[field], str):
            setattr(usuario, field, data[field].strip())
    if 'activo' in data:
        new_activo = bool(data['activo'])
        if not new_activo and _is_last_active_admin(usuario):
            return jsonify({'ok': False, 'error': 'No se puede desactivar al último administrador activo.'}), 400
        usuario.activo = new_activo
    if 'password' in data and data['password']:
        usuario.set_password(data['password'])
    # Actualización de roles
    if 'roles' in data and isinstance(data['roles'], list):
        role_ids = data['roles']
        roles = Rol.query.filter(Rol.id.in_(role_ids), Rol.activo.is_(True)).all()
        # Salvaguarda: no quitar admin si es el último admin activo
        admin_role = Rol.query.filter_by(nombre='admin', activo=True).first()
        if admin_role and _is_last_active_admin(usuario):
            if not any(r.id == admin_role.id for r in roles):
                return jsonify({'ok': False, 'error': 'No se puede quitar el rol admin del último administrador activo.'}), 400
        usuario.roles = roles
    db.session.commit()
    return jsonify({'ok': True, 'usuario': usuario.to_dict()})

@auth_bp.route('/api/usuarios/<int:uid>', methods=['DELETE'])
@login_required
@permission_required('usuario.delete')
def api_usuarios_delete(uid):
    usuario = Usuario.query.get_or_404(uid)
    if _is_last_active_admin(usuario):
        return jsonify({'ok': False, 'error': 'No se puede eliminar al último administrador activo.'}), 400
    db.session.delete(usuario)
    db.session.commit()
    return jsonify({'ok': True})

@auth_bp.route('/api/usuarios/bulk', methods=['POST'])
@login_required
@permission_required('usuario.edit')
def api_usuarios_bulk():
    """Acciones masivas: activar/desactivar, asignar/quitar rol"""
    data = request.get_json(silent=True) or {}
    action = (data.get('action') or '').strip()
    user_ids = data.get('user_ids') or []
    if not action or not isinstance(user_ids, list) or not user_ids:
        return jsonify({'ok': False, 'error': 'Parámetros inválidos: action y user_ids son requeridos.'}), 400

    usuarios = Usuario.query.options(joinedload(Usuario.roles)).filter(Usuario.id.in_(user_ids)).all()
    affected = 0

    def _will_break_last_admin(u: Usuario, removing_admin_role: bool, deactivating: bool):
        if not u:
            return False
        if removing_admin_role or deactivating:
            return _is_last_active_admin(u)
        return False

    if action in ('activate', 'deactivate'):
        new_state = action == 'activate'
        for u in usuarios:
            if u.activo == new_state:
                continue
            if _will_break_last_admin(u, removing_admin_role=False, deactivating=(not new_state)):
                return jsonify({'ok': False, 'error': f'No se puede desactivar al último administrador activo (usuario id {u.id}).'}), 400
            u.activo = new_state
            affected += 1
        db.session.commit()
        return jsonify({'ok': True, 'affected': affected})

    elif action in ('add_role', 'remove_role'):
        role_id = data.get('role_id')
        if not role_id:
            return jsonify({'ok': False, 'error': 'role_id es requerido para esta acción.'}), 400
        rol = Rol.query.get(role_id)
        if not rol or not rol.activo:
            return jsonify({'ok': False, 'error': 'Rol no encontrado o inactivo.'}), 404
        for u in usuarios:
            has = any(r.id == rol.id for r in u.roles)
            if action == 'add_role':
                if not has:
                    u.roles.append(rol)
                    affected += 1
            else:  # remove_role
                if has:
                    removing_admin = (rol.nombre == 'admin')
                    if _will_break_last_admin(u, removing_admin_role=removing_admin, deactivating=False):
                        return jsonify({'ok': False, 'error': f'No se puede quitar el rol admin del último administrador activo (usuario id {u.id}).'}), 400
                    u.roles = [r for r in u.roles if r.id != rol.id]
                    affected += 1
        db.session.commit()
        return jsonify({'ok': True, 'affected': affected})

    else:
        return jsonify({'ok': False, 'error': 'Acción no soportada.'}), 400

@auth_bp.route('/api/roles', methods=['POST'])
@login_required
@permission_required('rol.create')
def api_roles_create():
    data = request.get_json(silent=True) or {}
    nombre = (data.get('nombre') or '').strip()
    if not nombre:
        return jsonify({'ok': False, 'error': 'El nombre del rol es requerido.'}), 400
    if Rol.query.filter_by(nombre=nombre).first():
        return jsonify({'ok': False, 'error': 'El nombre del rol ya está en uso.'}), 409
    rol = Rol(
        nombre=nombre,
        descripcion=(data.get('descripcion') or '').strip(),
        activo=bool(data.get('activo', True))
    )
    permiso_ids = data.get('permisos', []) or []
    if permiso_ids:
        permisos = Permiso.query.filter(Permiso.id.in_(permiso_ids)).all()
        rol.permisos = permisos
    db.session.add(rol)
    db.session.commit()
    return jsonify({'ok': True, 'rol': rol.to_dict()}), 201

@auth_bp.route('/api/roles/<int:rid>', methods=['PUT'])
@login_required
@permission_required('rol.edit')
def api_roles_update(rid):
    rol = Rol.query.get_or_404(rid)
    data = request.get_json(silent=True) or {}
    if 'nombre' in data:
        nuevo = (data['nombre'] or '').strip()
        if nuevo and nuevo != rol.nombre:
            if Rol.query.filter_by(nombre=nuevo).first():
                return jsonify({'ok': False, 'error': 'El nombre del rol ya está en uso.'}), 409
            rol.nombre = nuevo
    if 'descripcion' in data:
        rol.descripcion = (data['descripcion'] or '').strip()
    if 'activo' in data:
        rol.activo = bool(data['activo'])
    if 'permisos' in data and isinstance(data['permisos'], list):
        permisos = Permiso.query.filter(Permiso.id.in_(data['permisos'])).all()
        rol.permisos = permisos
    db.session.commit()
    return jsonify({'ok': True, 'rol': rol.to_dict()})

@auth_bp.route('/api/roles/<int:rid>', methods=['DELETE'])
@login_required
@permission_required('rol.delete')
def api_roles_delete(rid):
    rol = Rol.query.get_or_404(rid)
    # No permitir borrar si hay usuarios asignados
    assigned = Usuario.query.join(Usuario.roles).filter(Rol.id == rol.id).count()
    if assigned > 0:
        return jsonify({'ok': False, 'error': 'No se puede eliminar el rol: hay usuarios asignados.'}), 400
    db.session.delete(rol)
    db.session.commit()
    return jsonify({'ok': True})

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