#!/usr/bin/env python3
"""
Script: merge_administrador_into_admin.py

- Asigna el rol 'admin' a cualquier usuario que tenga el rol 'administrador'.
- Quita el rol 'administrador' de los usuarios migrados.
- Desactiva el rol 'administrador' para evitar su uso futuro.
- Idempotente y seguro (no elimina registros, solo desactiva y re-asigna).

Uso:
  python scripts/merge_administrador_into_admin.py
"""
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # type: ignore
from models import db, Usuario, Rol  # type: ignore


def main() -> None:
    app = create_app()
    with app.app_context():
        print("Unificando rol 'administrador' en 'admin'...")
        admin = Rol.query.filter_by(nombre='admin').first()
        administrador = Rol.query.filter_by(nombre='administrador').first()

        if not administrador:
            print("Rol 'administrador' no existe. Nada que unificar.")
            return
        if not admin:
            print("Error: Rol 'admin' no existe. Ejecute primero el seed de roles base.")
            return

        usuarios_migrados = []
        usuarios = Usuario.query.all()
        for u in usuarios:
            tiene_admin = any(r.nombre == 'admin' for r in u.roles)
            tiene_administrador = any(r.nombre == 'administrador' for r in u.roles)
            if tiene_administrador and not tiene_admin:
                u.roles.append(admin)
                usuarios_migrados.append(u.username)
            if tiene_administrador:
                # quitar el duplicado si está presente
                try:
                    # obtener instancia exacta del rol en la relación
                    for r in list(u.roles):
                        if r.nombre == 'administrador':
                            u.roles.remove(r)
                except Exception:
                    pass
        # Desactivar el rol 'administrador'
        administrador.activo = False
        db.session.commit()

        print(f"Usuarios migrados a 'admin': {', '.join(usuarios_migrados) if usuarios_migrados else 'ninguno'}")
        print("Rol 'administrador' desactivado.")


if __name__ == "__main__":
    main()
