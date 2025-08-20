#!/usr/bin/env python3
"""
Script: seed_auth_permissions.py

Crea de forma idempotente los permisos necesarios para gestionar usuarios, roles y permisos,
y los asigna a los roles 'admin' y 'manager'.

Permisos creados si no existen (modulo.accion):
- usuario.view, usuario.create, usuario.edit, usuario.delete
- rol.view, rol.create, rol.edit, rol.delete
- permiso.view

Uso:
  python scripts/seed_auth_permissions.py
"""
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # type: ignore
from models import db, Permiso, Rol  # type: ignore

REQUIRED = [
    ("usuario", "view", "Ver usuarios"),
    ("usuario", "create", "Crear usuarios"),
    ("usuario", "edit", "Editar usuarios"),
    ("usuario", "delete", "Eliminar usuarios"),
    ("rol", "view", "Ver roles"),
    ("rol", "create", "Crear roles"),
    ("rol", "edit", "Editar roles"),
    ("rol", "delete", "Eliminar roles"),
    ("permiso", "view", "Ver permisos"),
]


def ensure_permission(modulo: str, accion: str, descripcion: str) -> Permiso:
    nombre = f"{modulo}.{accion}"
    p = Permiso.query.filter_by(nombre=nombre).first()
    if p:
        # actualizar campos si falta algo
        changed = False
        if p.modulo != modulo:
            p.modulo = modulo
            changed = True
        if p.accion != accion:
            p.accion = accion
            changed = True
        if descripcion and p.descripcion != descripcion:
            p.descripcion = descripcion
            changed = True
        if changed:
            db.session.commit()
        return p
    p = Permiso(nombre=nombre, modulo=modulo, accion=accion, descripcion=descripcion)
    db.session.add(p)
    db.session.commit()
    return p


def assign_to_roles(permisos, role_names=("admin", "manager")):
    for role_name in role_names:
        r = Rol.query.filter_by(nombre=role_name).first()
        if not r:
            # si no existe, crearlo activo
            r = Rol(nombre=role_name, descripcion=f"Rol {role_name}", activo=True)
            db.session.add(r)
            db.session.flush()
        # unir con los ya existentes
        current = {p.nombre for p in r.permisos}
        needed = [p for p in permisos if p.nombre not in current]
        if needed:
            r.permisos.extend(needed)
    db.session.commit()


def main() -> None:
    app = create_app()
    with app.app_context():
        print("Seeding permisos de autenticación y administración...")
        created_or_updated = []
        perms = []
        for modulo, accion, desc in REQUIRED:
            p = ensure_permission(modulo, accion, desc)
            perms.append(p)
            created_or_updated.append(p.nombre)
        print("Permisos OK:", ", ".join(sorted(created_or_updated)))
        assign_to_roles(perms)
        print("Asignados/asegurados en roles 'admin' y 'manager'.")


if __name__ == "__main__":
    main()
