#!/usr/bin/env python3
"""
Migration: add_numero_ticket_tareas

- Agrega columna 'numero_ticket' a la tabla 'tareas'.
- Crea índice único por proyecto (proyecto_id, numero_ticket) para valores no nulos.
- Backfill: asigna numeros secuenciales por proyecto para tareas abiertas (pendiente, en_progreso)
  respetando el orden por fecha_creacion.

Uso:
  python migrations/add_numero_ticket_tareas.py
"""
import os
import sys
from typing import List, Tuple

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # type: ignore
from models import db  # type: ignore
from sqlalchemy import text

OPEN_STATES = ("pendiente", "en_progreso")


def column_exists(conn, table: str, column: str) -> bool:
    # Works for SQLite and others by inspecting pragma or information_schema where available
    try:
        res = conn.execute(text(f"PRAGMA table_info({table})"))
        for row in res:
            if str(row[1]).lower() == column.lower():
                return True
        return False
    except Exception:
        # Fallback generic
        try:
            conn.execute(text(f"SELECT {column} FROM {table} LIMIT 0"))
            return True
        except Exception:
            return False


def create_unique_index(conn):
    # Partial index for SQLite to avoid NULL collisions
    try:
        conn.execute(text(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_tareas_proyecto_ticket "
            "ON tareas(proyecto_id, numero_ticket) WHERE numero_ticket IS NOT NULL"
        ))
    except Exception:
        # Fallback without partial where (may fail if NULLs collide in some DBs)
        try:
            conn.execute(text(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_tareas_proyecto_ticket "
                "ON tareas(proyecto_id, numero_ticket)"
            ))
        except Exception:
            pass


def backfill(conn):
    # Obtener proyectos existentes en tareas
    proyectos = conn.execute(text("SELECT DISTINCT proyecto_id FROM tareas")).fetchall()
    for (proyecto_id,) in proyectos:
        # Obtener siguiente numero actual por proyecto
        max_row = conn.execute(text(
            "SELECT MAX(numero_ticket) FROM tareas WHERE proyecto_id = :pid"
        ), {"pid": proyecto_id}).fetchone()
        next_num = (max_row[0] or 0) + 1
        # Seleccionar tareas abiertas sin numero_ticket
        rows = conn.execute(text(
            "SELECT id FROM tareas WHERE proyecto_id = :pid AND estado IN (:s1, :s2) "
            "AND (numero_ticket IS NULL OR numero_ticket = 0) ORDER BY fecha_creacion ASC"
        ), {"pid": proyecto_id, "s1": OPEN_STATES[0], "s2": OPEN_STATES[1]}).fetchall()
        for (tid,) in rows:
            conn.execute(text(
                "UPDATE tareas SET numero_ticket = :num WHERE id = :tid"
            ), {"num": next_num, "tid": tid})
            next_num += 1


def main():
    app = create_app()
    with app.app_context():
        conn = db.session.connection()
        # 1) Add column if not exists
        if not column_exists(conn, 'tareas', 'numero_ticket'):
            # SQLite compatible ALTER
            try:
                conn.execute(text("ALTER TABLE tareas ADD COLUMN numero_ticket INTEGER"))
                print("Columna 'numero_ticket' agregada a 'tareas'.")
            except Exception as e:
                print("Error agregando columna numero_ticket:", e)
                return
        else:
            print("Columna 'numero_ticket' ya existe.")
        # 2) Create unique index
        create_unique_index(conn)
        # 3) Backfill open tasks
        backfill(conn)
        db.session.commit()
        print("Backfill completado.")


if __name__ == "__main__":
    main()
