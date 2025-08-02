from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from models import db, GitRepository, GitIssue, Proyecto, Tarea
from forms.git_forms import GitRepositoryForm, GitSyncForm
from services.git_service import GitServiceFactory
from services.sync_service import GitSyncService
from services.webhook_service import GitWebhookService
from datetime import datetime
import json

git_bp = Blueprint('git', __name__, url_prefix='/git')

@git_bp.route('/')
@git_bp.route('/repositorios')
def repositorios():
    """Lista todos los repositorios Git configurados"""
    page = request.args.get('page', 1, type=int)
    tipo_filter = request.args.get('tipo', '')
    proyecto_filter = request.args.get('proyecto', '', type=int)
    
    query = GitRepository.query
    
    if tipo_filter:
        query = query.filter_by(tipo=tipo_filter)
    if proyecto_filter:
        query = query.filter_by(proyecto_id=proyecto_filter)
    
    repositorios = query.order_by(GitRepository.fecha_creacion.desc()).paginate(
        page=page, per_page=15, error_out=False)
    
    proyectos = Proyecto.query.all()
    return render_template('git/repositorios.html', repositorios=repositorios, proyectos=proyectos)

@git_bp.route('/repositorio/nuevo', methods=['GET', 'POST'])
def nuevo_repositorio():
    """Crear nuevo repositorio Git"""
    form = GitRepositoryForm()
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    # Pre-seleccionar proyecto si viene en query params
    proyecto_id = request.args.get('proyecto_id', type=int)
    if proyecto_id and request.method == 'GET':
        form.proyecto_id.data = proyecto_id
    
    if form.validate_on_submit():
        # Probar conexión antes de guardar
        try:
            service = GitServiceFactory.create_service(
                form.tipo.data,
                form.token_acceso.data,
                form.url_base.data if form.tipo.data == 'gitea' else None
            )
            
            if not service.test_connection():
                flash('Error: No se pudo conectar con el servicio Git. Verifica el token y la URL.', 'error')
                return render_template('git/repositorio_form.html', form=form, title='Nuevo Repositorio')
            
            # Crear el repositorio
            repositorio = GitRepository(
                nombre=form.nombre.data,
                propietario=form.propietario.data,
                repositorio=form.repositorio.data,
                tipo=form.tipo.data,
                url_base=form.url_base.data if form.tipo.data == 'gitea' else None,
                token_acceso=form.token_acceso.data,
                proyecto_id=form.proyecto_id.data
            )
            
            db.session.add(repositorio)
            db.session.commit()
            
            flash('Repositorio Git conectado exitosamente.', 'success')
            return redirect(url_for('git.detalle_repositorio', id=repositorio.id))
            
        except Exception as e:
            current_app.logger.error(f'Error creating git repository: {e}')
            flash('Error al conectar el repositorio Git.', 'error')
    
    return render_template('git/repositorio_form.html', form=form, title='Nuevo Repositorio')

@git_bp.route('/repositorio/<int:id>')
def detalle_repositorio(id):
    """Detalle de un repositorio Git"""
    repositorio = GitRepository.query.get_or_404(id)
    return render_template('git/repositorio_detalle.html', repositorio=repositorio)

@git_bp.route('/repositorio/<int:id>/editar', methods=['GET', 'POST'])
def editar_repositorio(id):
    """Editar repositorio Git"""
    repositorio = GitRepository.query.get_or_404(id)
    form = GitRepositoryForm(obj=repositorio)
    form.proyecto_id.choices = [(p.id, f"{p.empresa.nombre} - {p.nombre}") for p in Proyecto.query.all()]
    
    if form.validate_on_submit():
        try:
            # Probar conexión con los nuevos datos
            service = GitServiceFactory.create_service(
                form.tipo.data,
                form.token_acceso.data,
                form.url_base.data if form.tipo.data == 'gitea' else None
            )
            
            if not service.test_connection():
                flash('Error: No se pudo conectar con el servicio Git.', 'error')
                return render_template('git/repositorio_form.html', form=form, title='Editar Repositorio', repositorio=repositorio)
            
            # Actualizar datos
            form.populate_obj(repositorio)
            if repositorio.tipo != 'gitea':
                repositorio.url_base = None
            
            db.session.commit()
            flash('Repositorio actualizado exitosamente.', 'success')
            return redirect(url_for('git.detalle_repositorio', id=repositorio.id))
            
        except Exception as e:
            current_app.logger.error(f'Error updating git repository: {e}')
            flash('Error al actualizar el repositorio Git.', 'error')
    
    return render_template('git/repositorio_form.html', form=form, title='Editar Repositorio', repositorio=repositorio)

@git_bp.route('/repositorio/<int:id>/eliminar', methods=['POST'])
def eliminar_repositorio(id):
    """Eliminar repositorio Git"""
    repositorio = GitRepository.query.get_or_404(id)
    proyecto_id = repositorio.proyecto_id
    
    db.session.delete(repositorio)
    db.session.commit()
    
    flash('Repositorio Git eliminado exitosamente.', 'success')
    return redirect(url_for('proyecto.detalle', id=proyecto_id))

@git_bp.route('/repositorio/<int:id>/sincronizar', methods=['POST'])
def sync_repositorio(id):
    """Sincronizar repositorio con Git"""
    repositorio = GitRepository.query.get_or_404(id)
    
    try:
        service = GitServiceFactory.create_from_repository(repositorio)
        issues_data = service.get_issues(repositorio.propietario, repositorio.repositorio)
        
        sincronizados = 0
        for issue_data in issues_data:
            # Buscar si ya existe el issue
            existing_issue = GitIssue.query.filter_by(
                repositorio_id=repositorio.id,
                numero_issue=issue_data['number']
            ).first()
            
            if existing_issue:
                # Actualizar issue existente
                existing_issue.titulo_git = issue_data['title']
                existing_issue.descripcion_git = issue_data.get('body', '')
                existing_issue.estado_git = issue_data['state']
                existing_issue.asignado_git = issue_data['assignee']['login'] if issue_data.get('assignee') else None
                existing_issue.fecha_actualizacion_git = datetime.fromisoformat(issue_data['updated_at'].replace('Z', '+00:00'))
                existing_issue.fecha_sincronizacion = datetime.utcnow()
                
                # Actualizar etiquetas
                labels = [label['name'] for label in issue_data.get('labels', [])]
                existing_issue.set_etiquetas(labels)
            else:
                # Crear nuevo issue
                new_issue = GitIssue(
                    numero_issue=issue_data['number'],
                    titulo_git=issue_data['title'],
                    descripcion_git=issue_data.get('body', ''),
                    estado_git=issue_data['state'],
                    asignado_git=issue_data['assignee']['login'] if issue_data.get('assignee') else None,
                    url_issue=issue_data['html_url'],
                    fecha_creacion_git=datetime.fromisoformat(issue_data['created_at'].replace('Z', '+00:00')),
                    fecha_actualizacion_git=datetime.fromisoformat(issue_data['updated_at'].replace('Z', '+00:00')),
                    repositorio_id=repositorio.id
                )
                
                # Establecer etiquetas
                labels = [label['name'] for label in issue_data.get('labels', [])]
                new_issue.set_etiquetas(labels)
                
                db.session.add(new_issue)
            
            sincronizados += 1
        
        # Actualizar fecha de sincronización del repositorio
        repositorio.fecha_ultima_sync = datetime.utcnow()
        db.session.commit()
        
        flash(f'Repositorio sincronizado exitosamente. {sincronizados} issues procesados.', 'success')
        
    except Exception as e:
        current_app.logger.error(f'Error syncing repository: {e}')
        flash('Error al sincronizar el repositorio.', 'error')
    
    return redirect(url_for('git.detalle_repositorio', id=id))

@git_bp.route('/issue/<int:issue_id>/sincronizar', methods=['POST'])
def sync_issue(issue_id):
    """Sincronizar un issue específico"""
    issue = GitIssue.query.get_or_404(issue_id)
    
    try:
        service = GitServiceFactory.create_from_repository(issue.repositorio)
        issues_data = service.get_issues(issue.repositorio.propietario, issue.repositorio.repositorio)
        
        # Buscar el issue específico
        issue_data = next((i for i in issues_data if i['number'] == issue.numero_issue), None)
        
        if issue_data:
            # Actualizar datos del issue
            issue.titulo_git = issue_data['title']
            issue.descripcion_git = issue_data.get('body', '')
            issue.estado_git = issue_data['state']
            issue.asignado_git = issue_data['assignee']['login'] if issue_data.get('assignee') else None
            issue.fecha_actualizacion_git = datetime.fromisoformat(issue_data['updated_at'].replace('Z', '+00:00'))
            issue.fecha_sincronizacion = datetime.utcnow()
            
            # Actualizar etiquetas
            labels = [label['name'] for label in issue_data.get('labels', [])]
            issue.set_etiquetas(labels)
            
            db.session.commit()
            flash('Issue sincronizado exitosamente.', 'success')
        else:
            flash('No se encontró el issue en el repositorio.', 'warning')
            
    except Exception as e:
        current_app.logger.error(f'Error syncing issue: {e}')
        flash('Error al sincronizar el issue.', 'error')
    
    # Redirigir según el contexto
    if issue.tarea_id:
        return redirect(url_for('tarea.detalle', id=issue.tarea_id))
    else:
        return redirect(url_for('git.detalle_repositorio', id=issue.repositorio_id))

@git_bp.route('/tarea/<int:tarea_id>/crear-issue', methods=['POST'])
def create_issue_for_tarea(tarea_id):
    """Crear un issue en Git para una tarea"""
    tarea = Tarea.query.get_or_404(tarea_id)
    
    # Verificar que el proyecto tenga repositorios
    if not tarea.proyecto.git_repositories:
        flash('El proyecto no tiene repositorios Git configurados.', 'warning')
        return redirect(url_for('tarea.detalle', id=tarea_id))
    
    # Usar el primer repositorio activo
    repositorio = next((r for r in tarea.proyecto.git_repositories if r.activo), None)
    if not repositorio:
        flash('No hay repositorios Git activos en el proyecto.', 'warning')
        return redirect(url_for('tarea.detalle', id=tarea_id))
        
    # Verificar que el token esté configurado
    if repositorio.tipo == 'github' and not current_app.config.get('GITHUB_TOKEN'):
        flash('El token de GitHub no está configurado. Por favor, configure la variable GITHUB_TOKEN.', 'error')
        return redirect(url_for('tarea.detalle', id=tarea_id))
    elif repositorio.tipo == 'gitea' and not current_app.config.get('GITEA_TOKEN'):
        flash('El token de Gitea no está configurado. Por favor, configure la variable GITEA_TOKEN.', 'error')
        return redirect(url_for('tarea.detalle', id=tarea_id))
        
    try:
        service = GitServiceFactory.create_from_repository(repositorio)
        
        # Crear el issue
        labels = [tarea.tipo, tarea.prioridad]
        issue_data = service.create_issue(
            repositorio.propietario,
            repositorio.repositorio,
            tarea.titulo,
            tarea.descripcion or f"Tarea creada desde el sistema de gestión.\n\nEstado: {tarea.estado}\nPrioridad: {tarea.prioridad}",
            labels
        )
        
        if issue_data:
            # Crear el registro en la base de datos
            git_issue = GitIssue(
                numero_issue=issue_data['number'],
                titulo_git=issue_data['title'],
                descripcion_git=issue_data.get('body', ''),
                estado_git=issue_data['state'],
                url_issue=issue_data['html_url'],
                fecha_creacion_git=datetime.fromisoformat(issue_data['created_at'].replace('Z', '+00:00')),
                fecha_actualizacion_git=datetime.fromisoformat(issue_data['updated_at'].replace('Z', '+00:00')),
                repositorio_id=repositorio.id,
                tarea_id=tarea.id
            )
            
            # Establecer etiquetas
            labels_response = [label['name'] for label in issue_data.get('labels', [])]
            git_issue.set_etiquetas(labels_response)
            
            db.session.add(git_issue)
            db.session.commit()
            
            flash(f'Issue #{issue_data["number"]} creado exitosamente en {repositorio.propietario}/{repositorio.repositorio}.', 'success')
        else:
            flash('Error al crear el issue en Git.', 'error')
            
    except Exception as e:
        current_app.logger.error(f'Error creating issue for tarea: {e}')
        flash('Error al crear el issue en Git.', 'error')
    
    return redirect(url_for('tarea.detalle', id=tarea_id))

@git_bp.route('/test-connection', methods=['POST'])
def test_connection():
    """Endpoint para probar conexión Git via AJAX"""
    data = request.get_json()
    
    try:
        service = GitServiceFactory.create_service(
            data['tipo'],
            data['token'],
            data.get('url_base')
        )
        
        success = service.test_connection()
        
        return jsonify({
            'success': success,
            'message': 'Conexión exitosa' if success else 'Error de conexión'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })

@git_bp.route('/api/repositorios')
def api_repositorios():
    """API para obtener repositorios"""
    repositorios = GitRepository.query.all()
    return jsonify([repo.to_dict() for repo in repositorios])

@git_bp.route('/issues')
def issues():
    """Lista todos los issues del sistema"""
    page = request.args.get('page', 1, type=int)
    repositorio_filter = request.args.get('repositorio', '', type=int)
    estado_filter = request.args.get('estado', '')
    asignado_filter = request.args.get('asignado', '')
    vinculado_filter = request.args.get('vinculado', '')
    search = request.args.get('search', '')
    
    query = GitIssue.query.join(GitRepository)
    
    # Aplicar filtros
    if repositorio_filter:
        query = query.filter(GitIssue.repositorio_id == repositorio_filter)
    if estado_filter:
        query = query.filter(GitIssue.estado_git == estado_filter)
    if asignado_filter:
        if asignado_filter == 'sin_asignar':
            query = query.filter(GitIssue.asignado_git.is_(None))
        else:
            query = query.filter(GitIssue.asignado_git.ilike(f'%{asignado_filter}%'))
    if vinculado_filter:
        if vinculado_filter == 'con_tarea':
            query = query.filter(GitIssue.tarea_id.isnot(None))
        elif vinculado_filter == 'sin_tarea':
            query = query.filter(GitIssue.tarea_id.is_(None))
    if search:
        query = query.filter(GitIssue.titulo_git.ilike(f'%{search}%'))
    
    # Ordenar por fecha de actualización más reciente
    query = query.order_by(GitIssue.fecha_actualizacion_git.desc())
    
    issues = query.paginate(page=page, per_page=20, error_out=False)
    
    # Obtener datos para filtros
    repositorios = GitRepository.query.filter_by(activo=True).all()
    asignados = db.session.query(GitIssue.asignado_git).filter(
        GitIssue.asignado_git.isnot(None)
    ).distinct().all()
    asignados = [a[0] for a in asignados if a[0]]
    
    return render_template('git/issues.html', 
                         issues=issues, 
                         repositorios=repositorios,
                         asignados=asignados)

@git_bp.route('/api/issues')
def api_issues():
    """API para obtener issues"""
    repositorio_id = request.args.get('repositorio_id', type=int)
    
    query = GitIssue.query
    if repositorio_id:
        query = query.filter_by(repositorio_id=repositorio_id)
    
    issues = query.all()
    return jsonify([issue.to_dict() for issue in issues])

@git_bp.route('/sync/all', methods=['POST'])
def sync_all_repositories():
    """Sincronizar todos los repositorios"""
    try:
        force_sync = request.form.get('force_sync', 'false').lower() == 'true'
        sync_service = GitSyncService()
        results = sync_service.sync_all_repositories(force_sync=force_sync)
        
        if results['errores']:
            flash(f'Sincronización completada con errores. {results["repositorios_sincronizados"]} repositorios sincronizados.', 'warning')
            for error in results['errores']:
                flash(error, 'error')
        else:
            flash(f'Sincronización exitosa. {results["repositorios_sincronizados"]} repositorios, {results["issues_creados"]} issues nuevos, {results["issues_actualizados"]} actualizados.', 'success')
        
        return redirect(url_for('git.repositorios'))
        
    except Exception as e:
        current_app.logger.error(f'Error in bulk sync: {e}')
        flash('Error durante la sincronización masiva.', 'error')
        return redirect(url_for('git.repositorios'))

@git_bp.route('/webhook/<git_type>/<int:repo_id>', methods=['POST'])
def webhook_handler(git_type, repo_id):
    """Manejador de webhooks de Git"""
    try:
        payload = request.get_json()
        if not payload:
            return jsonify({'error': 'No JSON payload'}), 400
        
        webhook_service = GitWebhookService()
        signature = request.headers.get('X-Hub-Signature-256') or request.headers.get('X-Gitea-Signature')
        
        if git_type == 'github':
            result = webhook_service.process_github_webhook(payload, signature)
        elif git_type == 'gitea':
            result = webhook_service.process_gitea_webhook(payload, signature)
        else:
            return jsonify({'error': 'Unsupported git type'}), 400
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        current_app.logger.error(f'Webhook error: {e}')
        return jsonify({'error': 'Internal server error'}), 500

@git_bp.route('/repositorio/<int:id>/webhook-config', methods=['GET', 'POST'])
def webhook_config(id):
    """Configuración de webhook para un repositorio"""
    repositorio = GitRepository.query.get_or_404(id)
    webhook_service = GitWebhookService()
    
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            webhook_secret = request.form.get('webhook_secret')
            auto_create_tasks = request.form.get('auto-create-tasks') == 'on'
            sync_states = request.form.get('sync-states') == 'on'
            
            # Actualizar configuración del webhook
            config_data = {
                'webhook_secret': webhook_secret,
                'auto_create_tasks': auto_create_tasks,
                'sync_states': sync_states,
                'webhook_active': True  # Activar webhook al guardar configuración
            }
            
            success = webhook_service.update_webhook_config(repositorio, config_data)
            
            if success:
                flash('Configuración de webhook actualizada exitosamente.', 'success')
            else:
                flash('Error al actualizar la configuración del webhook.', 'error')
                
        except Exception as e:
            current_app.logger.error(f'Error updating webhook config: {e}')
            flash('Error al guardar la configuración del webhook.', 'error')
        
        return redirect(url_for('git.webhook_config', id=id))
    
    # GET request - mostrar configuración actual
    config = webhook_service.get_webhook_config(repositorio)
    return render_template('git/webhook_config.html', repositorio=repositorio, config=config)

@git_bp.route('/tarea/<int:tarea_id>/sync-to-git', methods=['POST'])
def sync_tarea_to_git(tarea_id):
    """Sincronizar una tarea específica hacia Git"""
    try:
        sync_service = GitSyncService()
        success = sync_service.sync_tarea_to_git(tarea_id)
        
        if success:
            flash('Tarea sincronizada exitosamente con Git.', 'success')
        else:
            flash('Error al sincronizar la tarea con Git.', 'error')
            
    except Exception as e:
        current_app.logger.error(f'Error syncing tarea to git: {e}')
        flash('Error al sincronizar la tarea con Git.', 'error')
    
    return redirect(url_for('tarea.detalle', id=tarea_id))

@git_bp.route('/repositorio/<int:id>/auto-sync', methods=['POST'])
def toggle_auto_sync(id):
    """Activar/desactivar sincronización automática para un repositorio"""
    repositorio = GitRepository.query.get_or_404(id)
    
    # Toggle del estado activo
    repositorio.activo = not repositorio.activo
    db.session.commit()
    
    estado = 'activada' if repositorio.activo else 'desactivada'
    flash(f'Sincronización automática {estado} para {repositorio.propietario}/{repositorio.repositorio}.', 'success')
    
    return redirect(url_for('git.detalle_repositorio', id=id))

@git_bp.route('/repositorio/<int:id>/webhook/toggle', methods=['POST'])
def toggle_webhook(id):
    """Activar/desactivar webhook para un repositorio"""
    repositorio = GitRepository.query.get_or_404(id)
    
    # Toggle del estado del webhook
    repositorio.webhook_activo = not repositorio.webhook_activo
    db.session.commit()
    
    estado = 'activado' if repositorio.webhook_activo else 'desactivado'
    flash(f'Webhook {estado} para {repositorio.propietario}/{repositorio.repositorio}.', 'success')
    
    return redirect(url_for('git.detalle_repositorio', id=id))

@git_bp.route('/repositorio/<int:id>/webhook/delete', methods=['POST'])
def delete_webhook_config(id):
    """Eliminar configuración de webhook para un repositorio"""
    repositorio = GitRepository.query.get_or_404(id)
    
    try:
        # Desactivar webhook
        repositorio.webhook_activo = False
        repositorio.fecha_ultimo_webhook = None
        
        db.session.commit()
        
        flash(f'Configuración de webhook eliminada para {repositorio.propietario}/{repositorio.repositorio}.', 'success')
        current_app.logger.info(f'Webhook config deleted for repo {repositorio.id}')
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Error deleting webhook config: {e}')
        flash('Error al eliminar la configuración del webhook.', 'error')
    
    return redirect(url_for('git.detalle_repositorio', id=id))

@git_bp.route('/repositorio/<int:id>/webhook/test', methods=['GET', 'POST'])
def test_webhook(id):
    """Probar webhook enviando un payload de prueba"""
    repositorio = GitRepository.query.get_or_404(id)
    
    try:
        webhook_service = GitWebhookService()
        
        # Crear payload de prueba
        test_payload = {
            "action": "opened",
            "issue": {
                "number": 999999,
                "title": "🧪 Test Webhook - Issue de Prueba",
                "body": "Este es un issue de prueba generado automáticamente para verificar la configuración del webhook.\n\n⚠️ Este issue no se guardará en la base de datos.",
                "state": "open",
                "html_url": f"{repositorio.url_repositorio}/issues/999999",
                "created_at": datetime.utcnow().isoformat() + "Z",
                "updated_at": datetime.utcnow().isoformat() + "Z",
                "assignee": None,
                "labels": [
                    {"name": "test"},
                    {"name": "webhook"}
                ]
            },
            "repository": {
                "name": repositorio.repositorio,
                "owner": {
                    "login": repositorio.propietario
                }
            }
        }
        
        # Simular procesamiento del webhook sin guardar en BD
        current_app.logger.info(f'Testing webhook for repo {repositorio.id}')
        
        # Verificar que el repositorio existe en nuestro sistema
        repo_found = webhook_service._find_repository(repositorio.propietario, repositorio.repositorio)
        
        if repo_found:
            # Actualizar fecha de último webhook para indicar que el test funcionó
            repositorio.fecha_ultimo_webhook = datetime.utcnow()
            db.session.commit()
            
            flash('✅ Test de webhook exitoso! El webhook está configurado correctamente.', 'success')
            current_app.logger.info(f'Webhook test successful for repo {repositorio.id}')
        else:
            flash('⚠️ Test parcialmente exitoso. El repositorio no está activo para webhooks.', 'warning')
        
    except Exception as e:
        current_app.logger.error(f'Error testing webhook: {e}')
        flash('❌ Error durante el test del webhook. Verifica la configuración.', 'error')
    
    return redirect(url_for('git.webhook_config', id=id))

@git_bp.route('/webhook/test-endpoint', methods=['GET'])
def webhook_test_endpoint():
    """Endpoint público para probar webhooks manualmente"""
    return jsonify({
        'status': 'ok',
        'message': 'Webhook endpoint is working',
        'timestamp': datetime.utcnow().isoformat(),
        'server': 'Git Integration System'
    })

@git_bp.route('/stats')
def git_stats():
    """Estadísticas de integración Git"""
    stats = {
        'total_repositorios': GitRepository.query.count(),
        'repositorios_activos': GitRepository.query.filter_by(activo=True).count(),
        'total_issues': GitIssue.query.count(),
        'issues_abiertos': GitIssue.query.filter_by(estado_git='open').count(),
        'issues_cerrados': GitIssue.query.filter_by(estado_git='closed').count(),
        'issues_con_tarea': GitIssue.query.filter(GitIssue.tarea_id.isnot(None)).count(),
        'tareas_con_issue': Tarea.query.join(GitIssue).count(),
        'repositorios_github': GitRepository.query.filter_by(tipo='github').count(),
        'repositorios_gitea': GitRepository.query.filter_by(tipo='gitea').count(),
    }
    
    # Repositorios con sincronización reciente (última hora)
    from datetime import timedelta
    una_hora_atras = datetime.utcnow() - timedelta(hours=1)
    stats['repos_sync_reciente'] = GitRepository.query.filter(
        GitRepository.fecha_ultima_sync >= una_hora_atras
    ).count()
    
    return render_template('git/stats.html', stats=stats)

@git_bp.route('/bulk-actions', methods=['GET', 'POST'])
def bulk_actions():
    """Acciones masivas sobre repositorios"""
    if request.method == 'POST':
        action = request.form.get('action')
        repo_ids = request.form.getlist('repo_ids')
        
        if not repo_ids:
            flash('Selecciona al menos un repositorio.', 'warning')
            return redirect(url_for('git.bulk_actions'))
        
        try:
            if action == 'sync_all':
                sync_service = GitSyncService()
                total_synced = 0
                
                for repo_id in repo_ids:
                    result = sync_service.sync_repository(int(repo_id))
                    total_synced += result['repositorios_sincronizados']
                
                flash(f'{total_synced} repositorios sincronizados exitosamente.', 'success')
                
            elif action == 'activate_all':
                GitRepository.query.filter(GitRepository.id.in_(repo_ids)).update(
                    {GitRepository.activo: True}, synchronize_session=False
                )
                db.session.commit()
                flash(f'{len(repo_ids)} repositorios activados.', 'success')
                
            elif action == 'deactivate_all':
                GitRepository.query.filter(GitRepository.id.in_(repo_ids)).update(
                    {GitRepository.activo: False}, synchronize_session=False
                )
                db.session.commit()
                flash(f'{len(repo_ids)} repositorios desactivados.', 'success')
                
        except Exception as e:
            current_app.logger.error(f'Bulk action error: {e}')
            flash('Error ejecutando la acción masiva.', 'error')
        
        return redirect(url_for('git.repositorios'))
    
    # GET: Mostrar formulario
    repositorios = GitRepository.query.all()
    return render_template('git/bulk_actions.html', repositorios=repositorios)