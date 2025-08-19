#!/usr/bin/env python3
"""
Script de migración para agregar la columna avatar a la tabla usuarios
"""

import sys
import os
import sqlite3

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def add_avatar_column():
    """Agregar columna avatar a la tabla usuarios usando SQL directo"""
    try:
        # Conectar directamente a la base de datos SQLite
        db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'app.db')
        
        if not os.path.exists(db_path):
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app.db')
        
        print(f"Conectando a base de datos: {db_path}")
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Verificar si la columna ya existe
        cursor.execute("PRAGMA table_info(usuarios)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'avatar' in columns:
            print("✓ La columna 'avatar' ya existe en la tabla usuarios")
            conn.close()
            return True
        
        # Agregar la columna avatar
        cursor.execute("ALTER TABLE usuarios ADD COLUMN avatar VARCHAR(255)")
        conn.commit()
        
        print("✓ Columna 'avatar' agregada exitosamente a la tabla usuarios")
        
        # Verificar que se agregó correctamente
        cursor.execute("PRAGMA table_info(usuarios)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'avatar' in columns:
            print("✓ Verificación exitosa: columna 'avatar' presente")
        else:
            print("✗ Error: columna 'avatar' no se agregó correctamente")
            conn.close()
            return False
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Error al agregar columna avatar: {e}")
        return False

def create_avatars_directory():
    """Crear directorio para avatars si no existe"""
    try:
        avatars_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'avatars')
        if not os.path.exists(avatars_dir):
            os.makedirs(avatars_dir)
            print("✓ Directorio static/avatars creado")
        else:
            print("✓ Directorio static/avatars ya existe")
        return True
    except Exception as e:
        print(f"✗ Error al crear directorio avatars: {e}")
        return False

def main():
    """Función principal de migración"""
    print("=== Migración: Agregar Columna Avatar ===")
    print()
    
    # Paso 1: Agregar columna avatar
    print("1. Agregando columna avatar a usuarios...")
    if not add_avatar_column():
        print("✗ Falló la migración de la columna avatar.")
        return False
    
    # Paso 2: Crear directorio de avatars
    print("\n2. Creando directorio de avatars...")
    if not create_avatars_directory():
        print("✗ Falló la creación del directorio.")
        return False
    
    print("\n=== Migración completada exitosamente ===")
    print("La columna avatar ha sido agregada a la tabla usuarios.")
    print("Los usuarios pueden ahora subir avatars personalizados.")
    
    return True

if __name__ == '__main__':
    main()