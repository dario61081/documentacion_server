#!/usr/bin/env python3
"""
Script: create_super_user.py

Crea un usuario "super" (modo dios) con todos los privilegios.
Estrategia:
- Asegura que existan los roles 'admin' y 'manager'.
- Asigna TODOS los permisos del sistema a esos roles (idempotente).
- Crea el usuario 'super' (o lo actualiza si existe) y le asigna los roles 'admin' y 'manager'.

Uso:
  python scripts/create_super_user.py [--username super] [--email super@system.local] [--password admin]

Notas de seguridad:
- La contraseña por defecto es 'admin'. Cambiar después del primer login.
"""
import os
import sys
import argparse

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # type: ignore
from models import db, Usuario, Rol, Permiso  # type: ignore


def ensure_roles_with_all_permissions(role_names):
    """Asegura que los roles indicados existan y tengan todos los permisos."""
    # Crear permisos si faltaran: este script asume que ya existen por migraciones/seed
    todos_permisos = Permiso.query.all()
    for name in role_names:
        role = Rol.query.filter_by(nombre=name).first()
        if not role:
            role = Rol(nombre=name, descripcion=f"Rol {name} con todos los permisos", activo=True)
            db.session.add(role)
            db.session.flush()
        role.permisos = todos_permisos
    db.session.commit()


def create_or_update_super(username: str, email: str, password: str) -> Usuario:
    user = Usuario.query.filter_by(username=username).first()
    if not user:
        user = Usuario(username=username, email=email, nombre='Super', apellido='User', activo=True)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
    else:
        # Asegurar activo y email actualizado; no tocar password salvo que sea vacío
        user.email = email or user.email
        user.activo = True
    # Asignar roles admin y manager
    admin = Rol.query.filter_by(nombre='admin').first()
    manager = Rol.query.filter_by(nombre='manager').first()
    assigned = set(r.nombre for r in user.roles)
    for r in (admin, manager):
        if r and r.nombre not in assigned:
            user.roles.append(r)
    db.session.commit()
    return user


def main() -> None:
    parser = argparse.ArgumentParser(description='Crear usuario super con todos los privilegios')
    parser.add_argument('--username', default='super', help='Username del superusuario (default: super)')
    parser.add_argument('--email', default='super@system.local', help='Email del superusuario')
    parser.add_argument('--password', default='admin', help='Password inicial (cambiar luego)')
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        print('Creando/actualizando superusuario...')
        # 1) Asegurar roles y permisos
        ensure_roles_with_all_permissions(['admin', 'manager'])
        # 2) Crear/actualizar usuario super y asignar roles
        user = create_or_update_super(args.username, args.email, args.password)
        print('Listo:')
        print(f"  Usuario: {user.username}")
        print(f"  Email:   {user.email}")
        print(f"  Roles:   {', '.join(sorted([r.nombre for r in user.roles]))}")
        print("  Nota: Cambie la contraseña en el primer inicio de sesión.")


if __name__ == '__main__':
    main()
