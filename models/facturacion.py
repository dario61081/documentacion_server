from datetime import datetime
from . import db

class Factura(db.Model):
    __tablename__ = 'facturas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_comprobante = db.Column(db.String(50), unique=True, nullable=False)
    fecha_emision = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    fecha_vencimiento = db.Column(db.Date)
    subtotal = db.Column(db.Numeric(10, 2), default=0)
    impuestos = db.Column(db.Numeric(10, 2), default=0)
    total = db.Column(db.Numeric(10, 2), default=0)
    estado = db.Column(db.String(20), default='pendiente')  # pendiente, pagada, vencida, cancelada
    observaciones = db.Column(db.Text)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Claves foráneas
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyectos.id'), nullable=False)
    
    # Relaciones
    proyecto = db.relationship('Proyecto', backref='facturas')
    items = db.relationship('ItemFactura', backref='factura', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Factura {self.numero_comprobante}>'
    
    def calcular_totales(self):
        """Calcula los totales de la factura basado en sus items"""
        self.subtotal = sum(item.total for item in self.items)
        self.impuestos = self.subtotal * 0.10  # IVA 10%
        self.total = self.subtotal + self.impuestos
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_comprobante': self.numero_comprobante,
            'fecha_emision': self.fecha_emision.isoformat() if self.fecha_emision else None,
            'fecha_vencimiento': self.fecha_vencimiento.isoformat() if self.fecha_vencimiento else None,
            'subtotal': float(self.subtotal) if self.subtotal else 0,
            'impuestos': float(self.impuestos) if self.impuestos else 0,
            'total': float(self.total) if self.total else 0,
            'estado': self.estado,
            'observaciones': self.observaciones,
            'proyecto_id': self.proyecto_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }

class ItemFactura(db.Model):
    __tablename__ = 'items_factura'
    
    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(500), nullable=False)
    tipo_facturacion = db.Column(db.String(20), nullable=False)  # tiempo, objetivo
    cantidad = db.Column(db.Numeric(10, 2), nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Claves foráneas
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    tarea_id = db.Column(db.Integer, db.ForeignKey('tareas.id'), nullable=False)
    
    # Relaciones
    tarea = db.relationship('Tarea', backref='items_factura')
    
    def __repr__(self):
        return f'<ItemFactura {self.descripcion}>'
    
    def calcular_total(self):
        """Calcula el total del item"""
        self.total = self.cantidad * self.precio_unitario
    
    def to_dict(self):
        return {
            'id': self.id,
            'descripcion': self.descripcion,
            'tipo_facturacion': self.tipo_facturacion,
            'cantidad': float(self.cantidad) if self.cantidad else 0,
            'precio_unitario': float(self.precio_unitario) if self.precio_unitario else 0,
            'total': float(self.total) if self.total else 0,
            'factura_id': self.factura_id,
            'tarea_id': self.tarea_id,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }