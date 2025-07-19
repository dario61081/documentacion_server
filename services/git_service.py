import requests
from datetime import datetime
from typing import List, Dict, Optional
from flask import current_app
import json

class GitServiceBase:
    """Clase base para servicios Git"""
    
    def __init__(self, token: str, base_url: str = None):
        self.token = token
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update(self._get_headers())
    
    def _get_headers(self) -> Dict[str, str]:
        """Headers base para las peticiones"""
        return {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
    
    def test_connection(self) -> bool:
        """Prueba la conexión con la API"""
        raise NotImplementedError
    
    def get_repository_info(self, owner: str, repo: str) -> Optional[Dict]:
        """Obtiene información del repositorio"""
        raise NotImplementedError
    
    def get_issues(self, owner: str, repo: str, state: str = 'all') -> List[Dict]:
        """Obtiene los issues del repositorio"""
        raise NotImplementedError
    
    def create_issue(self, owner: str, repo: str, title: str, body: str = None, labels: List[str] = None) -> Optional[Dict]:
        """Crea un nuevo issue"""
        raise NotImplementedError
    
    def update_issue(self, owner: str, repo: str, issue_number: int, title: str = None, body: str = None, state: str = None) -> Optional[Dict]:
        """Actualiza un issue existente"""
        raise NotImplementedError

class GitHubService(GitServiceBase):
    """Servicio para GitHub API"""
    
    def __init__(self, token: str):
        super().__init__(token, 'https://api.github.com')
    
    def _get_headers(self) -> Dict[str, str]:
        headers = super()._get_headers()
        headers['Authorization'] = f'token {self.token}'
        return headers
    
    def test_connection(self) -> bool:
        """Prueba la conexión con GitHub"""
        try:
            response = self.session.get(f'{self.base_url}/user')
            return response.status_code == 200
        except Exception as e:
            current_app.logger.error(f'Error testing GitHub connection: {e}')
            return False
    
    def get_repository_info(self, owner: str, repo: str) -> Optional[Dict]:
        """Obtiene información del repositorio de GitHub"""
        try:
            response = self.session.get(f'{self.base_url}/repos/{owner}/{repo}')
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            current_app.logger.error(f'Error getting GitHub repo info: {e}')
            return None
    
    def get_issues(self, owner: str, repo: str, state: str = 'all') -> List[Dict]:
        """Obtiene los issues del repositorio de GitHub"""
        try:
            params = {'state': state, 'per_page': 100}
            response = self.session.get(f'{self.base_url}/repos/{owner}/{repo}/issues', params=params)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            current_app.logger.error(f'Error getting GitHub issues: {e}')
            return []
    
    def create_issue(self, owner: str, repo: str, title: str, body: str = None, labels: List[str] = None) -> Optional[Dict]:
        """Crea un nuevo issue en GitHub"""
        try:
            data = {'title': title}
            if body:
                data['body'] = body
            if labels:
                data['labels'] = labels
            
            response = self.session.post(f'{self.base_url}/repos/{owner}/{repo}/issues', json=data)
            if response.status_code == 201:
                return response.json()
            return None
        except Exception as e:
            current_app.logger.error(f'Error creating GitHub issue: {e}')
            return None
    
    def update_issue(self, owner: str, repo: str, issue_number: int, title: str = None, body: str = None, state: str = None) -> Optional[Dict]:
        """Actualiza un issue en GitHub"""
        try:
            data = {}
            if title:
                data['title'] = title
            if body:
                data['body'] = body
            if state:
                data['state'] = state
            
            response = self.session.patch(f'{self.base_url}/repos/{owner}/{repo}/issues/{issue_number}', json=data)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            current_app.logger.error(f'Error updating GitHub issue: {e}')
            return None

class GiteaService(GitServiceBase):
    """Servicio para Gitea API"""
    
    def __init__(self, token: str, base_url: str):
        # Asegurar que la URL termine con /api/v1
        if not base_url.endswith('/api/v1'):
            if base_url.endswith('/'):
                base_url = base_url + 'api/v1'
            else:
                base_url = base_url + '/api/v1'
        super().__init__(token, base_url)
    
    def _get_headers(self) -> Dict[str, str]:
        headers = super()._get_headers()
        headers['Authorization'] = f'token {self.token}'
        return headers
    
    def test_connection(self) -> bool:
        """Prueba la conexión con Gitea"""
        try:
            response = self.session.get(f'{self.base_url}/user')
            return response.status_code == 200
        except Exception as e:
            current_app.logger.error(f'Error testing Gitea connection: {e}')
            return False
    
    def get_repository_info(self, owner: str, repo: str) -> Optional[Dict]:
        """Obtiene información del repositorio de Gitea"""
        try:
            response = self.session.get(f'{self.base_url}/repos/{owner}/{repo}')
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            current_app.logger.error(f'Error getting Gitea repo info: {e}')
            return None
    
    def get_issues(self, owner: str, repo: str, state: str = 'all') -> List[Dict]:
        """Obtiene los issues del repositorio de Gitea"""
        try:
            params = {'state': state, 'limit': 100}
            response = self.session.get(f'{self.base_url}/repos/{owner}/{repo}/issues', params=params)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            current_app.logger.error(f'Error getting Gitea issues: {e}')
            return []
    
    def create_issue(self, owner: str, repo: str, title: str, body: str = None, labels: List[str] = None) -> Optional[Dict]:
        """Crea un nuevo issue en Gitea"""
        try:
            data = {'title': title}
            if body:
                data['body'] = body
            if labels:
                # Gitea espera IDs de labels, no nombres
                data['labels'] = labels
            
            response = self.session.post(f'{self.base_url}/repos/{owner}/{repo}/issues', json=data)
            if response.status_code == 201:
                return response.json()
            return None
        except Exception as e:
            current_app.logger.error(f'Error creating Gitea issue: {e}')
            return None
    
    def update_issue(self, owner: str, repo: str, issue_number: int, title: str = None, body: str = None, state: str = None) -> Optional[Dict]:
        """Actualiza un issue en Gitea"""
        try:
            data = {}
            if title:
                data['title'] = title
            if body:
                data['body'] = body
            if state:
                data['state'] = state
            
            response = self.session.patch(f'{self.base_url}/repos/{owner}/{repo}/issues/{issue_number}', json=data)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            current_app.logger.error(f'Error updating Gitea issue: {e}')
            return None

class GitServiceFactory:
    """Factory para crear servicios Git según el tipo"""
    
    @staticmethod
    def create_service(git_type: str, token: str, base_url: str = None) -> GitServiceBase:
        """Crea un servicio Git según el tipo"""
        if git_type.lower() == 'github':
            return GitHubService(token)
        elif git_type.lower() == 'gitea':
            if not base_url:
                raise ValueError("base_url is required for Gitea service")
            return GiteaService(token, base_url)
        else:
            raise ValueError(f"Unsupported git service type: {git_type}")
    
    @staticmethod
    def create_from_repository(git_repository) -> GitServiceBase:
        """Crea un servicio desde un modelo GitRepository"""
        return GitServiceFactory.create_service(
            git_repository.tipo,
            git_repository.token_acceso,
            git_repository.url_base
        )