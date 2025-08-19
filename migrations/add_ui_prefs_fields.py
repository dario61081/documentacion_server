#!/usr/bin/env python3
"""
Script de migracion para agregar campos de preferencias de UI al modelo Usuario
- theme_preference: 'light' | 'dark'
- sidebar_collapsed: boolean

Esta migracion agrega columnas explicitamente usando SQL si no existen.
"""

import sys
import os

# Agregar el directorio raiz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def add_ui_prefs_fields():
    """Agregar campos de preferencias de UI a la tabla usuarios si no existen"""
    try:
        from app import create_app
        from models import db

        app = create_app()

        with app.app_context():
            engine = db.engine
            conn = engine.connect()
            try:
                # Detectar columnas existentes
                existing_cols = set()
                if engine.dialect.name == 'sqlite':
                    res = conn.execute(db.text("PRAGMA table_info(usuarios)"))
                    existing_cols = {row[1] for row in res}
                else:
                    # Generico: introspeccion usando Inspector si no es sqlite
                    from sqlalchemy import inspect
                    insp = inspect(engine)
                    cols = insp.get_columns('usuarios')
                    existing_cols = {c['name'] for c in cols}

                statements = []
                if 'theme_preference' not in existing_cols:
                    # varchar(10) nullable
                    if engine.dialect.name == 'sqlite':
                        statements.append("ALTER TABLE usuarios ADD COLUMN theme_preference VARCHAR(10)")
                    else:
                        statements.append("ALTER TABLE usuarios ADD COLUMN theme_preference VARCHAR(10) NULL")
                if 'sidebar_collapsed' not in existing_cols:
                    # boolean default false
                    if engine.dialect.name == 'sqlite':
                        statements.append("ALTER TABLE usuarios ADD COLUMN sidebar_collapsed BOOLEAN DEFAULT 0")
                    else:
                        statements.append("ALTER TABLE usuarios ADD COLUMN sidebar_collapsed BOOLEAN DEFAULT FALSE")

                for sql in statements:
                    conn.execute(db.text(sql))

                conn.commit()
                print("OK: columnas de preferencias de UI agregadas si no existian.")
            finally:
                conn.close()
    except Exception as e:
        # Evitar unicode en consola Windows CP1252
        print("ERROR: no se pudo agregar columnas de preferencias de UI:", str(e))
        return False

    return True


def main():
    print("=== Migracion: Agregar Preferencias de UI a Usuarios ===")
    print()
    print("1) Agregando columnas theme_preference y sidebar_collapsed en 'usuarios' si faltan...")
    if not add_ui_prefs_fields():
        print("ERROR: Fallo la migracion de preferencias de UI.")
        return False

    print("\n=== Migracion completada ===")
    print("Listo: columnas creadas o ya existentes.")
    return True


if __name__ == '__main__':
    main()
