from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateTimeField, IntegerField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from wtforms.widgets import NumberInput

class AgendaForm(FlaskForm):
    titulo = StringField('Título', validators=[DataRequired(), Length(min=2, max=200)])
    descripcion = TextAreaField('Descripción', validators=[Optional(), Length(max=1000)])
    tipo = SelectField('Tipo', choices=[
        ('reunion', 'Reunión'),
        ('hito', 'Hito'),
        ('entrega', 'Entrega'),
        ('revision', 'Revisión')
    ], default='reunion')
    fecha_evento = DateTimeField('Fecha y Hora del Evento', validators=[DataRequired()], 
                                format='%Y-%m-%d %H:%M')
    duracion_minutos = IntegerField('Duración (minutos)', validators=[Optional(), NumberRange(min=1)], 
                                   widget=NumberInput(), default=60)
    ubicacion = StringField('Ubicación', validators=[Optional(), Length(max=200)])
    participantes = TextAreaField('Participantes', validators=[Optional(), Length(max=500)],
                                 description='Separar con comas')
    estado = SelectField('Estado', choices=[
        ('programado', 'Programado'),
        ('en_curso', 'En Curso'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado')
    ], default='programado')
    notas = TextAreaField('Notas', validators=[Optional(), Length(max=1000)])
    recordatorio = BooleanField('Activar Recordatorio', default=True)
    minutos_recordatorio = IntegerField('Recordatorio (minutos antes)', 
                                       validators=[Optional(), NumberRange(min=1)], 
                                       widget=NumberInput(), default=15)
    proyecto_id = SelectField('Proyecto', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Guardar')