#!/usr/bin/env python3
import os, sys
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from app import create_app
from models import Permiso, Rol

def main():
    app = create_app()
    with app.app_context():
        perms = Permiso.query.order_by(Permiso.nombre.asc()).all()
        print(f"Total permisos: {len(perms)}")
        for p in perms:
            print('-', p.nombre)
        for role_name in ['admin','manager']:
            r = Rol.query.filter_by(nombre=role_name).first()
            if r:
                names = sorted([p.nombre for p in (r.permisos or [])])
                print(f"\nRol {role_name}: {len(names)} permisos")
                print(', '.join(names))

if __name__ == '__main__':
    main()
