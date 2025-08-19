import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Cache de estáticos (por defecto: 1 día, configurable por env)
    SEND_FILE_MAX_AGE_DEFAULT = int(os.environ.get('STATIC_MAX_AGE', 86400))

    # Configuración Git Integration
    GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN')
    GITEA_URL = os.environ.get('GITEA_URL') or 'https://gitea.com'
    GITEA_TOKEN = os.environ.get('GITEA_TOKEN')
    
    # Configuración de sincronización
    GIT_SYNC_ENABLED = os.environ.get('GIT_SYNC_ENABLED', 'True').lower() == 'true'
    GIT_WEBHOOK_SECRET = os.environ.get('GIT_WEBHOOK_SECRET') or 'webhook-secret-change-in-production'

class DevelopmentConfig(Config):
    DEBUG = True
    # Cache menor en desarrollo para ver cambios rapido
    SEND_FILE_MAX_AGE_DEFAULT = int(os.environ.get('STATIC_MAX_AGE_DEV', 3600))

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:postgres@localhost/testdb'
    WTF_CSRF_ENABLED = False
    # Evitar cache en tests
    SEND_FILE_MAX_AGE_DEFAULT = 0