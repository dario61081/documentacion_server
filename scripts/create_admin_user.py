import os
import sys
from werkzeug.security import generate_password_hash

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db, Usuario, Rol

app = create_app()

with app.app_context():
    # Check if the admin user already exists
    admin_user = Usuario.query.filter_by(username='admin').first()
    if admin_user:
        print("Admin user already exists.")
    else:
        # Create the admin user
        admin_user = Usuario(
            username='admin',
            nombre='Administrator',
            apellido='User',
            email='admin@example.com'
        )
        admin_user.set_password('admin')
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created.")
    
    # Check if the administrator role exists
    admin_role = Rol.query.filter_by(nombre='administrador').first()
    if not admin_role:
        # Create the administrator role
        admin_role = Rol(nombre='administrador', descripcion='Administrator role with full permissions')
        db.session.add(admin_role)
        db.session.commit()
        print("Administrator role created.")
    
    # Assign the administrator role to the admin user if not already assigned
    if admin_role not in admin_user.roles:
        admin_user.roles.append(admin_role)
        db.session.commit()
        print("Administrator role assigned to admin user.")
