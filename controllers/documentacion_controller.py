from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user
from sqlalchemy import or_, and_, desc
from models import db, Documento, CategoriaDocumento, Tag, VersionDocumento, ComentarioDocumento, Proyecto, Usuario
from forms.documentacion_forms import (
    DocumentoForm, CategoriaDocumentoForm, TagForm, 
    BusquedaDocumentosForm, ComentarioDocumentoForm
)
import re

documentacion_bp = Blueprint('documentacion', __name__, url_prefix='/documentacion')

@documentacion_bp.route('/')
@login_required
def index():
    """Página principal de documentación con búsqueda y filtros"""
    form = BusquedaDocumentosForm()
    page = request.args.get('page', 1, type=int)
    
    # Construir query base
    query = Documento.query
    
    # Aplicar filtros de búsqueda
    if request.args.get('q'):
        search_term = f"%{request.args.get('q')}%"
        query = query.filter(
            or_(
                Documento.titulo.ilike(search_term),
                Documento.contenido.ilike(search_term),
                Documento.resumen.ilike(search_term)
            )
        )
        form.q.data = request.args.get('q')
    
    proyecto_id = request.args.get('proyecto_id', type=int)
    if proyecto_id:
        query = query.filter_by(proyecto_id=proyecto_id)
        form.proyecto_id.data = proyecto_id
    
    categoria_id = request.args.get('categoria_id', type=int)
    if categoria_id:
        query = query.filter_by(categoria_id=categoria_id)
        form.categoria_id.data = categoria_id
    
    if request.args.get('estado'):
        query = query.filter_by(estado=request.args.get('estado'))
        form.estado.data = request.args.get('estado')
    
    if request.args.get('tag'):
        query = query.join(Documento.tags).filter(Tag.nombre.ilike(f"%{request.args.get('tag')}%"))
        form.tag.data = request.args.get('tag')
    
    autor_id = request.args.get('autor_id', type=int)
    if autor_id:
        query = query.filter_by(autor_id=autor_id)
        form.autor_id.data = autor_id
    
    # Filtrar por permisos (solo documentos públicos o del usuario)
    if not current_user.has_permission('documentacion.view_all'):
        query = query.filter(
            or_(
                Documento.es_publico == True,
                Documento.autor_id == current_user.id
            )
        )
    
    # Ordenar y paginar
    documentos = query.order_by(desc(Documento.fecha_actualizacion)).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Obtener estadísticas
    stats = {
        'total_documentos': Documento.query.count(),
        'documentos_publicados': Documento.query.filter_by(estado='publicado').count(),
        'mis_documentos': Documento.query.filter_by(autor_id=current_user.id).count(),
        'total_categorias': CategoriaDocumento.query.filter_by(activa=True).count()
    }
    
    # Obtener categorías para el sidebar
    categorias = CategoriaDocumento.query.filter_by(activa=True, categoria_padre_id=None).order_by(CategoriaDocumento.orden, CategoriaDocumento.nombre).all()
    
    # Tags más utilizados
    tags_populares = db.session.query(Tag).join(Tag.documentos).group_by(Tag.id).order_by(db.func.count(Documento.id).desc()).limit(10).all()
    
    return render_template('documentacion/index.html', 
                         documentos=documentos, 
                         form=form, 
                         stats=stats,
                         categorias=categorias,
                         tags_populares=tags_populares)

@documentacion_bp.route('/<int:id>')
@login_required
def ver_documento(id):
    """Ver un documento específico"""
    documento = Documento.query.get_or_404(id)
    
    # Verificar permisos
    if not documento.es_publico and documento.autor_id != current_user.id and not current_user.has_permission('documentacion.view_all'):
        abort(403)
    
    # Renderizar markdown si no está renderizado
    if not documento.contenido_html:
        documento.renderizar_markdown()
        db.session.commit()
    
    # Formulario para comentarios
    comentario_form = ComentarioDocumentoForm()
    
    return render_template('documentacion/ver_documento.html', 
                         documento=documento,
                         comentario_form=comentario_form)

@documentacion_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_documento():
    """Crear un nuevo documento"""
    if not current_user.has_permission('documentacion.create'):
        abort(403)
    
    form = DocumentoForm()
    
    # Cargar documentos disponibles como padre (excluyendo el actual)
    form.documento_padre_id.choices = [('', 'Sin documento padre')] + [
        (d.id, d.get_ruta_completa()) for d in Documento.query.filter_by().order_by(Documento.titulo).all()
    ]
    
    if form.validate_on_submit():
        documento = Documento(
            titulo=form.titulo.data,
            contenido=form.contenido.data,
            resumen=form.resumen.data,
            estado=form.estado.data,
            es_publico=form.es_publico.data,
            orden=form.orden.data or 0,
            proyecto_id=form.proyecto_id.data or None,
            categoria_id=form.categoria_id.data or None,
            documento_padre_id=form.documento_padre_id.data or None,
            autor_id=current_user.id
        )
        
        # Renderizar markdown
        documento.renderizar_markdown()
        
        db.session.add(documento)
        db.session.flush()  # Para obtener el ID
        
        # Procesar tags
        if form.tags.data:
            procesar_tags(documento, form.tags.data)
        
        # Crear primera versión
        if form.comentario_version.data:
            documento.crear_version(current_user.id, form.comentario_version.data)
        
        db.session.commit()
        flash('Documento creado exitosamente.', 'success')
        return redirect(url_for('documentacion.ver_documento', id=documento.id))
    
    return render_template('documentacion/form_documento.html', 
                         form=form, 
                         title='Nuevo Documento')

@documentacion_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar_documento(id):
    """Editar un documento existente"""
    documento = Documento.query.get_or_404(id)
    
    # Verificar permisos
    if documento.autor_id != current_user.id and not current_user.has_permission('documentacion.edit_all'):
        abort(403)
    
    form = DocumentoForm(obj=documento)
    
    # Cargar documentos disponibles como padre (excluyendo el actual y sus descendientes)
    documentos_excluidos = [documento.id] + [d.id for d in get_descendientes(documento)]
    form.documento_padre_id.choices = [('', 'Sin documento padre')] + [
        (d.id, d.get_ruta_completa()) for d in Documento.query.filter(~Documento.id.in_(documentos_excluidos)).order_by(Documento.titulo).all()
    ]
    
    # Cargar tags actuales
    form.tags.data = ', '.join([tag.nombre for tag in documento.tags])
    
    if form.validate_on_submit():
        # Crear versión antes de modificar
        if form.comentario_version.data or documento.contenido != form.contenido.data:
            documento.crear_version(current_user.id, form.comentario_version.data or 'Actualización')
        
        # Actualizar documento manualmente (evitar populate_obj para tags)
        documento.titulo = form.titulo.data
        documento.contenido = form.contenido.data
        documento.resumen = form.resumen.data
        documento.estado = form.estado.data
        documento.es_publico = form.es_publico.data
        documento.orden = form.orden.data or 0
        documento.proyecto_id = form.proyecto_id.data or None
        documento.categoria_id = form.categoria_id.data or None
        documento.documento_padre_id = form.documento_padre_id.data or None
        
        # Renderizar markdown
        documento.renderizar_markdown()
        
        # Procesar tags
        documento.tags.clear()
        if form.tags.data:
            procesar_tags(documento, form.tags.data)
        
        db.session.commit()
        flash('Documento actualizado exitosamente.', 'success')
        return redirect(url_for('documentacion.ver_documento', id=documento.id))
    
    return render_template('documentacion/form_documento.html', 
                         form=form, 
                         title='Editar Documento',
                         documento=documento)

@documentacion_bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar_documento(id):
    """Eliminar un documento"""
    documento = Documento.query.get_or_404(id)
    
    # Verificar permisos
    if documento.autor_id != current_user.id and not current_user.has_permission('documentacion.delete_all'):
        abort(403)
    
    try:
        db.session.delete(documento)
        db.session.commit()
        flash('Documento eliminado exitosamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar el documento.', 'error')
    
    return redirect(url_for('documentacion.index'))

@documentacion_bp.route('/<int:id>/versiones')
@login_required
def versiones_documento(id):
    """Ver historial de versiones de un documento"""
    documento = Documento.query.get_or_404(id)
    
    # Verificar permisos
    if not documento.es_publico and documento.autor_id != current_user.id and not current_user.has_permission('documentacion.view_all'):
        abort(403)
    
    return render_template('documentacion/versiones.html', documento=documento)

@documentacion_bp.route('/<int:id>/comentario', methods=['POST'])
@login_required
def agregar_comentario(id):
    """Agregar comentario a un documento"""
    documento = Documento.query.get_or_404(id)
    form = ComentarioDocumentoForm()
    
    if form.validate_on_submit():
        comentario = ComentarioDocumento(
            contenido=form.contenido.data,
            documento_id=documento.id,
            usuario_id=current_user.id,
            comentario_padre_id=form.comentario_padre_id.data or None
        )
        db.session.add(comentario)
        db.session.commit()
        flash('Comentario agregado exitosamente.', 'success')
    
    return redirect(url_for('documentacion.ver_documento', id=id))

# Rutas para categorías
@documentacion_bp.route('/categorias')
@login_required
def categorias():
    """Gestión de categorías"""
    if not current_user.has_permission('documentacion.manage_categories'):
        abort(403)
    
    categorias = CategoriaDocumento.query.order_by(CategoriaDocumento.orden, CategoriaDocumento.nombre).all()
    return render_template('documentacion/categorias.html', categorias=categorias)

@documentacion_bp.route('/categoria/nueva', methods=['GET', 'POST'])
@login_required
def nueva_categoria():
    """Crear nueva categoría"""
    if not current_user.has_permission('documentacion.manage_categories'):
        abort(403)
    
    form = CategoriaDocumentoForm()
    
    # Cargar categorías disponibles como padre
    form.categoria_padre_id.choices = [('', 'Sin categoría padre')] + [
        (c.id, c.get_ruta_completa()) for c in CategoriaDocumento.query.filter_by(activa=True).order_by(CategoriaDocumento.nombre).all()
    ]
    
    if form.validate_on_submit():
        categoria = CategoriaDocumento(
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            color=form.color.data,
            icono=form.icono.data,
            orden=form.orden.data or 0,
            activa=form.activa.data,
            proyecto_id=form.proyecto_id.data or None,
            categoria_padre_id=form.categoria_padre_id.data or None
        )
        db.session.add(categoria)
        db.session.commit()
        flash('Categoría creada exitosamente.', 'success')
        return redirect(url_for('documentacion.categorias'))
    
    return render_template('documentacion/form_categoria.html', 
                         form=form, 
                         title='Nueva Categoría')

# Rutas para tags
@documentacion_bp.route('/tags')
@login_required
def tags():
    """Gestión de tags"""
    tags = Tag.query.order_by(Tag.nombre).all()
    return render_template('documentacion/tags.html', tags=tags)

@documentacion_bp.route('/tag/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_tag():
    """Crear nuevo tag"""
    form = TagForm()
    
    if form.validate_on_submit():
        tag = Tag(
            nombre=form.nombre.data.lower().strip(),
            descripcion=form.descripcion.data,
            color=form.color.data
        )
        db.session.add(tag)
        db.session.commit()
        flash('Tag creado exitosamente.', 'success')
        return redirect(url_for('documentacion.tags'))
    
    return render_template('documentacion/form_tag.html', 
                         form=form, 
                         title='Nuevo Tag')

# API endpoints
@documentacion_bp.route('/api/buscar')
@login_required
def api_buscar():
    """API para búsqueda de documentos"""
    q = request.args.get('q', '')
    if len(q) < 2:
        return jsonify([])
    
    query = Documento.query.filter(
        or_(
            Documento.titulo.ilike(f"%{q}%"),
            Documento.resumen.ilike(f"%{q}%")
        )
    )
    
    # Filtrar por permisos
    if not current_user.has_permission('documentacion.view_all'):
        query = query.filter(
            or_(
                Documento.es_publico == True,
                Documento.autor_id == current_user.id
            )
        )
    
    documentos = query.limit(10).all()
    return jsonify([{
        'id': d.id,
        'titulo': d.titulo,
        'resumen': d.resumen,
        'url': url_for('documentacion.ver_documento', id=d.id)
    } for d in documentos])

@documentacion_bp.route('/api/tags/autocompletar')
@login_required
def api_tags_autocompletar():
    """API para autocompletar tags"""
    q = request.args.get('q', '')
    if len(q) < 1:
        return jsonify([])
    
    tags = Tag.query.filter(Tag.nombre.ilike(f"%{q}%")).limit(10).all()
    return jsonify([tag.nombre for tag in tags])

# Funciones auxiliares
def procesar_tags(documento, tags_string):
    """Procesa la cadena de tags y los asocia al documento"""
    tag_nombres = [tag.strip().lower() for tag in tags_string.split(',') if tag.strip()]
    
    for tag_nombre in tag_nombres:
        # Buscar o crear tag
        tag = Tag.query.filter_by(nombre=tag_nombre).first()
        if not tag:
            tag = Tag(nombre=tag_nombre)
            db.session.add(tag)
        
        if tag not in documento.tags:
            documento.tags.append(tag)

def get_descendientes(documento):
    """Obtiene todos los documentos descendientes de un documento"""
    descendientes = []
    for subdoc in documento.subdocumentos:
        descendientes.append(subdoc)
        descendientes.extend(get_descendientes(subdoc))
    return descendientes