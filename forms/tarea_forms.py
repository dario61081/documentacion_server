from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from wtforms.widgets import NumberInput

class TareaForm(FlaskForm):
    titulo = StringField('Título', validators=[DataRequired(), Length(min=2, max=200)])
    descripcion = TextAreaField('Descripción', validators=[Optional(), Length(max=1000)])
    estado = SelectField('Estado', choices=[
        ('pendiente', 'Pendiente'),
        ('en_progreso', 'En Progreso'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('facturada', 'Facturada')
    ], default='pendiente')
    prioridad = SelectField('Prioridad', choices=[
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('critica', 'Crítica')
    ], default='media')
    tipo = SelectField('Tipo', choices=[
        ('tarea', 'Tarea'),
        ('bug', 'Bug'),
        ('mejora', 'Mejora'),
        ('historia', 'Historia de Usuario')
    ], default='tarea')
    asignado_a = StringField('Asignado a', validators=[Optional(), Length(max=100)])
    estimacion_horas = IntegerField('Estimación (horas)', validators=[Optional(), NumberRange(min=0)], 
                                   widget=NumberInput())
    horas_trabajadas = IntegerField('Horas Trabajadas', validators=[Optional(), NumberRange(min=0)], 
                                   widget=NumberInput(), default=0)
    fecha_inicio = DateField('Fecha de Inicio', validators=[Optional()])
    fecha_fin_estimada = DateField('Fecha Fin Estimada', validators=[Optional()])
    fecha_fin_real = DateField('Fecha Fin Real', validators=[Optional()])
    comentarios = TextAreaField('Comentarios', validators=[Optional(), Length(max=1000)])
    proyecto_id = SelectField('Proyecto', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Guardar')