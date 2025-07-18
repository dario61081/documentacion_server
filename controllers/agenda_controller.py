from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Agenda, Proyecto
from forms.agenda_forms import AgendaForm
from datetime import datetime, timedelta

agenda_bp = Blueprint('agenda', __name__, url_prefix='/agenda')

@agenda_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    estado_filter = request.args.get('estado', '')
    proyecto_filter = request.args.get('proyecto', '', type=int)
    tipo_filter = request.args.get('tipo', '')
    
    query = Agenda.query
    
    if estado_filter:
        query = query.filter_by(estado=estado_filter)
    if proyecto_filter:
        query = query.filter_by(proyecto_id=proyecto_filter)
    if tipo_filter:
        query = query.filter_by(tipo=tipo_filter)
    
    eventos = query.order_by(Agenda.fecha_evento.desc()).paginate(
        page=page, per_page=15, error_out=False)
    
    proyectos = Proyecto.query.all()
    return render_template('agenda/index.html', eventos=eventos, proyectos=proyectos)

@agenda_bp.route('/calendario')
def calendario():
    # Vista de calendario mensual
    mes = request.args.get('mes', datetime.now().month, type=int)
    año = request.args.get('año', datetime.now().year, type=int)
    
    inicio_mes = datetime(año, mes, 1)
    if mes == 12:
        fin_mes = datetime(año + 1, 1, 1) - timedelta(days=1)
    else:
        fin_mes = datetime(año, mes + 1, 1) - timedelta(days=1)
    
    eventos = Agenda.query.filter(
        Agenda.fecha_evento >= inicio_mes,
        Agenda.fecha_evento <= fin_mes
    ).order_by(Agenda.fecha_evento).all()
    
    return render_template('agenda/calendario.html', eventos=eventos, mes=mes, año=año)

@agenda_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    form = AgendaForm()
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        evento = Agenda(
            titulo=form.titulo.data,
            descripcion=form.descripcion.data,
            tipo=form.tipo.data,
            fecha_evento=form.fecha_evento.data,
            duracion_minutos=form.duracion_minutos.data,
            ubicacion=form.ubicacion.data,
            participantes=form.participantes.data,
            estado=form.estado.data,
            notas=form.notas.data,
            recordatorio=form.recordatorio.data,
            minutos_recordatorio=form.minutos_recordatorio.data,
            proyecto_id=form.proyecto_id.data
        )
        db.session.add(evento)
        db.session.commit()
        flash('Evento creado exitosamente.', 'success')
        return redirect(url_for('agenda.index'))
    return render_template('agenda/form.html', form=form, title='Nuevo Evento')

@agenda_bp.route('/<int:id>')
def detalle(id):
    evento = Agenda.query.get_or_404(id)
    return render_template('agenda/detalle.html', evento=evento)

@agenda_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    evento = Agenda.query.get_or_404(id)
    form = AgendaForm(obj=evento)
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        form.populate_obj(evento)
        db.session.commit()
        flash('Evento actualizado exitosamente.', 'success')
        return redirect(url_for('agenda.detalle', id=evento.id))
    return render_template('agenda/form.html', form=form, title='Editar Evento', evento=evento)

@agenda_bp.route('/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    evento = Agenda.query.get_or_404(id)
    db.session.delete(evento)
    db.session.commit()
    flash('Evento eliminado exitosamente.', 'success')
    return redirect(url_for('agenda.index'))

@agenda_bp.route('/api')
def api_eventos():
    eventos = Agenda.query.all()
    return jsonify([evento.to_dict() for evento in eventos])

@agenda_bp.route('/proximos')
def proximos_eventos():
    ahora = datetime.now()
    proximos = Agenda.query.filter(
        Agenda.fecha_evento >= ahora,
        Agenda.estado == 'programado'
    ).order_by(Agenda.fecha_evento).limit(10).all()
    return render_template('agenda/proximos.html', eventos=proximos)