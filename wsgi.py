import os
from app import create_app

# Use environment to choose config if needed
config_name = os.getenv('FLASK_ENV', 'production')
app = create_app('testing' if config_name == 'testing' else 'production')
