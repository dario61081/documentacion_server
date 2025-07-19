import schedule
import time
import threading
from datetime import datetime
from flask import current_app
from services.sync_service import GitSyncService

class GitSyncScheduler:
    """Programador de tareas para sincronización automática de Git"""
    
    def __init__(self, app=None):
        self.app = app
        self.scheduler_thread = None
        self.running = False
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Inicializa el programador con la aplicación Flask"""
        self.app = app
        
        # Configurar tareas programadas
        if app.config.get('GIT_SYNC_ENABLED', True):
            self.setup_scheduled_tasks()
    
    def setup_scheduled_tasks(self):
        """Configura las tareas programadas"""
        # Sincronización cada hora
        schedule.every().hour.do(self.sync_all_repositories)
        
        # Sincronización rápida cada 15 minutos para repositorios activos
        schedule.every(15).minutes.do(self.sync_active_repositories)
        
        # Limpieza de logs antiguos una vez al día
        schedule.every().day.at("02:00").do(self.cleanup_old_sync_logs)
    
    def start_scheduler(self):
        """Inicia el programador en un hilo separado"""
        if self.running:
            return
        
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        if self.app:
            with self.app.app_context():
                current_app.logger.info("Git sync scheduler started")
    
    def stop_scheduler(self):
        """Detiene el programador"""
        self.running = False
        schedule.clear()
        
        if self.app:
            with self.app.app_context():
                current_app.logger.info("Git sync scheduler stopped")
    
    def _run_scheduler(self):
        """Ejecuta el bucle del programador"""
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Verificar cada minuto
            except Exception as e:
                if self.app:
                    with self.app.app_context():
                        current_app.logger.error(f"Scheduler error: {e}")
                time.sleep(300)  # Esperar 5 minutos antes de reintentar
    
    def sync_all_repositories(self):
        """Tarea programada: sincronizar todos los repositorios"""
        if not self.app:
            return
        
        with self.app.app_context():
            try:
                current_app.logger.info("Starting scheduled sync of all repositories")
                
                sync_service = GitSyncService()
                results = sync_service.sync_all_repositories(force_sync=False)
                
                current_app.logger.info(
                    f"Scheduled sync completed: {results['repositorios_sincronizados']} repos, "
                    f"{results['issues_creados']} new issues, {results['issues_actualizados']} updated"
                )
                
                if results['errores']:
                    for error in results['errores']:
                        current_app.logger.warning(f"Sync error: {error}")
                
            except Exception as e:
                current_app.logger.error(f"Scheduled sync failed: {e}")
    
    def sync_active_repositories(self):
        """Tarea programada: sincronización rápida de repositorios activos"""
        if not self.app:
            return
        
        with self.app.app_context():
            try:
                from models import GitRepository
                from datetime import timedelta
                
                # Obtener repositorios que necesitan sincronización rápida
                quince_minutos_atras = datetime.utcnow() - timedelta(minutes=15)
                repos_activos = GitRepository.query.filter(
                    GitRepository.activo == True,
                    GitRepository.ultima_sincronizacion < quince_minutos_atras
                ).limit(5).all()  # Limitar a 5 para no sobrecargar
                
                if repos_activos:
                    current_app.logger.info(f"Starting quick sync of {len(repos_activos)} active repositories")
                    
                    sync_service = GitSyncService()
                    total_synced = 0
                    
                    for repo in repos_activos:
                        try:
                            result = sync_service.sync_repository(repo.id)
                            total_synced += result['repositorios_sincronizados']
                        except Exception as e:
                            current_app.logger.warning(f"Quick sync failed for repo {repo.id}: {e}")
                    
                    current_app.logger.info(f"Quick sync completed: {total_synced} repositories")
                
            except Exception as e:
                current_app.logger.error(f"Quick sync task failed: {e}")
    
    def cleanup_old_sync_logs(self):
        """Tarea programada: limpiar logs antiguos de sincronización"""
        if not self.app:
            return
        
        with self.app.app_context():
            try:
                current_app.logger.info("Starting cleanup of old sync logs")
                
                # Aquí podrías implementar limpieza de logs o datos antiguos
                # Por ejemplo, eliminar issues muy antiguos que ya no existen
                
                current_app.logger.info("Cleanup completed")
                
            except Exception as e:
                current_app.logger.error(f"Cleanup task failed: {e}")
    
    def manual_sync_all(self):
        """Ejecuta sincronización manual de todos los repositorios"""
        if not self.app:
            return None
        
        with self.app.app_context():
            sync_service = GitSyncService()
            return sync_service.sync_all_repositories(force_sync=True)

# Instancia global del programador
git_scheduler = GitSyncScheduler()

def init_git_scheduler(app):
    """Inicializa el programador de Git con la aplicación"""
    git_scheduler.init_app(app)
    
    # Iniciar automáticamente si está habilitado
    if app.config.get('GIT_SYNC_ENABLED', True):
        git_scheduler.start_scheduler()
    
    return git_scheduler