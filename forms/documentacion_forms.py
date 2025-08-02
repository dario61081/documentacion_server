from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, IntegerField, HiddenField
from wtforms.validators import DataRequired, Length, Optional
from wtforms.widgets import TextArea
from models import Proyecto, CategoriaDocumento, Tag

class MarkdownTextArea(TextArea):
    """Widget personalizado para editor Markdown"""
    def __call__(self, field, **kwargs):
        kwargs.setdefault('class', 'form-control markdown-editor')
        kwargs.setdefault('rows', 15)
        return super().__call__(field, **kwargs)

class DocumentoForm(FlaskForm):
    titulo = StringField('Título', validators=[DataRequired(), Length(max=200)])
    contenido = TextAreaField('Contenido (Markdown)', 
                             validators=[DataRequired()], 
                             widget=MarkdownTextArea())
    resumen = TextAreaField('Resumen', 
                           validators=[Optional(), Length(max=500)],
                           render_kw={'rows': 3, 'placeholder': 'Breve descripción del documento'})
    estado = SelectField('Estado', 
                        choices=[
                            ('borrador', 'Borrador'),
                            ('publicado', 'Publicado'),
                            ('archivado', 'Archivado')
                        ],
                        default='borrador')
    es_publico = BooleanField('Documento público', 
                             description='Visible para todos los usuarios')
    orden = IntegerField('Orden', 
                        validators=[Optional()], 
                        default=0,
                        description='Número para ordenar documentos (menor = primero)')
    proyecto_id = SelectField('Proyecto', 
                             coerce=lambda x: int(x) if x else None, 
                             validators=[Optional()],
                             description='Proyecto al que pertenece el documento')
    categoria_id = SelectField('Categoría', 
                              coerce=lambda x: int(x) if x else None, 
                              validators=[Optional()],
                              description='Categoría del documento')
    documento_padre_id = SelectField('Documento padre', 
                                    coerce=lambda x: int(x) if x else None, 
                                    validators=[Optional()],
                                    description='Documento padre para crear jerarquía')
    tags = StringField('Tags', 
                      validators=[Optional()],
                      description='Tags separados por comas (ej: tutorial, api, configuración)',
                      render_kw={'data-role': 'tagsinput'})
    comentario_version = TextAreaField('Comentario de versión',
                                      validators=[Optional(), Length(max=500)],
                                      render_kw={'rows': 2, 'placeholder': 'Describe los cambios realizados'})
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Cargar opciones para proyectos
        self.proyecto_id.choices = [('', 'Sin proyecto')] + [
            (p.id, p.nombre) for p in Proyecto.query.filter_by().order_by(Proyecto.nombre).all()
        ]
        
        # Cargar opciones para categorías
        self.categoria_id.choices = [('', 'Sin categoría')] + [
            (c.id, c.get_ruta_completa()) for c in CategoriaDocumento.query.filter_by(activa=True).order_by(CategoriaDocumento.nombre).all()
        ]
        
        # Cargar opciones para documento padre
        self.documento_padre_id.choices = [('', 'Sin documento padre')]

class CategoriaDocumentoForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    descripcion = TextAreaField('Descripción', 
                               validators=[Optional()],
                               render_kw={'rows': 3})
    color = StringField('Color', 
                       validators=[Optional(), Length(max=7)],
                       default='#007bff',
                       render_kw={'type': 'color', 'class': 'form-control form-control-color'})
    icono = StringField('Icono', 
                       validators=[Optional(), Length(max=50)],
                       default='fas fa-folder',
                       description='Clase de icono FontAwesome (ej: fas fa-folder)')
    orden = IntegerField('Orden', 
                        validators=[Optional()], 
                        default=0,
                        description='Número para ordenar categorías (menor = primero)')
    activa = BooleanField('Activa', default=True)
    proyecto_id = SelectField('Proyecto', 
                             coerce=lambda x: int(x) if x else None, 
                             validators=[Optional()],
                             description='Proyecto al que pertenece la categoría')
    categoria_padre_id = SelectField('Categoría padre', 
                                    coerce=lambda x: int(x) if x else None, 
                                    validators=[Optional()],
                                    description='Categoría padre para crear jerarquía')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Cargar opciones para proyectos
        self.proyecto_id.choices = [('', 'Sin proyecto')] + [
            (p.id, p.nombre) for p in Proyecto.query.order_by(Proyecto.nombre).all()
        ]
        
        # Cargar opciones para categoría padre
        self.categoria_padre_id.choices = [('', 'Sin categoría padre')]

class TagForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=50)])
    descripcion = StringField('Descripción', 
                             validators=[Optional(), Length(max=200)])
    color = StringField('Color', 
                       validators=[Optional(), Length(max=7)],
                       default='#6c757d',
                       render_kw={'type': 'color', 'class': 'form-control form-control-color'})

class BusquedaDocumentosForm(FlaskForm):
    q = StringField('Buscar', 
                   validators=[Optional()],
                   render_kw={'placeholder': 'Buscar en título, contenido o tags...'})
    proyecto_id = SelectField('Proyecto', 
                             coerce=lambda x: int(x) if x else None, 
                             validators=[Optional()])
    categoria_id = SelectField('Categoría', 
                              coerce=lambda x: int(x) if x else None, 
                              validators=[Optional()])
    estado = SelectField('Estado', 
                        choices=[
                            ('', 'Todos'),
                            ('borrador', 'Borrador'),
                            ('publicado', 'Publicado'),
                            ('archivado', 'Archivado')
                        ],
                        default='')
    tag = StringField('Tag', validators=[Optional()])
    autor_id = SelectField('Autor', 
                          coerce=lambda x: int(x) if x else None, 
                          validators=[Optional()])
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Cargar opciones para proyectos
        self.proyecto_id.choices = [('', 'Todos los proyectos')] + [
            (p.id, p.nombre) for p in Proyecto.query.order_by(Proyecto.nombre).all()
        ]
        
        # Cargar opciones para categorías
        self.categoria_id.choices = [('', 'Todas las categorías')] + [
            (c.id, c.get_ruta_completa()) for c in CategoriaDocumento.query.filter_by(activa=True).order_by(CategoriaDocumento.nombre).all()
        ]
        
        # Cargar opciones para autores
        from models import Usuario
        self.autor_id.choices = [('', 'Todos los autores')] + [
            (u.id, u.nombre_completo) for u in Usuario.query.filter_by(activo=True).order_by(Usuario.nombre, Usuario.apellido).all()
        ]

class ComentarioDocumentoForm(FlaskForm):
    contenido = TextAreaField('Comentario', 
                             validators=[DataRequired()],
                             render_kw={'rows': 4, 'placeholder': 'Escribe tu comentario...'})
    comentario_padre_id = HiddenField()