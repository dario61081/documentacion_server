#!/usr/bin/env python3
"""
Script: seed_base_roles.py

Crea de forma idempotente los roles base requeridos por el sistema.
Actualmente asegura la existencia de:
- admin (si no existiera)
- manager
- viewer

Uso:
  python scripts/seed_base_roles.py
"""
import os
import sys

# Asegurar que el proyecto esté en el path para importar create_app y models
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # type: ignore
from models import db, Rol, Permiso  # type: ignore


def ensure_role(nombre: str, descripcion: str = "") -> Rol:
    rol = Rol.query.filter_by(nombre=nombre).first()
    if rol:
        # Si estaba desactivado, lo reactivamos
        changed = False
        if not rol.activo:
            rol.activo = True
            changed = True
        if descripcion and rol.descripcion != descripcion:
            rol.descripcion = descripcion
            changed = True
        if changed:
            db.session.commit()
        return rol
    rol = Rol(nombre=nombre, descripcion=descripcion, activo=True)
    db.session.add(rol)
    db.session.commit()
    return rol


def main() -> None:
    app = create_app()
    with app.app_context():
        print("Seeding roles base...")
        created = []

        for nombre, descripcion in [
            ("admin", "Administrador del sistema"),
            ("manager", "Gestión y administración funcional"),
            ("viewer", "Solo lectura")
        ]:
            before = Rol.query.filter_by(nombre=nombre).count()
            rol = ensure_role(nombre, descripcion)
            after = Rol.query.filter_by(nombre=nombre).count()
            if before == 0 and after == 1:
                created.append(nombre)
                print(f"Rol creado: {rol.nombre}")
            else:
                print(f"Rol existente: {rol.nombre}")

        # Asegurar que admin y manager tengan TODOS los permisos
        print("\nAsignando permisos a roles clave...")
        todos_permisos = Permiso.query.all()
        for nombre in ("admin", "manager"):
            rol = Rol.query.filter_by(nombre=nombre).first()
            if rol:
                before = len(rol.permisos or [])
                rol.permisos = todos_permisos
                db.session.commit()
                after = len(rol.permisos or [])
                print(f"  Rol '{nombre}': {before} -> {after} permisos")

        print("\nResumen:")
        if created:
            print(f"  Creados: {', '.join(created)}")
        else:
            print("  No se crearon nuevos roles (todo estaba OK)")


if __name__ == "__main__":
    main()
