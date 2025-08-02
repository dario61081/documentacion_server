from datetime import datetime
from . import db

# Tabla de asociación para tags de documentos
documento_tags = db.Table('documento_tags',
    db.Column('documento_id', db.Integer, db.ForeignKey('documentos.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)

class Documento(db.Model):
    __tablename__ = 'documentos'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    contenido = db.Column(db.Text, nullable=False)  # Contenido en Markdown
    contenido_html = db.Column(db.Text)  # Contenido renderizado en HTML
    resumen = db.Column(db.String(500))  # Resumen corto para búsquedas
    estado = db.Column(db.String(20), default='borrador')  # borrador, publicado, archivado
    version = db.Column(db.Integer, default=1)
    es_publico = db.Column(db.Boolean, default=False)  # Si es visible para todos los usuarios
    orden = db.Column(db.Integer, default=0)  # Para ordenar documentos en categorías
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    fecha_publicacion = db.Column(db.DateTime)
    
    # Claves foráneas
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyectos.id'), nullable=True)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias_doc.id'), nullable=True)
    autor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    documento_padre_id = db.Column(db.Integer, db.ForeignKey('documentos.id'), nullable=True)
    
    # Relaciones
    autor = db.relationship('Usuario', backref='documentos_creados', lazy=True)
    proyecto = db.relationship('Proyecto', backref='documentos', lazy=True)
    categoria = db.relationship('CategoriaDocumento', backref='documentos', lazy=True)
    tags = db.relationship('Tag', secondary=documento_tags, lazy='subquery',
                          backref=db.backref('documentos', lazy=True))
    versiones = db.relationship('VersionDocumento', backref='documento', lazy=True, 
                               cascade='all, delete-orphan', order_by='VersionDocumento.numero.desc()')
    comentarios = db.relationship('ComentarioDocumento', backref='documento', lazy=True,
                                 cascade='all, delete-orphan', order_by='ComentarioDocumento.fecha_creacion.desc()')
    subdocumentos = db.relationship('Documento', backref=db.backref('documento_padre', remote_side=[id]),
                                   lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Documento {self.titulo}>'
    
    def renderizar_markdown(self):
        """Convierte el contenido Markdown a HTML"""
        import markdown
        from markdown.extensions import codehilite, tables, toc
        
        md = markdown.Markdown(extensions=[
            'codehilite',
            'tables', 
            'toc',
            'fenced_code',
            'nl2br'
        ])
        self.contenido_html = md.convert(self.contenido)
        return self.contenido_html
    
    def crear_version(self, usuario_id, comentario=''):
        """Crea una nueva versión del documento"""
        version = VersionDocumento(
            documento_id=self.id,
            numero=self.version,
            titulo=self.titulo,
            contenido=self.contenido,
            usuario_id=usuario_id,
            comentario=comentario
        )
        self.version += 1
        db.session.add(version)
        return version
    
    def get_ruta_completa(self):
        """Obtiene la ruta completa del documento incluyendo padres"""
        ruta = [self.titulo]
        padre = self.documento_padre
        while padre:
            ruta.insert(0, padre.titulo)
            padre = padre.documento_padre
        return ' > '.join(ruta)
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'contenido': self.contenido,
            'contenido_html': self.contenido_html,
            'resumen': self.resumen,
            'estado': self.estado,
            'version': self.version,
            'es_publico': self.es_publico,
            'orden': self.orden,
            'proyecto_id': self.proyecto_id,
            'categoria_id': self.categoria_id,
            'autor_id': self.autor_id,
            'documento_padre_id': self.documento_padre_id,
            'tags': [tag.nombre for tag in self.tags],
            'ruta_completa': self.get_ruta_completa(),
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None,
            'fecha_publicacion': self.fecha_publicacion.isoformat() if self.fecha_publicacion else None
        }

class CategoriaDocumento(db.Model):
    __tablename__ = 'categorias_doc'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    color = db.Column(db.String(7), default='#007bff')  # Color hexadecimal
    icono = db.Column(db.String(50), default='fas fa-folder')  # Clase de icono FontAwesome
    orden = db.Column(db.Integer, default=0)
    activa = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Claves foráneas
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyectos.id'), nullable=True)
    categoria_padre_id = db.Column(db.Integer, db.ForeignKey('categorias_doc.id'), nullable=True)
    
    # Relaciones
    proyecto = db.relationship('Proyecto', backref='categorias_documentacion', lazy=True)
    subcategorias = db.relationship('CategoriaDocumento', backref=db.backref('categoria_padre', remote_side=[id]),
                                   lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<CategoriaDocumento {self.nombre}>'
    
    def get_ruta_completa(self):
        """Obtiene la ruta completa de la categoría incluyendo padres"""
        ruta = [self.nombre]
        padre = self.categoria_padre
        while padre:
            ruta.insert(0, padre.nombre)
            padre = padre.categoria_padre
        return ' > '.join(ruta)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'color': self.color,
            'icono': self.icono,
            'orden': self.orden,
            'activa': self.activa,
            'proyecto_id': self.proyecto_id,
            'categoria_padre_id': self.categoria_padre_id,
            'ruta_completa': self.get_ruta_completa(),
            'documentos_count': len(self.documentos),
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

class Tag(db.Model):
    __tablename__ = 'tags'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    color = db.Column(db.String(7), default='#6c757d')  # Color hexadecimal
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Tag {self.nombre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'color': self.color,
            'documentos_count': len(self.documentos),
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

class VersionDocumento(db.Model):
    __tablename__ = 'versiones_documento'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    contenido = db.Column(db.Text, nullable=False)
    comentario = db.Column(db.String(500))  # Comentario sobre los cambios
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Claves foráneas
    documento_id = db.Column(db.Integer, db.ForeignKey('documentos.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    
    # Relaciones
    usuario = db.relationship('Usuario', backref='versiones_creadas', lazy=True)
    
    def __repr__(self):
        return f'<VersionDocumento {self.documento_id} v{self.numero}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero': self.numero,
            'titulo': self.titulo,
            'contenido': self.contenido,
            'comentario': self.comentario,
            'documento_id': self.documento_id,
            'usuario_id': self.usuario_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

class ComentarioDocumento(db.Model):
    __tablename__ = 'comentarios_documento'
    
    id = db.Column(db.Integer, primary_key=True)
    contenido = db.Column(db.Text, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Claves foráneas
    documento_id = db.Column(db.Integer, db.ForeignKey('documentos.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    comentario_padre_id = db.Column(db.Integer, db.ForeignKey('comentarios_documento.id'), nullable=True)
    
    # Relaciones
    usuario = db.relationship('Usuario', backref='comentarios_documentos', lazy=True)
    respuestas = db.relationship('ComentarioDocumento', backref=db.backref('comentario_padre', remote_side=[id]),
                                lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ComentarioDocumento {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'contenido': self.contenido,
            'documento_id': self.documento_id,
            'usuario_id': self.usuario_id,
            'comentario_padre_id': self.comentario_padre_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }