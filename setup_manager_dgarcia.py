#!/usr/bin/env python3
"""
Script para configurar el rol manager con todos los permisos
y crear el usuario dgarcia con ese rol
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def setup_manager_role():
    """Configurar el rol manager con todos los permisos"""
    from app import create_app
    from models import db, Rol, Permiso
    
    app = create_app()
    
    with app.app_context():
        print("🛡️  Configurando rol Manager...")
        
        # Buscar o crear el rol manager
        manager_role = Rol.query.filter_by(nombre='manager').first()
        if not manager_role:
            manager_role = Rol(
                nombre='manager',
                descripcion='Manager con todos los permisos del sistema',
                activo=True
            )
            db.session.add(manager_role)
            print("  ✅ Rol 'manager' creado")
        else:
            print("  ℹ️  Rol 'manager' ya existe, actualizando permisos...")
        
        # Obtener todos los permisos
        todos_permisos = Permiso.query.all()
        
        # Asignar todos los permisos al rol manager
        manager_role.permisos = todos_permisos
        
        db.session.commit()
        
        print(f"  ✅ Asignados {len(todos_permisos)} permisos al rol 'manager'")
        print("  📋 Permisos incluidos:")
        for permiso in todos_permisos:
            print(f"    - {permiso.nombre}: {permiso.descripcion}")
        
        return manager_role

def create_dgarcia_user():
    """Crear el usuario dgarcia con rol manager"""
    from app import create_app
    from models import db, Usuario, Rol
    
    app = create_app()
    
    with app.app_context():
        print("\n👤 Creando usuario dgarcia...")
        
        # Verificar si el usuario ya existe
        existing_user = Usuario.query.filter_by(username='dgarcia').first()
        if existing_user:
            print("  ℹ️  Usuario 'dgarcia' ya existe, actualizando roles...")
            usuario = existing_user
        else:
            # Crear nuevo usuario
            usuario = Usuario(
                username='dgarcia',
                email='dgarcia@empresa.com',
                nombre='Daniel',
                apellido='García',
                activo=True
            )
            usuario.set_password('admin')  # Contraseña inicial
            db.session.add(usuario)
            print("  ✅ Usuario 'dgarcia' creado")
        
        # Asignar rol manager
        manager_role = Rol.query.filter_by(nombre='manager').first()
        if manager_role:
            # Limpiar roles existentes y asignar solo manager
            usuario.roles = [manager_role]
            print("  ✅ Rol 'manager' asignado a 'dgarcia'")
        else:
            print("  ❌ Error: Rol 'manager' no encontrado")
            return None
        
        db.session.commit()
        
        print("  📧 Email: dgarcia@empresa.com")
        print("  🔑 Contraseña inicial: admin")
        print("  🛡️  Roles: manager (todos los permisos)")
        
        return usuario

def verify_setup():
    """Verificar que la configuración sea correcta"""
    from app import create_app
    from models import Usuario, Rol
    
    app = create_app()
    
    with app.app_context():
        print("\n🔍 Verificando configuración...")
        
        # Verificar usuario dgarcia
        dgarcia = Usuario.query.filter_by(username='dgarcia').first()
        if not dgarcia:
            print("  ❌ Usuario 'dgarcia' no encontrado")
            return False
        
        print(f"  ✅ Usuario: {dgarcia.username}")
        print(f"  ✅ Email: {dgarcia.email}")
        print(f"  ✅ Nombre: {dgarcia.nombre_completo}")
        print(f"  ✅ Estado: {'Activo' if dgarcia.activo else 'Inactivo'}")
        
        # Verificar roles
        print(f"  ✅ Roles: {[rol.nombre for rol in dgarcia.roles]}")
        
        # Verificar permisos
        permisos = dgarcia.get_permissions()
        print(f"  ✅ Permisos totales: {len(permisos)}")
        
        # Verificar rol manager
        manager_role = Rol.query.filter_by(nombre='manager').first()
        if manager_role:
            print(f"  ✅ Rol 'manager' tiene {len(manager_role.permisos)} permisos")
            print(f"  ✅ Usuarios con rol 'manager': {len(manager_role.usuarios)}")
        
        # Verificar que dgarcia tiene permisos específicos importantes
        permisos_importantes = [
            'usuario.view', 'usuario.create', 'usuario.edit',
            'empresa.view', 'empresa.create', 'empresa.edit',
            'proyecto.view', 'proyecto.create', 'proyecto.edit',
            'tarea.view', 'tarea.create', 'tarea.edit',
            'facturacion.view', 'facturacion.create', 'facturacion.edit'
        ]
        
        permisos_faltantes = []
        for permiso in permisos_importantes:
            if not dgarcia.has_permission(permiso):
                permisos_faltantes.append(permiso)
        
        if permisos_faltantes:
            print(f"  ⚠️  Permisos faltantes: {permisos_faltantes}")
            return False
        else:
            print("  ✅ Todos los permisos importantes verificados")
        
        return True

def main():
    """Función principal"""
    print("🚀 Configurando Manager y Usuario dgarcia")
    print("=" * 50)
    
    try:
        # Paso 1: Configurar rol manager
        manager_role = setup_manager_role()
        if not manager_role:
            print("❌ Error configurando rol manager")
            return False
        
        # Paso 2: Crear usuario dgarcia
        dgarcia_user = create_dgarcia_user()
        if not dgarcia_user:
            print("❌ Error creando usuario dgarcia")
            return False
        
        # Paso 3: Verificar configuración
        if verify_setup():
            print("\n" + "=" * 50)
            print("🎉 ¡Configuración completada exitosamente!")
            print("\n📋 Resumen:")
            print("  ✅ Rol 'manager' configurado con todos los permisos")
            print("  ✅ Usuario 'dgarcia' creado y configurado")
            print("\n🔐 Credenciales de dgarcia:")
            print("  👤 Usuario: dgarcia")
            print("  🔑 Contraseña: admin")
            print("  📧 Email: dgarcia@empresa.com")
            print("\n🛡️  Permisos:")
            print("  ✅ Acceso completo a todos los módulos")
            print("  ✅ Puede gestionar usuarios (excepto eliminar admins)")
            print("  ✅ Puede gestionar empresas, proyectos, tareas")
            print("  ✅ Puede gestionar facturación y agenda")
            print("  ✅ Puede configurar integración Git")
            print("\n🚀 Próximos pasos:")
            print("  1. dgarcia puede iniciar sesión en: http://localhost:5000/auth/login")
            print("  2. Se recomienda cambiar la contraseña en el primer login")
            print("  3. dgarcia tiene permisos de manager completo")
            
            return True
        else:
            print("❌ Error en la verificación")
            return False
    
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)