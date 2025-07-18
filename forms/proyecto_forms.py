from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, DecimalField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from wtforms.widgets import NumberInput

class ProyectoForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    descripcion = TextAreaField('Descripción', validators=[Optional(), Length(max=1000)])
    estado = SelectField('Estado', choices=[
        ('planificacion', 'Planificación'),
        ('en_progreso', 'En Progreso'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado')
    ], default='planificacion')
    prioridad = SelectField('Prioridad', choices=[
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('critica', 'Crítica')
    ], default='media')
    fecha_inicio = DateField('Fecha de Inicio', validators=[Optional()])
    fecha_fin_estimada = DateField('Fecha Fin Estimada', validators=[Optional()])
    fecha_fin_real = DateField('Fecha Fin Real', validators=[Optional()])
    presupuesto = DecimalField('Presupuesto', validators=[Optional(), NumberRange(min=0)], places=2)
    progreso = IntegerField('Progreso (%)', validators=[Optional(), NumberRange(min=0, max=100)], 
                           widget=NumberInput(), default=0)
    empresa_id = SelectField('Empresa', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Guardar')