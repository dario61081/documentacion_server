from flask import Flask
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config, TestingConfig
from models import db, Usuario
from controllers import (
    empresa_bp, proyecto_bp, tarea_bp, agenda_bp, 
    main_bp, git_bp, facturacion_bp, documentacion_bp
)
from controllers.auth_controller import auth_bp
from controllers.usuario_controller import usuario_bp, rol_bp
from tasks.git_sync_task import init_git_scheduler

def create_app(config_name='development'):
    """Factory function para crear la aplicacion Flask"""
    app = Flask(__name__)
    
    # Load configuration
    if config_name == 'testing':
        app.config.from_object(TestingConfig)
    else:
        app.config.from_object(Config)
    
    # Inicializar extensiones
    db.init_app(app)
    migrate = Migrate(app, db)
    
    # Configurar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Debe iniciar sesión para acceder a esta página.'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))
    
    # Registrar blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(usuario_bp)
    app.register_blueprint(rol_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(empresa_bp)
    app.register_blueprint(proyecto_bp)
    app.register_blueprint(tarea_bp)
    app.register_blueprint(agenda_bp)
    app.register_blueprint(git_bp)
    app.register_blueprint(facturacion_bp)
    app.register_blueprint(documentacion_bp)
    
    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
    
    # Inicializar programador de sincronizacion Git
    if app.config.get('GIT_SYNC_ENABLED', True):
        init_git_scheduler(app)
    
    return app

# Crear la instancia de la aplicacion
app = create_app()

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)