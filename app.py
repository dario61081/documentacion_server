from flask import Flask
from flask_migrate import Migrate
from config import Config
from models import db
from controllers import (
    empresa_bp, proyecto_bp, tarea_bp, agenda_bp, 
    main_bp, git_bp
)

def create_app():
    """Factory function para crear la aplicacion Flask"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Inicializar extensiones
    db.init_app(app)
    migrate = Migrate(app, db)
    
    # Registrar blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(empresa_bp)
    app.register_blueprint(proyecto_bp)
    app.register_blueprint(tarea_bp)
    app.register_blueprint(agenda_bp)
    app.register_blueprint(git_bp)
    
    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
    
    return app

# Crear la instancia de la aplicacion
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
