from datetime import datetime, timedelta
from typing import List, Dict, Optional
from flask import current_app
from models import db, GitRepository, GitIssue, Tarea, Proyecto
from services.git_service import GitServiceFactory
import json

class GitSyncService:
    """Servicio para sincronización automática entre Git y el sistema"""
    
    def __init__(self):
        self.sync_results = {
            'repositorios_sincronizados': 0,
            'issues_creados': 0,
            'issues_actualizados': 0,
            'tareas_creadas': 0,
            'tareas_actualizadas': 0,
            'errores': []
        }
    
    def sync_all_repositories(self, force_sync: bool = False) -> Dict:
        """Sincroniza todos los repositorios activos"""
        self.sync_results = {
            'repositorios_sincronizados': 0,
            'issues_creados': 0,
            'issues_actualizados': 0,
            'tareas_creadas': 0,
            'tareas_actualizadas': 0,
            'errores': []
        }
        
        # Obtener repositorios que necesitan sincronización
        repositorios = self._get_repositories_to_sync(force_sync)
        
        for repo in repositorios:
            try:
                self._sync_repository(repo)
                self.sync_results['repositorios_sincronizados'] += 1
            except Exception as e:
                error_msg = f"Error sincronizando {repo.propietario}/{repo.repositorio}: {str(e)}"
                current_app.logger.error(error_msg)
                self.sync_results['errores'].append(error_msg)
        
        return self.sync_results
    
    def sync_repository(self, repository_id: int) -> Dict:
        """Sincroniza un repositorio específico"""
        self.sync_results = {
            'repositorios_sincronizados': 0,
            'issues_creados': 0,
            'issues_actualizados': 0,
            'tareas_creadas': 0,
            'tareas_actualizadas': 0,
            'errores': []
        }
        
        repo = GitRepository.query.get(repository_id)
        if not repo:
            self.sync_results['errores'].append(f"Repositorio {repository_id} no encontrado")
            return self.sync_results
        
        try:
            self._sync_repository(repo)
            self.sync_results['repositorios_sincronizados'] = 1
        except Exception as e:
            error_msg = f"Error sincronizando {repo.propietario}/{repo.repositorio}: {str(e)}"
            current_app.logger.error(error_msg)
            self.sync_results['errores'].append(error_msg)
        
        return self.sync_results
    
    def _get_repositories_to_sync(self, force_sync: bool = False) -> List[GitRepository]:
        """Obtiene repositorios que necesitan sincronización"""
        if force_sync:
            return GitRepository.query.filter_by(activo=True).all()
        
        # Sincronizar repositorios que no se han sincronizado en la última hora
        una_hora_atras = datetime.utcnow() - timedelta(hours=1)
        return GitRepository.query.filter(
            GitRepository.activo == True,
            db.or_(
                GitRepository.ultima_sincronizacion.is_(None),
                GitRepository.ultima_sincronizacion < una_hora_atras
            )
        ).all()
    
    def _sync_repository(self, repo: GitRepository):
        """Sincroniza un repositorio específico"""
        service = GitServiceFactory.create_from_repository(repo)
        
        # Obtener issues del repositorio
        issues_data = service.get_issues(repo.propietario, repo.repositorio, state='all')
        
        for issue_data in issues_data:
            self._sync_issue(repo, issue_data)
        
        # Actualizar fecha de sincronización
        repo.ultima_sincronizacion = datetime.utcnow()
        db.session.commit()
    
    def _sync_issue(self, repo: GitRepository, issue_data: Dict):
        """Sincroniza un issue específico"""
        # Buscar issue existente
        existing_issue = GitIssue.query.filter_by(
            repositorio_id=repo.id,
            numero_issue=issue_data['number']
        ).first()
        
        if existing_issue:
            self._update_existing_issue(existing_issue, issue_data)
        else:
            self._create_new_issue(repo, issue_data)
    
    def _update_existing_issue(self, git_issue: GitIssue, issue_data: Dict):
        """Actualiza un issue existente"""
        # Actualizar datos del issue
        git_issue.titulo_git = issue_data['title']
        git_issue.descripcion_git = issue_data.get('body', '')
        git_issue.estado_git = issue_data['state']
        git_issue.asignado_git = issue_data['assignee']['login'] if issue_data.get('assignee') else None
        git_issue.fecha_actualizacion_git = self._parse_datetime(issue_data['updated_at'])
        git_issue.fecha_sincronizacion = datetime.utcnow()
        
        # Actualizar etiquetas
        labels = [label['name'] for label in issue_data.get('labels', [])]
        git_issue.set_etiquetas(labels)
        
        # Sincronizar con tarea si existe
        if git_issue.tarea_id:
            self._sync_issue_to_tarea(git_issue)
        
        self.sync_results['issues_actualizados'] += 1
    
    def _create_new_issue(self, repo: GitRepository, issue_data: Dict):
        """Crea un nuevo issue"""
        git_issue = GitIssue(
            numero_issue=issue_data['number'],
            titulo_git=issue_data['title'],
            descripcion_git=issue_data.get('body', ''),
            estado_git=issue_data['state'],
            asignado_git=issue_data['assignee']['login'] if issue_data.get('assignee') else None,
            url_issue=issue_data['html_url'],
            fecha_creacion_git=self._parse_datetime(issue_data['created_at']),
            fecha_actualizacion_git=self._parse_datetime(issue_data['updated_at']),
            repositorio_id=repo.id
        )
        
        # Establecer etiquetas
        labels = [label['name'] for label in issue_data.get('labels', [])]
        git_issue.set_etiquetas(labels)
        
        db.session.add(git_issue)
        
        # Crear tarea automáticamente si está configurado
        if current_app.config.get('GIT_AUTO_CREATE_TASKS', False):
            self._create_tarea_from_issue(git_issue, repo.proyecto)
        
        self.sync_results['issues_creados'] += 1
    
    def _sync_issue_to_tarea(self, git_issue: GitIssue):
        """Sincroniza un issue con su tarea asociada"""
        if not git_issue.tarea:
            return
        
        tarea = git_issue.tarea
        cambios = False
        
        # Sincronizar título si es diferente
        if tarea.titulo != git_issue.titulo_git:
            tarea.titulo = git_issue.titulo_git
            cambios = True
        
        # Sincronizar estado
        nuevo_estado = self._map_git_state_to_tarea_state(git_issue.estado_git)
        if tarea.estado != nuevo_estado:
            tarea.estado = nuevo_estado
            cambios = True
        
        # Sincronizar asignado
        if git_issue.asignado_git and tarea.asignado_a != git_issue.asignado_git:
            tarea.asignado_a = git_issue.asignado_git
            cambios = True
        
        if cambios:
            tarea.fecha_actualizacion = datetime.utcnow()
            self.sync_results['tareas_actualizadas'] += 1
    
    def _create_tarea_from_issue(self, git_issue: GitIssue, proyecto: Proyecto):
        """Crea una tarea automáticamente desde un issue"""
        # Mapear prioridad desde etiquetas
        prioridad = self._extract_priority_from_labels(git_issue.etiquetas_lista)
        tipo = self._extract_type_from_labels(git_issue.etiquetas_lista)
        
        tarea = Tarea(
            titulo=git_issue.titulo_git,
            descripcion=git_issue.descripcion_git or f"Tarea creada automáticamente desde issue #{git_issue.numero_issue}",
            estado=self._map_git_state_to_tarea_state(git_issue.estado_git),
            prioridad=prioridad,
            tipo=tipo,
            asignado_a=git_issue.asignado_git,
            proyecto_id=proyecto.id
        )
        
        db.session.add(tarea)
        db.session.flush()  # Para obtener el ID
        
        # Vincular issue con tarea
        git_issue.tarea_id = tarea.id
        
        self.sync_results['tareas_creadas'] += 1
    
    def sync_tarea_to_git(self, tarea_id: int) -> bool:
        """Sincroniza una tarea hacia Git (crear/actualizar issue)"""
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return False
        
        # Buscar repositorio activo del proyecto
        repo = next((r for r in tarea.proyecto.git_repositories if r.activo), None)
        if not repo:
            return False
        
        try:
            service = GitServiceFactory.create_from_repository(repo)
            
            # Verificar si ya tiene issue asociado
            git_issue = next((gi for gi in tarea.git_issues), None)
            
            if git_issue:
                # Actualizar issue existente
                self._update_git_issue_from_tarea(service, repo, git_issue, tarea)
            else:
                # Crear nuevo issue
                self._create_git_issue_from_tarea(service, repo, tarea)
            
            return True
            
        except Exception as e:
            current_app.logger.error(f"Error syncing tarea {tarea_id} to git: {e}")
            return False
    
    def _update_git_issue_from_tarea(self, service, repo: GitRepository, git_issue: GitIssue, tarea: Tarea):
        """Actualiza un issue en Git desde una tarea"""
        # Mapear estado de tarea a estado de Git
        git_state = self._map_tarea_state_to_git_state(tarea.estado)
        
        # Actualizar issue en Git
        updated_issue = service.update_issue(
            repo.propietario,
            repo.repositorio,
            git_issue.numero_issue,
            title=tarea.titulo,
            body=tarea.descripcion,
            state=git_state
        )
        
        if updated_issue:
            # Actualizar datos locales
            git_issue.titulo_git = updated_issue['title']
            git_issue.descripcion_git = updated_issue.get('body', '')
            git_issue.estado_git = updated_issue['state']
            git_issue.fecha_actualizacion_git = self._parse_datetime(updated_issue['updated_at'])
            git_issue.fecha_sincronizacion = datetime.utcnow()
    
    def _create_git_issue_from_tarea(self, service, repo: GitRepository, tarea: Tarea):
        """Crea un issue en Git desde una tarea"""
        # Preparar etiquetas
        labels = [tarea.tipo, tarea.prioridad]
        
        # Crear issue en Git
        created_issue = service.create_issue(
            repo.propietario,
            repo.repositorio,
            tarea.titulo,
            tarea.descripcion or f"Tarea creada desde el sistema de gestión.\n\nEstado: {tarea.estado}\nPrioridad: {tarea.prioridad}",
            labels
        )
        
        if created_issue:
            # Crear registro local
            git_issue = GitIssue(
                numero_issue=created_issue['number'],
                titulo_git=created_issue['title'],
                descripcion_git=created_issue.get('body', ''),
                estado_git=created_issue['state'],
                url_issue=created_issue['html_url'],
                fecha_creacion_git=self._parse_datetime(created_issue['created_at']),
                fecha_actualizacion_git=self._parse_datetime(created_issue['updated_at']),
                repositorio_id=repo.id,
                tarea_id=tarea.id
            )
            
            # Establecer etiquetas
            labels_response = [label['name'] for label in created_issue.get('labels', [])]
            git_issue.set_etiquetas(labels_response)
            
            db.session.add(git_issue)
    
    def _parse_datetime(self, datetime_str: str) -> datetime:
        """Parsea datetime de Git API"""
        return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
    
    def _map_git_state_to_tarea_state(self, git_state: str) -> str:
        """Mapea estado de Git a estado de tarea"""
        mapping = {
            'open': 'en_progreso',
            'closed': 'completada'
        }
        return mapping.get(git_state, 'pendiente')
    
    def _map_tarea_state_to_git_state(self, tarea_state: str) -> str:
        """Mapea estado de tarea a estado de Git"""
        mapping = {
            'pendiente': 'open',
            'en_progreso': 'open',
            'completada': 'closed',
            'cancelada': 'closed'
        }
        return mapping.get(tarea_state, 'open')
    
    def _extract_priority_from_labels(self, labels: List[str]) -> str:
        """Extrae prioridad de las etiquetas"""
        priority_labels = ['critica', 'alta', 'media', 'baja']
        for label in labels:
            if label.lower() in priority_labels:
                return label.lower()
        return 'media'
    
    def _extract_type_from_labels(self, labels: List[str]) -> str:
        """Extrae tipo de las etiquetas"""
        type_labels = ['bug', 'mejora', 'tarea', 'historia']
        for label in labels:
            if label.lower() in type_labels:
                return label.lower()
        return 'tarea'