"""
Script de migración para agregar campos de facturación
Ejecutar con: python migrations/add_facturacion_fields.py
"""

import sys
import os
from sqlalchemy import text
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from models import db

def migrate_facturacion():
    """Migración para agregar campos de facturación a las tareas"""
    app = create_app()
    
    with app.app_context():
        try:
            # Check if columns exist and add them if they don't
            with db.engine.connect() as conn:
                # Check if 'facturada' column exists
                result = conn.execute(text("""
                    SELECT COUNT(*) AS count
                    FROM pragma_table_info('tareas')
                    WHERE name = 'facturada'
                """)).fetchone()
                
                if result and result[0] == 0:
                    # Add 'facturada' column
                    conn.execute(text("""
                        ALTER TABLE tareas 
                        ADD COLUMN facturada BOOLEAN DEFAULT FALSE
                    """))
                
                # Check if 'numero_comprobante_factura' column exists
                result = conn.execute(text("""
                    SELECT COUNT(*) AS count
                    FROM pragma_table_info('tareas')
                    WHERE name = 'numero_comprobante_factura'
                """)).fetchone()
                
                if result and result[0] == 0:
                    # Add 'numero_comprobante_factura' column
                    conn.execute(text("""
                        ALTER TABLE tareas 
                        ADD COLUMN numero_comprobante_factura VARCHAR(50)
                    """))
                conn.commit()
            
            # Crear tablas de facturación
            db.create_all()
            
            print("Migracion de facturacion completada exitosamente")
            print("Se agregaron los siguientes campos:")
            print("   - tareas.facturada (BOOLEAN)")
            print("   - tareas.numero_comprobante_factura (VARCHAR)")
            print("Se crearon las siguientes tablas:")
            print("   - facturas")
            print("   - items_factura")
            
        except Exception as e:
            print(f"Error durante la migracion: {e}")
            print("Nota: Si las columnas ya existen, este error es normal")

if __name__ == "__main__":
    migrate_facturacion()