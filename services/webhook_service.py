import hashlib
import hmac
import json
from datetime import datetime
from typing import Dict, Optional
from flask import current_app, request
from models import db, GitRepository, GitIssue, Tarea
from services.sync_service import GitSyncService

class GitWebhookService:
    """Servicio para manejar webhooks de Git"""
    
    def __init__(self):
        self.sync_service = GitSyncService()
    
    def process_github_webhook(self, payload: Dict, signature: str) -> Dict:
        """Procesa webhook de GitHub"""
        # Verificar firma
        if not self._verify_github_signature(payload, signature):
            return {'success': False, 'error': 'Invalid signature'}
        
        event_type = request.headers.get('X-GitHub-Event')
        
        if event_type == 'issues':
            return self._handle_github_issue_event(payload)
        elif event_type == 'push':
            return self._handle_github_push_event(payload)
        elif event_type == 'pull_request':
            return self._handle_github_pr_event(payload)
        else:
            return {'success': True, 'message': f'Event {event_type} ignored'}
    
    def process_gitea_webhook(self, payload: Dict, signature: str = None) -> Dict:
        """Procesa webhook de Gitea"""
        # Gitea puede usar diferentes métodos de autenticación
        if signature and not self._verify_gitea_signature(payload, signature):
            return {'success': False, 'error': 'Invalid signature'}
        
        event_type = request.headers.get('X-Gitea-Event')
        
        if event_type == 'issues':
            return self._handle_gitea_issue_event(payload)
        elif event_type == 'push':
            return self._handle_gitea_push_event(payload)
        elif event_type == 'pull_request':
            return self._handle_gitea_pr_event(payload)
        else:
            return {'success': True, 'message': f'Event {event_type} ignored'}
    
    def _verify_github_signature(self, payload: Dict, signature: str) -> bool:
        """Verifica la firma de GitHub"""
        if not signature:
            return False
        
        secret = current_app.config.get('GIT_WEBHOOK_SECRET')
        if not secret:
            current_app.logger.warning('No webhook secret configured')
            return True  # Permitir si no hay secreto configurado
        
        # GitHub envía la firma como 'sha256=...'
        if not signature.startswith('sha256='):
            return False
        
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            json.dumps(payload, separators=(',', ':')).encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        received_signature = signature[7:]  # Remover 'sha256='
        
        return hmac.compare_digest(expected_signature, received_signature)
    
    def _verify_gitea_signature(self, payload: Dict, signature: str) -> bool:
        """Verifica la firma de Gitea"""
        # Implementación similar a GitHub pero puede variar según configuración
        return self._verify_github_signature(payload, signature)
    
    def _handle_github_issue_event(self, payload: Dict) -> Dict:
        """Maneja eventos de issues de GitHub"""
        action = payload.get('action')
        issue_data = payload.get('issue', {})
        repo_data = payload.get('repository', {})
        
        # Buscar repositorio en nuestra base de datos
        repo = self._find_repository(repo_data.get('owner', {}).get('login'), repo_data.get('name'))
        if not repo:
            return {'success': False, 'error': 'Repository not found in system'}
        
        if action in ['opened', 'edited', 'closed', 'reopened']:
            return self._sync_issue_from_webhook(repo, issue_data, 'github')
        elif action == 'deleted':
            return self._delete_issue_from_webhook(repo, issue_data)
        
        return {'success': True, 'message': f'Issue action {action} processed'}
    
    def _handle_gitea_issue_event(self, payload: Dict) -> Dict:
        """Maneja eventos de issues de Gitea"""
        action = payload.get('action')
        issue_data = payload.get('issue', {})
        repo_data = payload.get('repository', {})
        
        # Buscar repositorio
        repo = self._find_repository(repo_data.get('owner', {}).get('login'), repo_data.get('name'))
        if not repo:
            return {'success': False, 'error': 'Repository not found in system'}
        
        if action in ['opened', 'edited', 'closed', 'reopened']:
            return self._sync_issue_from_webhook(repo, issue_data, 'gitea')
        elif action == 'deleted':
            return self._delete_issue_from_webhook(repo, issue_data)
        
        return {'success': True, 'message': f'Issue action {action} processed'}
    
    def _handle_github_push_event(self, payload: Dict) -> Dict:
        """Maneja eventos de push de GitHub"""
        repo_data = payload.get('repository', {})
        commits = payload.get('commits', [])
        
        # Buscar repositorio
        repo = self._find_repository(repo_data.get('owner', {}).get('login'), repo_data.get('name'))
        if not repo:
            return {'success': False, 'error': 'Repository not found in system'}
        
        # Buscar referencias a issues en commits
        issue_references = self._extract_issue_references_from_commits(commits)
        
        for issue_ref in issue_references:
            self._process_issue_reference(repo, issue_ref)
        
        return {'success': True, 'message': f'Push event processed, {len(issue_references)} issue references found'}
    
    def _handle_gitea_push_event(self, payload: Dict) -> Dict:
        """Maneja eventos de push de Gitea"""
        return self._handle_github_push_event(payload)  # Similar estructura
    
    def _handle_github_pr_event(self, payload: Dict) -> Dict:
        """Maneja eventos de pull request de GitHub"""
        action = payload.get('action')
        pr_data = payload.get('pull_request', {})
        
        # Por ahora solo registramos el evento
        current_app.logger.info(f'GitHub PR {action}: {pr_data.get("title", "Unknown")}')
        
        return {'success': True, 'message': f'PR action {action} logged'}
    
    def _handle_gitea_pr_event(self, payload: Dict) -> Dict:
        """Maneja eventos de pull request de Gitea"""
        return self._handle_github_pr_event(payload)  # Similar estructura
    
    def _find_repository(self, owner: str, repo_name: str) -> Optional[GitRepository]:
        """Busca un repositorio en la base de datos"""
        return GitRepository.query.filter_by(
            propietario=owner,
            repositorio=repo_name,
            activo=True
        ).first()
    
    def _sync_issue_from_webhook(self, repo: GitRepository, issue_data: Dict, source: str) -> Dict:
        """Sincroniza un issue desde webhook"""
        try:
            # Buscar issue existente
            existing_issue = GitIssue.query.filter_by(
                repositorio_id=repo.id,
                numero_issue=issue_data['number']
            ).first()
            
            if existing_issue:
                # Actualizar issue existente
                self._update_issue_from_webhook_data(existing_issue, issue_data)
                action = 'updated'
            else:
                # Crear nuevo issue
                self._create_issue_from_webhook_data(repo, issue_data)
                action = 'created'
            
            db.session.commit()
            
            return {'success': True, 'message': f'Issue {action} successfully'}
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Error syncing issue from webhook: {e}')
            return {'success': False, 'error': str(e)}
    
    def _update_issue_from_webhook_data(self, git_issue: GitIssue, issue_data: Dict):
        """Actualiza un issue desde datos de webhook"""
        git_issue.titulo_git = issue_data['title']
        git_issue.descripcion_git = issue_data.get('body', '')
        git_issue.estado_git = issue_data['state']
        git_issue.asignado_git = issue_data['assignee']['login'] if issue_data.get('assignee') else None
        git_issue.fecha_actualizacion_git = self._parse_webhook_datetime(issue_data['updated_at'])
        git_issue.fecha_ultima_sync = datetime.utcnow()
        
        # Actualizar etiquetas
        labels = [label['name'] for label in issue_data.get('labels', [])]
        git_issue.set_etiquetas(labels)
        
        # Sincronizar con tarea si existe
        if git_issue.tarea_id:
            self.sync_service._sync_issue_to_tarea(git_issue)
    
    def _create_issue_from_webhook_data(self, repo: GitRepository, issue_data: Dict):
        """Crea un issue desde datos de webhook"""
        git_issue = GitIssue(
            numero_issue=issue_data['number'],
            titulo_git=issue_data['title'],
            descripcion_git=issue_data.get('body', ''),
            estado_git=issue_data['state'],
            asignado_git=issue_data['assignee']['login'] if issue_data.get('assignee') else None,
            url_issue=issue_data['html_url'],
            fecha_creacion_git=self._parse_webhook_datetime(issue_data['created_at']),
            fecha_actualizacion_git=self._parse_webhook_datetime(issue_data['updated_at']),
            repositorio_id=repo.id
        )
        
        # Establecer etiquetas
        labels = [label['name'] for label in issue_data.get('labels', [])]
        git_issue.set_etiquetas(labels)
        
        db.session.add(git_issue)
        
        # Crear tarea automáticamente si está configurado
        if current_app.config.get('GIT_AUTO_CREATE_TASKS', False):
            self.sync_service._create_tarea_from_issue(git_issue, repo.proyecto)
    
    def _delete_issue_from_webhook(self, repo: GitRepository, issue_data: Dict) -> Dict:
        """Elimina un issue desde webhook"""
        try:
            git_issue = GitIssue.query.filter_by(
                repositorio_id=repo.id,
                numero_issue=issue_data['number']
            ).first()
            
            if git_issue:
                # Marcar como eliminado en lugar de eliminar físicamente
                git_issue.estado_git = 'deleted'
                git_issue.fecha_ultima_sync = datetime.utcnow()
                
                # Opcional: actualizar tarea asociada
                if git_issue.tarea_id:
                    tarea = git_issue.tarea
                    tarea.comentarios = (tarea.comentarios or '') + f"\n\nIssue #{git_issue.numero_issue} eliminado en Git."
                
                db.session.commit()
                
                return {'success': True, 'message': 'Issue marked as deleted'}
            else:
                return {'success': False, 'error': 'Issue not found'}
                
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Error deleting issue from webhook: {e}')
            return {'success': False, 'error': str(e)}
    
    def _extract_issue_references_from_commits(self, commits: list) -> list:
        """Extrae referencias a issues de mensajes de commit"""
        import re
        
        issue_references = []
        # Patrones comunes: #123, fixes #123, closes #123, etc.
        patterns = [
            r'#(\d+)',
            r'(?:fix|fixes|fixed|close|closes|closed|resolve|resolves|resolved)\s+#(\d+)',
        ]
        
        for commit in commits:
            message = commit.get('message', '')
            for pattern in patterns:
                matches = re.findall(pattern, message, re.IGNORECASE)
                for match in matches:
                    issue_references.append({
                        'issue_number': int(match),
                        'commit_sha': commit.get('id'),
                        'commit_message': message,
                        'action': 'referenced'
                    })
        
        return issue_references
    
    def _process_issue_reference(self, repo: GitRepository, issue_ref: Dict):
        """Procesa una referencia a issue en commit"""
        git_issue = GitIssue.query.filter_by(
            repositorio_id=repo.id,
            numero_issue=issue_ref['issue_number']
        ).first()
        
        if git_issue and git_issue.tarea_id:
            # Agregar comentario a la tarea
            tarea = git_issue.tarea
            commit_info = f"Commit {issue_ref['commit_sha'][:8]}: {issue_ref['commit_message'][:100]}"
            
            if tarea.comentarios:
                tarea.comentarios += f"\n\n{commit_info}"
            else:
                tarea.comentarios = commit_info
            
            tarea.fecha_actualizacion = datetime.utcnow()
    
    def _parse_webhook_datetime(self, datetime_str: str) -> datetime:
        """Parsea datetime de webhook"""
        return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
    
    def register_webhook_url(self, repo: GitRepository) -> str:
        """Genera URL de webhook para un repositorio"""
        base_url = current_app.config.get('SERVER_NAME') or 'localhost:5000'
        webhook_url = f"https://{base_url}/git/webhook/{repo.tipo}/{repo.id}"
        return webhook_url
    
    def get_webhook_config(self, repo: GitRepository) -> Dict:
        """Obtiene configuración de webhook para un repositorio"""
        webhook_url = self.register_webhook_url(repo)
        
        config = {
            'webhook_url': webhook_url,
            'url': webhook_url,
            'content_type': 'application/json',
            'webhook_secret': current_app.config.get('GIT_WEBHOOK_SECRET'),
            'secret': current_app.config.get('GIT_WEBHOOK_SECRET'),
            'events': ['issues', 'push', 'pull_request'],
            'webhook_active': getattr(repo, 'webhook_activo', False),
            'auto_create_tasks': current_app.config.get('GIT_AUTO_CREATE_TASKS', False),
            'sync_states': current_app.config.get('GIT_SYNC_STATES', True),
            'last_webhook_received': getattr(repo, 'fecha_ultimo_webhook', None)
        }
        
        if repo.tipo == 'github':
            config['insecure_ssl'] = '0'  # GitHub específico
        
        return config
    
    def update_webhook_config(self, repo: GitRepository, config_data: Dict) -> bool:
        """Actualiza la configuración de webhook para un repositorio"""
        try:
            # Actualizar configuración en el repositorio
            if hasattr(repo, 'webhook_activo'):
                repo.webhook_activo = config_data.get('webhook_active', True)
            
            # Actualizar configuración global si se proporciona
            if 'webhook_secret' in config_data and config_data['webhook_secret']:
                # Nota: En un entorno real, esto debería guardarse de forma más segura
                current_app.config['GIT_WEBHOOK_SECRET'] = config_data['webhook_secret']
            
            if 'auto_create_tasks' in config_data:
                current_app.config['GIT_AUTO_CREATE_TASKS'] = config_data['auto_create_tasks']
            
            if 'sync_states' in config_data:
                current_app.config['GIT_SYNC_STATES'] = config_data['sync_states']
            
            # Guardar cambios en la base de datos
            db.session.commit()
            
            current_app.logger.info(f'Webhook config updated for repo {repo.id}')
            return True
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Error updating webhook config: {e}')
            return False