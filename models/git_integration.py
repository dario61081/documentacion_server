from datetime import datetime
from . import db

class GitRepository(db.Model):
    __tablename__ = 'git_repositories'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    propietario = db.Column(db.String(100), nullable=False)  # owner/organization
    repositorio = db.Column(db.String(100), nullable=False)  # repo name
    tipo = db.Column(db.String(20), nullable=False)  # 'github' o 'gitea'
    url_base = db.Column(db.String(200))  # Para Gitea self-hosted
    token_acceso = db.Column(db.String(200))  # Token de API
    activo = db.Column(db.Boolean, default=True)
    fecha_ultima_sync = db.Column(db.DateTime)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Configuración de webhooks
    webhook_activo = db.Column(db.Boolean, default=False)
    fecha_ultimo_webhook = db.Column(db.DateTime)
    
    # Claves foráneas
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyectos.id'), nullable=False)
    
    # Relaciones
    issues = db.relationship('GitIssue', backref='repositorio', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<GitRepository {self.propietario}/{self.repositorio}>'
    
    @property
    def url_repositorio(self):
        """URL completa del repositorio"""
        if self.tipo == 'github':
            return f"https://github.com/{self.propietario}/{self.repositorio}"
        elif self.tipo == 'gitea':
            return f"{self.url_base}/{self.propietario}/{self.repositorio}"
        return None
    
    def get_repo_url(self):
        """Alias para url_repositorio para compatibilidad con templates"""
        return self.url_repositorio
    
    @property
    def api_url(self):
        """URL base de la API"""
        if self.tipo == 'github':
            return "https://api.github.com"
        elif self.tipo == 'gitea':
            return f"{self.url_base}/api/v1"
        return None
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'propietario': self.propietario,
            'repositorio': self.repositorio,
            'tipo': self.tipo,
            'url_base': self.url_base,
            'activo': self.activo,
            'fecha_ultima_sync': self.fecha_ultima_sync.isoformat() if self.fecha_ultima_sync else None,
            'proyecto_id': self.proyecto_id,
            'url_repositorio': self.url_repositorio,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

class GitIssue(db.Model):
    __tablename__ = 'git_issues'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_issue = db.Column(db.Integer, nullable=False)  # Número del issue en Git
    titulo_git = db.Column(db.String(200), nullable=False)
    descripcion_git = db.Column(db.Text)
    estado_git = db.Column(db.String(20), default='open')  # open, closed
    etiquetas = db.Column(db.Text)  # JSON string de labels
    asignado_git = db.Column(db.String(100))  # Usuario asignado en Git
    url_issue = db.Column(db.String(300))  # URL directa al issue
    fecha_creacion_git = db.Column(db.DateTime)
    fecha_actualizacion_git = db.Column(db.DateTime)
    fecha_ultima_sync = db.Column(db.DateTime, default=datetime.utcnow)
    sincronizado = db.Column(db.Boolean, default=True)
    
    # Claves foráneas
    repositorio_id = db.Column(db.Integer, db.ForeignKey('git_repositories.id'), nullable=False)
    tarea_id = db.Column(db.Integer, db.ForeignKey('tareas.id'), nullable=True)  # Puede no estar vinculado
    
    def __repr__(self):
        return f'<GitIssue #{self.numero_issue} - {self.titulo_git}>'
    
    @property
    def etiquetas_lista(self):
        """Convierte las etiquetas JSON a lista"""
        if self.etiquetas:
            import json
            try:
                return json.loads(self.etiquetas)
            except:
                return []
        return []
    
    def set_etiquetas(self, etiquetas_list):
        """Establece las etiquetas desde una lista"""
        import json
        self.etiquetas = json.dumps(etiquetas_list) if etiquetas_list else None
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_issue': self.numero_issue,
            'titulo_git': self.titulo_git,
            'descripcion_git': self.descripcion_git,
            'estado_git': self.estado_git,
            'etiquetas': self.etiquetas_lista,
            'asignado_git': self.asignado_git,
            'url_issue': self.url_issue,
            'fecha_creacion_git': self.fecha_creacion_git.isoformat() if self.fecha_creacion_git else None,
            'fecha_actualizacion_git': self.fecha_actualizacion_git.isoformat() if self.fecha_actualizacion_git else None,
            'fecha_sincronizacion': self.fecha_ultima_sync.isoformat() if self.fecha_ultima_sync else None,
            'sincronizado': self.sincronizado,
            'repositorio_id': self.repositorio_id,
            'tarea_id': self.tarea_id
        }