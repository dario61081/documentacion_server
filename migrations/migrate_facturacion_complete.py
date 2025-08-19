#!/usr/bin/env python3
"""
Script completo de migración para el módulo de facturación
Ejecutar con: python migrations/migrate_facturacion_complete.py

Este script:
1. Agrega campos de facturación a la tabla tareas
2. Crea las nuevas tablas de facturación
3. Actualiza datos existentes si es necesario
4. Verifica la integridad de los cambios
"""

import sys
import os
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run_migration():
    """Ejecuta la migración completa del módulo de facturación"""
    
    print("🚀 Iniciando migración del módulo de facturación...")
    print(f"📅 Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # Importar después de configurar el path
        from app import create_app
        from models import db
        
        app = create_app()
        
        with app.app_context():
            print("📊 Conectando a la base de datos...")
            
            # Verificar conexión
            try:
                db.engine.execute("SELECT 1")
                print("✅ Conexión a base de datos exitosa")
            except Exception as e:
                print(f"❌ Error de conexión: {e}")
                return False
            
            # Paso 1: Agregar campos a tabla tareas
            print("\n📝 Paso 1: Agregando campos de facturación a tabla 'tareas'...")
            
            try:
                # Verificar si las columnas ya existen
                result = db.engine.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'tareas' 
                    AND column_name IN ('facturada', 'numero_comprobante_factura')
                """)
                existing_columns = [row[0] for row in result]
                
                if 'facturada' not in existing_columns:
                    db.engine.execute("""
                        ALTER TABLE tareas 
                        ADD COLUMN facturada BOOLEAN DEFAULT FALSE
                    """)
                    print("  ✅ Campo 'facturada' agregado")
                else:
                    print("  ℹ️  Campo 'facturada' ya existe")
                
                if 'numero_comprobante_factura' not in existing_columns:
                    db.engine.execute("""
                        ALTER TABLE tareas 
                        ADD COLUMN numero_comprobante_factura VARCHAR(50)
                    """)
                    print("  ✅ Campo 'numero_comprobante_factura' agregado")
                else:
                    print("  ℹ️  Campo 'numero_comprobante_factura' ya existe")
                
            except Exception as e:
                print(f"  ⚠️  Error agregando campos (puede ser normal si ya existen): {e}")
            
            # Paso 2: Crear nuevas tablas
            print("\n📝 Paso 2: Creando tablas de facturación...")
            
            try:
                # Verificar si las tablas ya existen
                result = db.engine.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_name IN ('facturas', 'items_factura')
                """)
                existing_tables = [row[0] for row in result]
                
                if 'facturas' not in existing_tables or 'items_factura' not in existing_tables:
                    # Crear todas las tablas (solo creará las que no existen)
                    db.create_all()
                    print("  ✅ Tablas de facturación creadas")
                else:
                    print("  ℹ️  Tablas de facturación ya existen")
                
            except Exception as e:
                print(f"  ❌ Error creando tablas: {e}")
                return False
            
            # Paso 3: Actualizar datos existentes
            print("\n📝 Paso 3: Actualizando datos existentes...")
            
            try:
                # Asegurar que todas las tareas existentes tengan facturada = False
                result = db.engine.execute("""
                    UPDATE tareas 
                    SET facturada = FALSE 
                    WHERE facturada IS NULL
                """)
                updated_rows = result.rowcount
                if updated_rows > 0:
                    print(f"  ✅ {updated_rows} tareas actualizadas con facturada = FALSE")
                else:
                    print("  ℹ️  No hay tareas que actualizar")
                
            except Exception as e:
                print(f"  ⚠️  Error actualizando datos: {e}")
            
            # Paso 4: Verificar integridad
            print("\n📝 Paso 4: Verificando integridad de la migración...")
            
            try:
                # Verificar estructura de tabla tareas
                result = db.engine.execute("""
                    SELECT column_name, data_type, is_nullable 
                    FROM information_schema.columns 
                    WHERE table_name = 'tareas' 
                    AND column_name IN ('facturada', 'numero_comprobante_factura')
                    ORDER BY column_name
                """)
                
                columns_info = list(result)
                if len(columns_info) >= 2:
                    print("  ✅ Campos de facturación en tabla 'tareas' verificados:")
                    for col_name, data_type, is_nullable in columns_info:
                        print(f"    - {col_name}: {data_type} (nullable: {is_nullable})")
                else:
                    print("  ❌ Faltan campos en tabla 'tareas'")
                    return False
                
                # Verificar tablas de facturación
                result = db.engine.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_name IN ('facturas', 'items_factura')
                    ORDER BY table_name
                """)
                
                tables = [row[0] for row in result]
                if 'facturas' in tables and 'items_factura' in tables:
                    print("  ✅ Tablas de facturación verificadas:")
                    print("    - facturas")
                    print("    - items_factura")
                else:
                    print(f"  ❌ Faltan tablas. Encontradas: {tables}")
                    return False
                
                # Contar registros
                result = db.engine.execute("SELECT COUNT(*) FROM tareas")
                total_tareas = result.scalar()
                
                result = db.engine.execute("SELECT COUNT(*) FROM tareas WHERE facturada = TRUE")
                tareas_facturadas = result.scalar()
                
                result = db.engine.execute("SELECT COUNT(*) FROM facturas")
                total_facturas = result.scalar()
                
                print(f"  📊 Estadísticas actuales:")
                print(f"    - Total de tareas: {total_tareas}")
                print(f"    - Tareas facturadas: {tareas_facturadas}")
                print(f"    - Total de facturas: {total_facturas}")
                
            except Exception as e:
                print(f"  ❌ Error en verificación: {e}")
                return False
            
            print("\n" + "=" * 60)
            print("🎉 ¡Migración completada exitosamente!")
            print("\n📋 Resumen de cambios:")
            print("  ✅ Campos agregados a tabla 'tareas':")
            print("     - facturada (BOOLEAN, default FALSE)")
            print("     - numero_comprobante_factura (VARCHAR(50))")
            print("  ✅ Nuevas tablas creadas:")
            print("     - facturas (gestión de facturas)")
            print("     - items_factura (items de cada factura)")
            print("  ✅ Datos existentes actualizados")
            print("  ✅ Integridad verificada")
            
            print("\n🚀 Próximos pasos:")
            print("  1. Reiniciar la aplicación: python app.py")
            print("  2. Acceder al módulo: http://localhost:5000/facturacion/")
            print("  3. Probar la calculadora: http://localhost:5000/facturacion/calculadora")
            print("  4. Facturar tareas: http://localhost:5000/facturacion/seleccionar-tareas")
            
            return True
            
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        print("💡 Asegúrese de que está ejecutando desde el directorio raíz del proyecto")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

def rollback_migration():
    """Función para revertir la migración (usar con cuidado)"""
    
    print("⚠️  ROLLBACK: Revirtiendo migración de facturación...")
    print("🚨 ADVERTENCIA: Esto eliminará TODOS los datos de facturación")
    
    confirm = input("¿Está seguro? Escriba 'CONFIRMAR' para continuar: ")
    if confirm != 'CONFIRMAR':
        print("❌ Rollback cancelado")
        return False
    
    try:
        from app import create_app
        from models import db
        
        app = create_app()
        
        with app.app_context():
            # Eliminar tablas de facturación
            db.engine.execute("DROP TABLE IF EXISTS items_factura")
            db.engine.execute("DROP TABLE IF EXISTS facturas")
            
            # Eliminar campos de tabla tareas
            try:
                db.engine.execute("ALTER TABLE tareas DROP COLUMN IF EXISTS facturada")
                db.engine.execute("ALTER TABLE tareas DROP COLUMN IF EXISTS numero_comprobante_factura")
            except:
                pass  # Algunos motores de BD no soportan DROP COLUMN IF EXISTS
            
            print("✅ Rollback completado")
            return True
            
    except Exception as e:
        print(f"❌ Error en rollback: {e}")
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Migración del módulo de facturación')
    parser.add_argument('--rollback', action='store_true', 
                       help='Revertir la migración (ELIMINA TODOS LOS DATOS DE FACTURACIÓN)')
    
    args = parser.parse_args()
    
    if args.rollback:
        success = rollback_migration()
    else:
        success = run_migration()
    
    if success:
        print("\n✅ Operación completada exitosamente")
        sys.exit(0)
    else:
        print("\n❌ Operación falló")
        sys.exit(1)