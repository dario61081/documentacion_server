from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from . import db

# Tabla de asociación para la relación many-to-many entre usuarios y roles
usuario_roles = db.Table('usuario_roles',
    db.Column('usuario_id', db.Integer, db.ForeignKey('usuarios.id'), primary_key=True),
    db.Column('rol_id', db.Integer, db.ForeignKey('roles.id'), primary_key=True)
)

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    avatar = db.Column(db.String(255), nullable=True)  # Ruta del archivo de avatar
    activo = db.Column(db.Boolean, default=True)
    # Preferencias de UI
    theme_preference = db.Column(db.String(10), nullable=True)  # 'light' | 'dark'
    sidebar_collapsed = db.Column(db.Boolean, default=False)
    ultimo_login = db.Column(db.DateTime)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    roles = db.relationship('Rol', secondary=usuario_roles, lazy='subquery',
                           backref=db.backref('usuarios', lazy=True))
    
    def __repr__(self):
        return f'<Usuario {self.username}>'
    
    def set_password(self, password):
        """Establece la contraseña hasheada"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica la contraseña"""
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, rol_nombre):
        """Verifica si el usuario tiene un rol específico"""
        return any(rol.nombre == rol_nombre for rol in self.roles)
    
    def has_permission(self, permiso_nombre):
        """Verifica si el usuario tiene un permiso específico"""
        for rol in self.roles:
            if rol.has_permission(permiso_nombre):
                return True
        return False
    
    def get_permissions(self):
        """Obtiene todos los permisos del usuario"""
        permisos = set()
        for rol in self.roles:
            permisos.update([p.nombre for p in rol.permisos])
        return list(permisos)
    
    @property
    def nombre_completo(self):
        """Retorna el nombre completo del usuario"""
        return f"{self.nombre} {self.apellido}"
    
    @property
    def is_admin(self):
        """Verifica si el usuario es administrador"""
        return self.has_role('admin')
    
    def get_avatar_url(self):
        """Obtiene la URL del avatar del usuario"""
        if self.avatar:
            return f'/static/avatars/{self.avatar}'
        else:
            # Avatar por defecto usando Gravatar o iniciales
            import hashlib
            email_hash = hashlib.md5(self.email.lower().encode('utf-8')).hexdigest()
            return f'https://www.gravatar.com/avatar/{email_hash}?d=identicon&s=150'
    
    def get_initials(self):
        """Obtiene las iniciales del usuario"""
        return f"{self.nombre[0].upper()}{self.apellido[0].upper()}" if self.nombre and self.apellido else "??"
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'nombre_completo': self.nombre_completo,
            'avatar': self.avatar,
            'avatar_url': self.get_avatar_url(),
            'initials': self.get_initials(),
            'activo': self.activo,
            'theme_preference': self.theme_preference,
            'sidebar_collapsed': self.sidebar_collapsed,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None,
            'roles': [rol.nombre for rol in self.roles],
            'permisos': self.get_permissions(),
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

class Rol(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    permisos = db.relationship('Permiso', secondary='rol_permisos', lazy='subquery',
                              backref=db.backref('roles', lazy=True))
    
    def __repr__(self):
        return f'<Rol {self.nombre}>'
    
    def has_permission(self, permiso_nombre):
        """Verifica si el rol tiene un permiso específico"""
        return any(permiso.nombre == permiso_nombre for permiso in self.permisos)
    
    def add_permission(self, permiso):
        """Agrega un permiso al rol"""
        if permiso not in self.permisos:
            self.permisos.append(permiso)
    
    def remove_permission(self, permiso):
        """Remueve un permiso del rol"""
        if permiso in self.permisos:
            self.permisos.remove(permiso)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'activo': self.activo,
            'permisos': [permiso.nombre for permiso in self.permisos],
            'usuarios_count': len(self.usuarios),
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

# Tabla de asociación para la relación many-to-many entre roles y permisos
rol_permisos = db.Table('rol_permisos',
    db.Column('rol_id', db.Integer, db.ForeignKey('roles.id'), primary_key=True),
    db.Column('permiso_id', db.Integer, db.ForeignKey('permisos.id'), primary_key=True)
)

class Permiso(db.Model):
    __tablename__ = 'permisos'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    modulo = db.Column(db.String(50), nullable=False)  # empresa, proyecto, tarea, etc.
    accion = db.Column(db.String(20), nullable=False)  # view, create, edit, delete
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Permiso {self.nombre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'modulo': self.modulo,
            'accion': self.accion,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }