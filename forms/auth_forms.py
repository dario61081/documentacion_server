from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectMultipleField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional
from wtforms.widgets import CheckboxInput, ListWidget
from models import Usuario, Rol

class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember_me = BooleanField('Recordarme')
    submit = SubmitField('Iniciar Sesión')

class RegistroForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=100)])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirmar Contraseña', 
                             validators=[DataRequired(), EqualTo('password', message='Las contraseñas deben coincidir')])
    submit = SubmitField('Registrar')
    
    def validate_username(self, username):
        usuario = Usuario.query.filter_by(username=username.data).first()
        if usuario:
            raise ValidationError('El nombre de usuario ya está en uso.')
    
    def validate_email(self, email):
        usuario = Usuario.query.filter_by(email=email.data).first()
        if usuario:
            raise ValidationError('El email ya está registrado.')

class CambiarPasswordForm(FlaskForm):
    password_actual = PasswordField('Contraseña Actual', validators=[DataRequired()])
    password_nueva = PasswordField('Nueva Contraseña', validators=[DataRequired(), Length(min=6)])
    password_nueva2 = PasswordField('Confirmar Nueva Contraseña',
                                   validators=[DataRequired(), EqualTo('password_nueva', message='Las contraseñas deben coincidir')])
    submit = SubmitField('Cambiar Contraseña')

class EditarPerfilForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    avatar = FileField('Avatar', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Solo se permiten imágenes (JPG, PNG, GIF)')
    ])
    eliminar_avatar = BooleanField('Eliminar avatar actual')
    submit = SubmitField('Actualizar Perfil')
    
    def __init__(self, usuario_original=None, *args, **kwargs):
        super(EditarPerfilForm, self).__init__(*args, **kwargs)
        self.usuario_original = usuario_original
    
    def validate_email(self, email):
        if self.usuario_original and email.data != self.usuario_original.email:
            usuario = Usuario.query.filter_by(email=email.data).first()
            if usuario:
                raise ValidationError('El email ya está registrado.')

class MultiCheckboxField(SelectMultipleField):
    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()

class UsuarioForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=100)])
    activo = BooleanField('Usuario Activo', default=True)
    roles = MultiCheckboxField('Roles', coerce=int)
    submit = SubmitField('Guardar')
    
    def __init__(self, usuario_original=None, *args, **kwargs):
        super(UsuarioForm, self).__init__(*args, **kwargs)
        self.roles.choices = [(r.id, r.nombre) for r in Rol.query.filter_by(activo=True).all()]
        self.usuario_original = usuario_original
    
    def validate_username(self, username):
        if self.usuario_original is None or username.data != self.usuario_original.username:
            usuario = Usuario.query.filter_by(username=username.data).first()
            if usuario:
                raise ValidationError('El nombre de usuario ya está en uso.')
    
    def validate_email(self, email):
        if self.usuario_original is None or email.data != self.usuario_original.email:
            usuario = Usuario.query.filter_by(email=email.data).first()
            if usuario:
                raise ValidationError('El email ya está registrado.')

class RolForm(FlaskForm):
    nombre = StringField('Nombre del Rol', validators=[DataRequired(), Length(min=2, max=50)])
    descripcion = TextAreaField('Descripción', validators=[Length(max=200)])
    activo = BooleanField('Rol Activo', default=True)
    permisos = MultiCheckboxField('Permisos', coerce=int)
    submit = SubmitField('Guardar')
    
    def __init__(self, rol_original=None, *args, **kwargs):
        super(RolForm, self).__init__(*args, **kwargs)
        from models import Permiso
        self.permisos.choices = [(p.id, f"{p.modulo}.{p.accion} - {p.descripcion}") 
                                for p in Permiso.query.all()]
        self.rol_original = rol_original
    
    def validate_nombre(self, nombre):
        if self.rol_original is None or nombre.data != self.rol_original.nombre:
            rol = Rol.query.filter_by(nombre=nombre.data).first()
            if rol:
                raise ValidationError('El nombre del rol ya está en uso.')