from datetime import datetime
from . import db

class Tarea(db.Model):
    __tablename__ = 'tareas'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    estado = db.Column(db.String(20), default='pendiente')  # pendiente, en_progreso, completada, cancelada, facturada
    prioridad = db.Column(db.String(10), default='media')  # baja, media, alta, critica
    tipo = db.Column(db.String(20), default='tarea')  # tarea, bug, mejora, historia
    asignado_a = db.Column(db.String(100))  # Nombre del responsable
    estimacion_horas = db.Column(db.Integer)
    horas_trabajadas = db.Column(db.Integer, default=0)
    fecha_inicio = db.Column(db.Date)
    fecha_fin_estimada = db.Column(db.Date)
    fecha_fin_real = db.Column(db.Date)
    comentarios = db.Column(db.Text)
    # Campos de facturación
    facturada = db.Column(db.Boolean, default=False)
    numero_comprobante_factura = db.Column(db.String(50))
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Claves foráneas
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyectos.id'), nullable=False)
    
    # Relaciones
    git_issues = db.relationship('GitIssue', backref='tarea', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Tarea {self.titulo}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'estado': self.estado,
            'prioridad': self.prioridad,
            'tipo': self.tipo,
            'asignado_a': self.asignado_a,
            'estimacion_horas': self.estimacion_horas,
            'horas_trabajadas': self.horas_trabajadas,
            'fecha_inicio': self.fecha_inicio.isoformat() if self.fecha_inicio else None,
            'fecha_fin_estimada': self.fecha_fin_estimada.isoformat() if self.fecha_fin_estimada else None,
            'fecha_fin_real': self.fecha_fin_real.isoformat() if self.fecha_fin_real else None,
            'comentarios': self.comentarios,
            'proyecto_id': self.proyecto_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }