from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Factura, ItemFactura, Tarea, Proyecto
from forms.facturacion_forms import FacturaForm, TareaFacturacionForm, CalculadoraFacturacionForm
from datetime import datetime, timedelta
from decimal import Decimal

facturacion_bp = Blueprint('facturacion', __name__, url_prefix='/facturacion')

@facturacion_bp.route('/')
def index():
    """Lista de facturas"""
    page = request.args.get('page', 1, type=int)
    estado_filter = request.args.get('estado', '')
    proyecto_filter = request.args.get('proyecto', '', type=int)
    
    query = Factura.query
    
    if estado_filter:
        query = query.filter_by(estado=estado_filter)
    if proyecto_filter:
        query = query.filter_by(proyecto_id=proyecto_filter)
    
    facturas = query.order_by(Factura.fecha_creacion.desc()).paginate(
        page=page, per_page=15, error_out=False)
    
    proyectos = Proyecto.query.all()
    return render_template('facturacion/index.html', facturas=facturas, proyectos=proyectos)

@facturacion_bp.route('/nueva', methods=['GET', 'POST'])
def nueva():
    """Crear nueva factura"""
    form = FacturaForm()
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        # Verificar que el número de comprobante sea único
        if Factura.query.filter_by(numero_comprobante=form.numero_comprobante.data).first():
            flash('El número de comprobante ya existe.', 'error')
            return render_template('facturacion/form.html', form=form, title='Nueva Factura')
        
        factura = Factura(
            numero_comprobante=form.numero_comprobante.data,
            fecha_emision=form.fecha_emision.data,
            fecha_vencimiento=form.fecha_vencimiento.data,
            proyecto_id=form.proyecto_id.data,
            observaciones=form.observaciones.data
        )
        db.session.add(factura)
        db.session.commit()
        flash('Factura creada exitosamente.', 'success')
        return redirect(url_for('facturacion.detalle', id=factura.id))
    
    return render_template('facturacion/form.html', form=form, title='Nueva Factura')

@facturacion_bp.route('/<int:id>')
def detalle(id):
    """Detalle de factura"""
    factura = Factura.query.get_or_404(id)
    return render_template('facturacion/detalle.html', factura=factura)

@facturacion_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    """Editar factura"""
    factura = Factura.query.get_or_404(id)
    form = FacturaForm(obj=factura)
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        # Verificar que el número de comprobante sea único (excluyendo la factura actual)
        existing = Factura.query.filter_by(numero_comprobante=form.numero_comprobante.data).first()
        if existing and existing.id != factura.id:
            flash('El número de comprobante ya existe.', 'error')
            return render_template('facturacion/form.html', form=form, title='Editar Factura', factura=factura)
        
        form.populate_obj(factura)
        db.session.commit()
        flash('Factura actualizada exitosamente.', 'success')
        return redirect(url_for('facturacion.detalle', id=factura.id))
    
    return render_template('facturacion/form.html', form=form, title='Editar Factura', factura=factura)

@facturacion_bp.route('/seleccionar-tareas', methods=['GET', 'POST'])
def seleccionar_tareas():
    """Seleccionar tareas para facturar"""
    form = TareaFacturacionForm()
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    tareas_disponibles = []
    if request.method == 'POST' and form.validate_on_submit():
        # Obtener tareas completadas no facturadas del proyecto seleccionado
        tareas_disponibles = Tarea.query.filter_by(
            proyecto_id=form.proyecto_id.data,
            facturada=False
        ).filter(Tarea.estado.in_(['completada'])).all()
        
        if not tareas_disponibles:
            flash('No hay tareas completadas disponibles para facturar en este proyecto.', 'warning')
    
    return render_template('facturacion/seleccionar_tareas.html', 
                         form=form, 
                         tareas_disponibles=tareas_disponibles)

@facturacion_bp.route('/crear-desde-tareas', methods=['POST'])
def crear_desde_tareas():
    """Crear factura desde tareas seleccionadas"""
    tareas_ids = request.form.getlist('tareas_seleccionadas')
    proyecto_id = request.form.get('proyecto_id', type=int)
    tipo_facturacion = request.form.get('tipo_facturacion')
    precio_unitario = request.form.get('precio_unitario', type=float)
    numero_comprobante = request.form.get('numero_comprobante')
    
    if not tareas_ids or not proyecto_id or not tipo_facturacion or not precio_unitario or not numero_comprobante:
        flash('Datos incompletos para crear la factura.', 'error')
        return redirect(url_for('facturacion.seleccionar_tareas'))
    
    # Verificar que el número de comprobante sea único
    if Factura.query.filter_by(numero_comprobante=numero_comprobante).first():
        flash('El número de comprobante ya existe.', 'error')
        return redirect(url_for('facturacion.seleccionar_tareas'))
    
    try:
        # Crear la factura
        factura = Factura(
            numero_comprobante=numero_comprobante,
            fecha_emision=datetime.now().date(),
            fecha_vencimiento=datetime.now().date() + timedelta(days=30),
            proyecto_id=proyecto_id
        )
        db.session.add(factura)
        db.session.flush()  # Para obtener el ID de la factura
        
        # Crear items de factura para cada tarea seleccionada
        for tarea_id in tareas_ids:
            tarea = Tarea.query.get(int(tarea_id))
            if tarea and not tarea.facturada:
                # Calcular cantidad según tipo de facturación
                if tipo_facturacion == 'tiempo':
                    cantidad = tarea.horas_trabajadas or 1
                    descripcion = f"Desarrollo de tarea: {tarea.titulo} ({cantidad} horas)"
                else:  # objetivo
                    cantidad = 1
                    descripcion = f"Tarea completada: {tarea.titulo}"
                
                item = ItemFactura(
                    descripcion=descripcion,
                    tipo_facturacion=tipo_facturacion,
                    cantidad=Decimal(str(cantidad)),
                    precio_unitario=Decimal(str(precio_unitario)),
                    factura_id=factura.id,
                    tarea_id=tarea.id
                )
                item.calcular_total()
                db.session.add(item)
                
                # Marcar tarea como facturada
                tarea.facturada = True
                tarea.numero_comprobante_factura = numero_comprobante
                tarea.estado = 'facturada'
        
        # Calcular totales de la factura
        factura.calcular_totales()
        
        db.session.commit()
        flash('Factura creada exitosamente con las tareas seleccionadas.', 'success')
        return redirect(url_for('facturacion.detalle', id=factura.id))
        
    except Exception as e:
        db.session.rollback()
        flash('Error al crear la factura.', 'error')
        return redirect(url_for('facturacion.seleccionar_tareas'))

@facturacion_bp.route('/calculadora')
def calculadora():
    """Calculadora de precios de facturación"""
    form = CalculadoraFacturacionForm()
    return render_template('facturacion/calculadora.html', form=form)

@facturacion_bp.route('/calcular-precios', methods=['POST'])
def calcular_precios():
    """Calcular precios unitarios"""
    form = CalculadoraFacturacionForm()
    
    if form.validate_on_submit():
        precio_por_hora = None
        precio_por_tarea = None
        
        # Calcular precio por hora
        if form.horas_totales.data and form.precio_total_proyecto.data:
            precio_por_hora = float(form.precio_total_proyecto.data) / float(form.horas_totales.data)
        
        # Calcular precio por tarea
        if form.tareas_totales.data and form.precio_total_proyecto.data:
            precio_por_tarea = float(form.precio_total_proyecto.data) / float(form.tareas_totales.data)
        
        return render_template('facturacion/calculadora.html', 
                             form=form,
                             precio_por_hora=precio_por_hora,
                             precio_por_tarea=precio_por_tarea)
    
    return render_template('facturacion/calculadora.html', form=form)

@facturacion_bp.route('/<int:id>/cambiar-estado', methods=['POST'])
def cambiar_estado(id):
    """Cambiar estado de factura"""
    factura = Factura.query.get_or_404(id)
    nuevo_estado = request.form.get('estado')
    
    if nuevo_estado in ['pendiente', 'pagada', 'vencida', 'cancelada']:
        factura.estado = nuevo_estado
        db.session.commit()
        flash(f'Estado de factura cambiado a {nuevo_estado}.', 'success')
    else:
        flash('Estado inválido.', 'error')
    
    return redirect(url_for('facturacion.detalle', id=factura.id))

@facturacion_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    """Eliminar factura"""
    factura = Factura.query.get_or_404(id)
    # Solo permitir eliminar si la factura está en estado 'pendiente'
    if factura.estado != 'pendiente':
        flash('Solo se pueden eliminar facturas en estado Pendiente.', 'warning')
        return redirect(url_for('facturacion.detalle', id=factura.id))
    
    # Desmarcar tareas como facturadas
    for item in factura.items:
        if item.tarea:
            item.tarea.facturada = False
            item.tarea.numero_comprobante_factura = None
            if item.tarea.estado == 'facturada':
                item.tarea.estado = 'completada'
    
    db.session.delete(factura)
    db.session.commit()
    flash('Factura eliminada exitosamente.', 'success')
    return redirect(url_for('facturacion.index'))

@facturacion_bp.route('/api')
def api_facturas():
    """API para obtener facturas"""
    facturas = Factura.query.all()
    return jsonify([factura.to_dict() for factura in facturas])