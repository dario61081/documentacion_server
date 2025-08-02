from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, DecimalField, SubmitField, HiddenField, FieldList, FormField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from wtforms.widgets import NumberInput

class ItemFacturaForm(FlaskForm):
    tarea_id = HiddenField('Tarea ID')
    descripcion = StringField('Descripción', validators=[DataRequired(), Length(min=2, max=500)])
    tipo_facturacion = SelectField('Tipo de Facturación', choices=[
        ('tiempo', 'Por Tiempo'),
        ('objetivo', 'Por Objetivo')
    ], validators=[DataRequired()])
    cantidad = DecimalField('Cantidad', validators=[DataRequired(), NumberRange(min=0.01)], places=2)
    precio_unitario = DecimalField('Precio Unitario', validators=[DataRequired(), NumberRange(min=0.01)], places=2)

class FacturaForm(FlaskForm):
    numero_comprobante = StringField('Número de Comprobante', validators=[DataRequired(), Length(min=1, max=50)])
    fecha_emision = DateField('Fecha de Emisión', validators=[DataRequired()])
    fecha_vencimiento = DateField('Fecha de Vencimiento', validators=[Optional()])
    proyecto_id = SelectField('Proyecto', coerce=int, validators=[DataRequired()])
    observaciones = TextAreaField('Observaciones', validators=[Optional(), Length(max=1000)])
    submit = SubmitField('Guardar Factura')

class TareaFacturacionForm(FlaskForm):
    """Formulario para seleccionar tareas a facturar"""
    proyecto_id = SelectField('Proyecto', coerce=int, validators=[DataRequired()])
    tipo_facturacion = SelectField('Tipo de Facturación', choices=[
        ('tiempo', 'Por Tiempo (horas)'),
        ('objetivo', 'Por Objetivo (tareas)')
    ], validators=[DataRequired()])
    precio_unitario = DecimalField('Precio Unitario', validators=[DataRequired(), NumberRange(min=0.01)], places=2)
    submit = SubmitField('Seleccionar Tareas')

class CalculadoraFacturacionForm(FlaskForm):
    """Formulario para calcular precios de facturación"""
    horas_totales = DecimalField('Horas Totales del Proyecto', validators=[Optional(), NumberRange(min=0)], places=2)
    precio_total_proyecto = DecimalField('Precio Total del Proyecto', validators=[Optional(), NumberRange(min=0)], places=2)
    tareas_totales = DecimalField('Número Total de Tareas', validators=[Optional(), NumberRange(min=1)], places=0)
    submit = SubmitField('Calcular')