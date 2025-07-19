from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, BooleanField, PasswordField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Length, Optional, URL, ValidationError
from wtforms.widgets import PasswordInput
import re

class GitRepositoryForm(FlaskForm):
    nombre = StringField('Nombre del Repositorio', validators=[DataRequired(), Length(min=2, max=100)])
    propietario = StringField('Propietario/Organización', validators=[DataRequired(), Length(min=1, max=100)],
                             description='Nombre del usuario o organización propietaria del repositorio')
    repositorio = StringField('Nombre del Repositorio', validators=[DataRequired(), Length(min=1, max=100)],
                              description='Nombre exacto del repositorio en Git')
    tipo = SelectField('Tipo de Servicio', choices=[
        ('github', 'GitHub'),
        ('gitea', 'Gitea')
    ], validators=[DataRequired()])
    url_base = StringField('URL Base (solo para Gitea)', validators=[Optional(), URL()],
                          description='URL base de la instancia Gitea (ej: https://gitea.ejemplo.com)')
    token_acceso = PasswordField('Token de Acceso', validators=[DataRequired(), Length(min=10)],
                                widget=PasswordInput(hide_value=False),
                                description='Token de API personal para acceder al repositorio')
    proyecto_id = SelectField('Proyecto', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Guardar Repositorio')
    
    def validate_propietario(self, field):
        """Validar formato del propietario"""
        if not re.match(r'^[a-zA-Z0-9\-_.]+$', field.data):
            raise ValidationError('El propietario solo puede contener letras, números, guiones y puntos.')
    
    def validate_repositorio(self, field):
        """Validar formato del repositorio"""
        if not re.match(r'^[a-zA-Z0-9\-_.]+$', field.data):
            raise ValidationError('El nombre del repositorio solo puede contener letras, números, guiones y puntos.')
    
    def validate_url_base(self, field):
        """Validar URL base para Gitea"""
        if self.tipo.data == 'gitea' and not field.data:
            raise ValidationError('La URL base es requerida para repositorios Gitea.')
        if field.data and not field.data.startswith(('http://', 'https://')):
            raise ValidationError('La URL debe comenzar con http:// o https://')

class GitSyncForm(FlaskForm):
    """Formulario para configurar sincronización"""
    sincronizar_automatico = BooleanField('Sincronización Automática',
                                         description='Sincronizar automáticamente los issues cada hora')
    crear_issues_automatico = BooleanField('Crear Issues Automáticamente',
                                          description='Crear issues en Git automáticamente al crear tareas')
    sincronizar_estados = BooleanField('Sincronizar Estados',
                                      description='Mantener sincronizados los estados entre tareas e issues')
    etiquetas_personalizadas = TextAreaField('Etiquetas Personalizadas',
                                            description='Etiquetas adicionales para los issues (una por línea)')
    submit = SubmitField('Guardar Configuración')

class GitTestConnectionForm(FlaskForm):
    """Formulario para probar conexión Git"""
    tipo = HiddenField()
    token_acceso = HiddenField()
    url_base = HiddenField()
    propietario = HiddenField()
    repositorio = HiddenField()
    submit = SubmitField('Probar Conexión')

class GitIssueForm(FlaskForm):
    """Formulario para crear/editar issues"""
    titulo = StringField('Título del Issue', validators=[DataRequired(), Length(min=5, max=200)])
    descripcion = TextAreaField('Descripción', validators=[Optional(), Length(max=2000)])
    etiquetas = StringField('Etiquetas', validators=[Optional()],
                           description='Etiquetas separadas por comas')
    asignado_a = StringField('Asignado a', validators=[Optional(), Length(max=100)],
                            description='Usuario de Git al que asignar el issue')
    estado = SelectField('Estado', choices=[
        ('open', 'Abierto'),
        ('closed', 'Cerrado')
    ], default='open')
    repositorio_id = SelectField('Repositorio', coerce=int, validators=[DataRequired()])
    tarea_id = SelectField('Tarea Relacionada', coerce=int, validators=[Optional()],
                          description='Tarea del sistema a vincular con este issue')
    submit = SubmitField('Guardar Issue')

class GitWebhookForm(FlaskForm):
    """Formulario para configurar webhooks"""
    webhook_url = StringField('URL del Webhook', validators=[Optional(), URL()],
                             description='URL donde Git enviará las notificaciones')
    webhook_secret = PasswordField('Secreto del Webhook', validators=[Optional(), Length(min=8)],
                                  description='Secreto para validar las peticiones del webhook')
    eventos_activos = SelectField('Eventos a Escuchar', choices=[
        ('issues', 'Issues'),
        ('push', 'Push'),
        ('pull_request', 'Pull Requests'),
        ('all', 'Todos los Eventos')
    ], default='issues')
    activo = BooleanField('Webhook Activo', default=True)
    submit = SubmitField('Configurar Webhook')

class GitBulkSyncForm(FlaskForm):
    """Formulario para sincronización masiva"""
    repositorios_seleccionados = StringField('Repositorios', validators=[DataRequired()],
                                           description='IDs de repositorios separados por comas')
    sincronizar_issues = BooleanField('Sincronizar Issues', default=True)
    crear_tareas_faltantes = BooleanField('Crear Tareas para Issues sin Vincular',
                                         description='Crear tareas automáticamente para issues que no estén vinculados')
    proyecto_destino = SelectField('Proyecto Destino', coerce=int, validators=[Optional()],
                                  description='Proyecto donde crear las tareas nuevas')
    submit = SubmitField('Iniciar Sincronización Masiva')

class GitRepositorySearchForm(FlaskForm):
    """Formulario para buscar repositorios"""
    termino_busqueda = StringField('Buscar Repositorios', validators=[Optional(), Length(max=100)],
                                  description='Buscar por nombre, propietario o descripción')
    tipo_filtro = SelectField('Tipo', choices=[
        ('', 'Todos'),
        ('github', 'GitHub'),
        ('gitea', 'Gitea')
    ], default='')
    estado_filtro = SelectField('Estado', choices=[
        ('', 'Todos'),
        ('activo', 'Activos'),
        ('inactivo', 'Inactivos')
    ], default='')
    proyecto_filtro = SelectField('Proyecto', coerce=int, validators=[Optional()])
    submit = SubmitField('Buscar')