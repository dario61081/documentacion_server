from flask import Flask
from flask_migrate import Migrate
from config import Config
from models import db
from controllers import main_bp, empresa_bp, proyecto_bp, tarea_bp, agenda_bp, git_bp
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Inicializar extensiones
    db.init_app(app)
    migrate = Migrate(app, db)
    
    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
    
    # Registrar blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(empresa_bp)
    app.register_blueprint(proyecto_bp)
    app.register_blueprint(tarea_bp)
    app.register_blueprint(agenda_bp)
    app.register_blueprint(git_bp)
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
