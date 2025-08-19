#!/usr/bin/env python3
"""
Script de migración para agregar el campo avatar al modelo Usuario
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def add_avatar_field():
    """Agregar campo avatar a la tabla usuarios"""
    try:
        from app import create_app
        from models import db
        
        app = create_app()
        
        with app.app_context():
            # Crear todas las tablas (esto agregará la nueva columna)
            db.create_all()
            print("✓ Campo avatar agregado a la tabla usuarios")
            
    except Exception as e:
        print(f"✗ Error al agregar campo avatar: {e}")
        return False
    
    return True

def create_avatars_directory():
    """Crear directorio para avatars si no existe"""
    try:
        import os
        avatars_dir = os.path.join('static', 'avatars')
        if not os.path.exists(avatars_dir):
            os.makedirs(avatars_dir)
            print("✓ Directorio static/avatars creado")
        else:
            print("✓ Directorio static/avatars ya existe")
            
    except Exception as e:
        print(f"✗ Error al crear directorio avatars: {e}")
        return False
    
    return True

def main():
    """Función principal de migración"""
    print("=== Migración: Agregar Avatar a Usuarios ===")
    print()
    
    # Paso 1: Agregar campo avatar
    print("1. Agregando campo avatar a usuarios...")
    if not add_avatar_field():
        print("✗ Falló la migración del campo avatar.")
        return False
    
    # Paso 2: Crear directorio de avatars
    print("\n2. Creando directorio de avatars...")
    if not create_avatars_directory():
        print("✗ Falló la creación del directorio.")
        return False
    
    print("\n=== Migración completada ===")
    print("El campo avatar ha sido agregado exitosamente.")
    print("Los usuarios pueden ahora subir avatars personalizados.")
    
    return True

if __name__ == '__main__':
    main()