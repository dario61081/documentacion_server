from datetime import datetime
from . import db

class Proyecto(db.Model):
    __tablename__ = 'proyectos'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    estado = db.Column(db.String(20), default='planificacion')  # planificacion, en_progreso, completado, cancelado
    prioridad = db.Column(db.String(10), default='media')  # baja, media, alta, critica
    fecha_inicio = db.Column(db.Date)
    fecha_fin_estimada = db.Column(db.Date)
    fecha_fin_real = db.Column(db.Date)
    presupuesto = db.Column(db.Numeric(10, 2))
    progreso = db.Column(db.Integer, default=0)  # Porcentaje de 0 a 100
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Claves for‡neas
    empresa_id = db.Column(db.Integer, db.ForeignKey('empresas.id'), nullable=False)
    
    # Relaciones
    tareas = db.relationship('Tarea', backref='proyecto', lazy=True, cascade='all, delete-orphan')
    agendas = db.relationship('Agenda', backref='proyecto', lazy=True, cascade='all, delete-orphan')
    git_repositories = db.relationship('GitRepository', backref='proyecto', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Proyecto {self.nombre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'estado': self.estado,
            'prioridad': self.prioridad,
            'fecha_inicio': self.fecha_inicio.isoformat() if self.fecha_inicio else None,
            'fecha_fin_estimada': self.fecha_fin_estimada.isoformat() if self.fecha_fin_estimada else None,
            'fecha_fin_real': self.fecha_fin_real.isoformat() if self.fecha_fin_real else None,
            'presupuesto': float(self.presupuesto) if self.presupuesto else None,
            'progreso': self.progreso,
            'empresa_id': self.empresa_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }