#!/usr/bin/env python3
"""
Script de migración para agregar el módulo de documentación
Crea las tablas necesarias y los permisos básicos
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def create_documentacion_tables():
    """Crear las tablas del módulo de documentación"""
    try:
        from app import create_app
        from models import db
        
        app = create_app()
        
        with app.app_context():
            # Crear todas las tablas
            db.create_all()
            print("✓ Tablas de documentación creadas exitosamente")
            
    except Exception as e:
        print(f"✗ Error al crear tablas: {e}")
        return False
    
    return True

def create_documentacion_permissions():
    """Crear los permisos básicos para el módulo de documentación"""
    try:
        from app import create_app
        from models import db, Permiso, Rol
        
        app = create_app()
        
        with app.app_context():
            # Permisos para documentación
            permisos_documentacion = [
                {
                    'nombre': 'documentacion.view',
                    'descripcion': 'Ver documentos públicos y propios',
                    'modulo': 'documentacion',
                    'accion': 'view'
                },
                {
                    'nombre': 'documentacion.view_all',
                    'descripcion': 'Ver todos los documentos (incluidos privados)',
                    'modulo': 'documentacion',
                    'accion': 'view_all'
                },
                {
                    'nombre': 'documentacion.create',
                    'descripcion': 'Crear documentos',
                    'modulo': 'documentacion',
                    'accion': 'create'
                },
                {
                    'nombre': 'documentacion.edit',
                    'descripcion': 'Editar documentos propios',
                    'modulo': 'documentacion',
                    'accion': 'edit'
                },
                {
                    'nombre': 'documentacion.edit_all',
                    'descripcion': 'Editar todos los documentos',
                    'modulo': 'documentacion',
                    'accion': 'edit_all'
                },
                {
                    'nombre': 'documentacion.delete',
                    'descripcion': 'Eliminar documentos propios',
                    'modulo': 'documentacion',
                    'accion': 'delete'
                },
                {
                    'nombre': 'documentacion.delete_all',
                    'descripcion': 'Eliminar todos los documentos',
                    'modulo': 'documentacion',
                    'accion': 'delete_all'
                },
                {
                    'nombre': 'documentacion.manage_categories',
                    'descripcion': 'Gestionar categorías de documentación',
                    'modulo': 'documentacion',
                    'accion': 'manage_categories'
                },
                {
                    'nombre': 'documentacion.manage_tags',
                    'descripcion': 'Gestionar tags de documentación',
                    'modulo': 'documentacion',
                    'accion': 'manage_tags'
                }
            ]
            
            permisos_creados = []
            for permiso_data in permisos_documentacion:
                permiso_existente = Permiso.query.filter_by(nombre=permiso_data['nombre']).first()
                if not permiso_existente:
                    permiso = Permiso(**permiso_data)
                    db.session.add(permiso)
                    permisos_creados.append(permiso_data['nombre'])
            
            db.session.commit()
            
            if permisos_creados:
                print(f"✓ Permisos creados: {', '.join(permisos_creados)}")
            else:
                print("✓ Todos los permisos ya existían")
                
    except Exception as e:
        print(f"✗ Error al crear permisos: {e}")
        return False
    
    return True

def assign_permissions_to_roles():
    """Asignar permisos a roles existentes"""
    try:
        from app import create_app
        from models import db, Permiso, Rol
        
        app = create_app()
        
        with app.app_context():
            # Obtener roles
            admin_role = Rol.query.filter_by(nombre='admin').first()
            manager_role = Rol.query.filter_by(nombre='manager').first()
            user_role = Rol.query.filter_by(nombre='user').first()
            
            # Permisos para admin (todos)
            if admin_role:
                permisos_admin = Permiso.query.filter(Permiso.modulo == 'documentacion').all()
                for permiso in permisos_admin:
                    if permiso not in admin_role.permisos:
                        admin_role.permisos.append(permiso)
                print("✓ Permisos de documentación asignados al rol admin")
            
            # Permisos para manager (gestión completa excepto eliminar todo)
            if manager_role:
                permisos_manager = [
                    'documentacion.view',
                    'documentacion.view_all',
                    'documentacion.create',
                    'documentacion.edit',
                    'documentacion.edit_all',
                    'documentacion.delete',
                    'documentacion.manage_categories',
                    'documentacion.manage_tags'
                ]
                for nombre_permiso in permisos_manager:
                    permiso = Permiso.query.filter_by(nombre=nombre_permiso).first()
                    if permiso and permiso not in manager_role.permisos:
                        manager_role.permisos.append(permiso)
                print("✓ Permisos de documentación asignados al rol manager")
            
            # Permisos para user (básicos)
            if user_role:
                permisos_user = [
                    'documentacion.view',
                    'documentacion.create',
                    'documentacion.edit',
                    'documentacion.delete'
                ]
                for nombre_permiso in permisos_user:
                    permiso = Permiso.query.filter_by(nombre=nombre_permiso).first()
                    if permiso and permiso not in user_role.permisos:
                        user_role.permisos.append(permiso)
                print("✓ Permisos de documentación asignados al rol user")
            
            db.session.commit()
            
    except Exception as e:
        print(f"✗ Error al asignar permisos a roles: {e}")
        return False
    
    return True

def create_sample_categories():
    """Crear categorías de ejemplo"""
    try:
        from app import create_app
        from models import db, CategoriaDocumento
        
        app = create_app()
        
        with app.app_context():
            categorias_ejemplo = [
                {
                    'nombre': 'Tutoriales',
                    'descripcion': 'Guías paso a paso y tutoriales',
                    'color': '#28a745',
                    'icono': 'fas fa-graduation-cap',
                    'orden': 1
                },
                {
                    'nombre': 'API Documentation',
                    'descripcion': 'Documentación de APIs y servicios',
                    'color': '#007bff',
                    'icono': 'fas fa-code',
                    'orden': 2
                },
                {
                    'nombre': 'Configuración',
                    'descripcion': 'Guías de configuración y setup',
                    'color': '#ffc107',
                    'icono': 'fas fa-cogs',
                    'orden': 3
                },
                {
                    'nombre': 'Troubleshooting',
                    'descripcion': 'Solución de problemas comunes',
                    'color': '#dc3545',
                    'icono': 'fas fa-tools',
                    'orden': 4
                },
                {
                    'nombre': 'Políticas',
                    'descripcion': 'Políticas y procedimientos',
                    'color': '#6f42c1',
                    'icono': 'fas fa-gavel',
                    'orden': 5
                }
            ]
            
            categorias_creadas = []
            for categoria_data in categorias_ejemplo:
                categoria_existente = CategoriaDocumento.query.filter_by(nombre=categoria_data['nombre']).first()
                if not categoria_existente:
                    categoria = CategoriaDocumento(**categoria_data)
                    db.session.add(categoria)
                    categorias_creadas.append(categoria_data['nombre'])
            
            db.session.commit()
            
            if categorias_creadas:
                print(f"✓ Categorías de ejemplo creadas: {', '.join(categorias_creadas)}")
            else:
                print("✓ Las categorías de ejemplo ya existían")
                
    except Exception as e:
        print(f"✗ Error al crear categorías de ejemplo: {e}")
        return False
    
    return True

def create_sample_tags():
    """Crear tags de ejemplo"""
    try:
        from app import create_app
        from models import db, Tag
        
        app = create_app()
        
        with app.app_context():
            tags_ejemplo = [
                {'nombre': 'beginner', 'descripcion': 'Contenido para principiantes', 'color': '#28a745'},
                {'nombre': 'advanced', 'descripcion': 'Contenido avanzado', 'color': '#dc3545'},
                {'nombre': 'api', 'descripcion': 'Relacionado con APIs', 'color': '#007bff'},
                {'nombre': 'tutorial', 'descripcion': 'Tutorial paso a paso', 'color': '#17a2b8'},
                {'nombre': 'configuration', 'descripcion': 'Configuración del sistema', 'color': '#ffc107'},
                {'nombre': 'security', 'descripcion': 'Temas de seguridad', 'color': '#6f42c1'},
                {'nombre': 'deployment', 'descripcion': 'Despliegue y producción', 'color': '#fd7e14'},
                {'nombre': 'troubleshooting', 'descripcion': 'Solución de problemas', 'color': '#e83e8c'}
            ]
            
            tags_creados = []
            for tag_data in tags_ejemplo:
                tag_existente = Tag.query.filter_by(nombre=tag_data['nombre']).first()
                if not tag_existente:
                    tag = Tag(**tag_data)
                    db.session.add(tag)
                    tags_creados.append(tag_data['nombre'])
            
            db.session.commit()
            
            if tags_creados:
                print(f"✓ Tags de ejemplo creados: {', '.join(tags_creados)}")
            else:
                print("✓ Los tags de ejemplo ya existían")
                
    except Exception as e:
        print(f"✗ Error al crear tags de ejemplo: {e}")
        return False
    
    return True

def main():
    """Función principal de migración"""
    print("=== Migración del Módulo de Documentación ===")
    print()
    
    # Paso 1: Crear tablas
    print("1. Creando tablas de documentación...")
    if not create_documentacion_tables():
        print("✗ Falló la creación de tablas. Abortando migración.")
        return False
    
    # Paso 2: Crear permisos
    print("\n2. Creando permisos de documentación...")
    if not create_documentacion_permissions():
        print("✗ Falló la creación de permisos. Continuando...")
    
    # Paso 3: Asignar permisos a roles
    print("\n3. Asignando permisos a roles...")
    if not assign_permissions_to_roles():
        print("✗ Falló la asignación de permisos. Continuando...")
    
    # Paso 4: Crear categorías de ejemplo
    print("\n4. Creando categorías de ejemplo...")
    if not create_sample_categories():
        print("✗ Falló la creación de categorías. Continuando...")
    
    # Paso 5: Crear tags de ejemplo
    print("\n5. Creando tags de ejemplo...")
    if not create_sample_tags():
        print("✗ Falló la creación de tags. Continuando...")
    
    print("\n=== Migración completada ===")
    print("El módulo de documentación ha sido instalado exitosamente.")
    print("Puedes acceder a él desde el menú 'Documentación' en la aplicación.")
    
    return True

if __name__ == '__main__':
    main()