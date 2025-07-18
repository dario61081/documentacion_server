from datetime import datetime
from . import db

class Agenda(db.Model):
    __tablename__ = 'agendas'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    tipo = db.Column(db.String(20), default='reunion')  # reunion, hito, entrega, revision
    fecha_evento = db.Column(db.DateTime, nullable=False)
    duracion_minutos = db.Column(db.Integer, default=60)
    ubicacion = db.Column(db.String(200))
    participantes = db.Column(db.Text)  # Lista de participantes separados por comas
    estado = db.Column(db.String(20), default='programado')  # programado, en_curso, completado, cancelado
    notas = db.Column(db.Text)
    recordatorio = db.Column(db.Boolean, default=True)
    minutos_recordatorio = db.Column(db.Integer, default=15)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Claves foráneas
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyectos.id'), nullable=False)
    
    def __repr__(self):
        return f'<Agenda {self.titulo}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'tipo': self.tipo,
            'fecha_evento': self.fecha_evento.isoformat() if self.fecha_evento else None,
            'duracion_minutos': self.duracion_minutos,
            'ubicacion': self.ubicacion,
            'participantes': self.participantes,
            'estado': self.estado,
            'notas': self.notas,
            'recordatorio': self.recordatorio,
            'minutos_recordatorio': self.minutos_recordatorio,
            'proyecto_id': self.proyecto_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }