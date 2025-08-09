#!/usr/bin/env python3
"""
Script de migración para agregar campos de webhook a GitRepository
Ejecutar con: python migrate_webhook_fields.py
"""

import sqlite3
import os
from datetime import datetime

def migrate_database():
    """Migra la base de datos agregando los campos de webhook"""
    
    # Ruta a la base de datos
    db_path = os.path.join('instance', 'app.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Error: No se encontró la base de datos en {db_path}")
        return False
    
    try:
        # Conectar a la base de datos
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔄 Iniciando migración de campos de webhook...")
        
        # Verificar si la tabla git_repositories existe
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='git_repositories'
        """)
        
        if not cursor.fetchone():
            print("❌ Error: La tabla git_repositories no existe")
            return False
        
        # Verificar si los campos ya existen
        cursor.execute("PRAGMA table_info(git_repositories)")
        columns = [column[1] for column in cursor.fetchall()]
        
        fields_to_add = []
        if 'webhook_activo' not in columns:
            fields_to_add.append('webhook_activo')
        if 'fecha_ultimo_webhook' not in columns:
            fields_to_add.append('fecha_ultimo_webhook')
        
        if not fields_to_add:
            print("✅ Los campos de webhook ya existen en la base de datos")
            return True
        
        # Agregar campo webhook_activo si no existe
        if 'webhook_activo' in fields_to_add:
            print("📝 Agregando campo webhook_activo...")
            cursor.execute("""
                ALTER TABLE git_repositories 
                ADD COLUMN webhook_activo BOOLEAN DEFAULT 0
            """)
            
            # Actualizar registros existentes
            cursor.execute("""
                UPDATE git_repositories 
                SET webhook_activo = 0 
                WHERE webhook_activo IS NULL
            """)
            print("✅ Campo webhook_activo agregado exitosamente")
        
        # Agregar campo fecha_ultimo_webhook si no existe
        if 'fecha_ultimo_webhook' in fields_to_add:
            print("📝 Agregando campo fecha_ultimo_webhook...")
            cursor.execute("""
                ALTER TABLE git_repositories 
                ADD COLUMN fecha_ultimo_webhook DATETIME
            """)
            print("✅ Campo fecha_ultimo_webhook agregado exitosamente")
        
        # Confirmar cambios
        conn.commit()
        
        # Verificar que los campos se agregaron correctamente
        cursor.execute("PRAGMA table_info(git_repositories)")
        columns_after = [column[1] for column in cursor.fetchall()]
        
        print("\n📊 Estructura actualizada de la tabla git_repositories:")
        for column in columns_after:
            if column in ['webhook_activo', 'fecha_ultimo_webhook']:
                print(f"   ✅ {column} (NUEVO)")
            else:
                print(f"   📋 {column}")
        
        # Mostrar estadísticas
        cursor.execute("SELECT COUNT(*) FROM git_repositories")
        total_repos = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM git_repositories WHERE webhook_activo = 1")
        active_webhooks = cursor.fetchone()[0]
        
        print(f"\n📈 Estadísticas:")
        print(f"   📁 Total repositorios: {total_repos}")
        print(f"   🔗 Webhooks activos: {active_webhooks}")
        
        print(f"\n🎉 Migración completada exitosamente!")
        print(f"⏰ Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error de base de datos: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False
    finally:
        if conn:
            conn.close()

def rollback_migration():
    """Revierte la migración eliminando los campos de webhook"""
    
    db_path = os.path.join('instance', 'app.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Error: No se encontró la base de datos en {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔄 Iniciando rollback de migración...")
        
        # SQLite no soporta DROP COLUMN directamente, necesitamos recrear la tabla
        print("⚠️  Nota: SQLite requiere recrear la tabla para eliminar columnas")
        print("🔄 Creando respaldo de datos...")
        
        # Crear tabla temporal con la estructura original
        cursor.execute("""
            CREATE TABLE git_repositories_backup AS 
            SELECT id, nombre, propietario, repositorio, tipo, url_base, 
                   token_acceso, activo, fecha_ultima_sync, fecha_creacion, 
                   fecha_actualizacion, proyecto_id
            FROM git_repositories
        """)
        
        # Eliminar tabla original
        cursor.execute("DROP TABLE git_repositories")
        
        # Recrear tabla con estructura original
        cursor.execute("""
            CREATE TABLE git_repositories (
                id INTEGER PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                propietario VARCHAR(100) NOT NULL,
                repositorio VARCHAR(100) NOT NULL,
                tipo VARCHAR(20) NOT NULL,
                url_base VARCHAR(200),
                token_acceso VARCHAR(200),
                activo BOOLEAN DEFAULT 1,
                fecha_ultima_sync DATETIME,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP,
                proyecto_id INTEGER NOT NULL,
                FOREIGN KEY (proyecto_id) REFERENCES proyectos(id)
            )
        """)
        
        # Restaurar datos
        cursor.execute("""
            INSERT INTO git_repositories 
            SELECT * FROM git_repositories_backup
        """)
        
        # Eliminar tabla temporal
        cursor.execute("DROP TABLE git_repositories_backup")
        
        conn.commit()
        print("✅ Rollback completado exitosamente")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error de base de datos durante rollback: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado durante rollback: {e}")
        return False
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    import sys
    
    print("🚀 Script de Migración - Campos de Webhook")
    print("=" * 50)
    
    if len(sys.argv) > 1 and sys.argv[1] == "rollback":
        print("⚠️  ROLLBACK: Eliminando campos de webhook...")
        if input("¿Estás seguro? (s/N): ").lower() == 's':
            rollback_migration()
        else:
            print("❌ Rollback cancelado")
    else:
        print("📝 Agregando campos de webhook a GitRepository...")
        migrate_database()
    
    print("\n" + "=" * 50)
    print("✨ Script finalizado")