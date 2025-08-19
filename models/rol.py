from . import db

class Rol(db.Model):
    __tablename__ = 'roles'
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(255))
    usuarios = db.relationship('Usuario', secondary='usuario_rol', back_populates='roles')

    def __repr__(self):
        return f'<Rol {self.nombre}>'
