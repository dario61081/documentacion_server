#!/usr/bin/env python3
"""
Script completo de migración para el sistema de usuarios y roles
Ejecutar con: python migrations/migrate_usuarios_roles.py

Este script:
1. Crea las tablas de usuarios, roles y permisos
2. Crea los permisos básicos del sistema
3. Crea roles predefinidos (admin, manager, usuario)
4. Crea el usuario administrador inicial
5. Verifica la integridad de los cambios
"""

import sys
import os
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def create_default_permissions():
    """Crea los permisos básicos del sistema"""
    from models import Permiso
    
    permisos_base = [
        # Permisos de usuarios
        ('usuario.view', 'Ver usuarios', 'usuario', 'view'),
        ('usuario.create', 'Crear usuarios', 'usuario', 'create'),
        ('usuario.edit', 'Editar usuarios', 'usuario', 'edit'),
        ('usuario.delete', 'Eliminar usuarios', 'usuario', 'delete'),
        
        # Permisos de roles
        ('rol.view', 'Ver roles', 'rol', 'view'),
        ('rol.create', 'Crear roles', 'rol', 'create'),
        ('rol.edit', 'Editar roles', 'rol', 'edit'),
        ('rol.delete', 'Eliminar roles', 'rol', 'delete'),
        
        # Permisos de permisos
        ('permiso.view', 'Ver permisos', 'permiso', 'view'),
        
        # Permisos de empresas
        ('empresa.view', 'Ver empresas', 'empresa', 'view'),
        ('empresa.create', 'Crear empresas', 'empresa', 'create'),
        ('empresa.edit', 'Editar empresas', 'empresa', 'edit'),
        ('empresa.delete', 'Eliminar empresas', 'empresa', 'delete'),
        
        # Permisos de proyectos
        ('proyecto.view', 'Ver proyectos', 'proyecto', 'view'),
        ('proyecto.create', 'Crear proyectos', 'proyecto', 'create'),
        ('proyecto.edit', 'Editar proyectos', 'proyecto', 'edit'),
        ('proyecto.delete', 'Eliminar proyectos', 'proyecto', 'delete'),
        
        # Permisos de tareas
        ('tarea.view', 'Ver tareas', 'tarea', 'view'),
        ('tarea.create', 'Crear tareas', 'tarea', 'create'),
        ('tarea.edit', 'Editar tareas', 'tarea', 'edit'),
        ('tarea.delete', 'Eliminar tareas', 'tarea', 'delete'),
        
        # Permisos de agenda
        ('agenda.view', 'Ver agenda', 'agenda', 'view'),
        ('agenda.create', 'Crear eventos', 'agenda', 'create'),
        ('agenda.edit', 'Editar eventos', 'agenda', 'edit'),
        ('agenda.delete', 'Eliminar eventos', 'agenda', 'delete'),
        
        # Permisos de Git
        ('git.view', 'Ver integración Git', 'git', 'view'),
        ('git.create', 'Crear repositorios Git', 'git', 'create'),
        ('git.edit', 'Editar configuración Git', 'git', 'edit'),
        ('git.delete', 'Eliminar repositorios Git', 'git', 'delete'),
        
        # Permisos de facturación
        ('facturacion.view', 'Ver facturas', 'facturacion', 'view'),
        ('facturacion.create', 'Crear facturas', 'facturacion', 'create'),
        ('facturacion.edit', 'Editar facturas', 'facturacion', 'edit'),
        ('facturacion.delete', 'Eliminar facturas', 'facturacion', 'delete'),
        
        # Permisos del dashboard
        ('dashboard.view', 'Ver dashboard', 'dashboard', 'view'),
    ]
    
    permisos_creados = []
    for nombre, descripcion, modulo, accion in permisos_base:
        permiso_existente = Permiso.query.filter_by(nombre=nombre).first()
        if not permiso_existente:
            permiso = Permiso(
                nombre=nombre,
                descripcion=descripcion,
                modulo=modulo,
                accion=accion
            )
            permisos_creados.append(permiso)
    
    return permisos_creados

def create_default_roles():
    """Crea los roles predefinidos del sistema"""
    from models import Rol, Permiso
    
    # Rol Administrador - Todos los permisos
    admin_role = Rol.query.filter_by(nombre='admin').first()
    if not admin_role:
        admin_role = Rol(
            nombre='admin',
            descripcion='Administrador del sistema con acceso completo',
            activo=True
        )
        # Asignar todos los permisos
        todos_permisos = Permiso.query.all()
        admin_role.permisos = todos_permisos
    
    # Rol Manager - Todos los permisos (como admin pero diferente nombre)
    manager_role = Rol.query.filter_by(nombre='manager').first()
    if not manager_role:
        manager_role = Rol(
            nombre='manager',
            descripcion='Manager con todos los permisos del sistema',
            activo=True
        )
        # Asignar todos los permisos al manager
        todos_permisos = Permiso.query.all()
        manager_role.permisos = todos_permisos
    
    # Rol Usuario - Permisos básicos de visualización
    usuario_role = Rol.query.filter_by(nombre='usuario').first()
    if not usuario_role:
        usuario_role = Rol(
            nombre='usuario',
            descripcion='Usuario básico con permisos de visualización',
            activo=True
        )
        # Permisos básicos para usuario
        permisos_usuario = [
            'dashboard.view', 'empresa.view', 'proyecto.view', 'tarea.view',
            'agenda.view', 'git.view', 'facturacion.view'
        ]
        permisos_obj = Permiso.query.filter(Permiso.nombre.in_(permisos_usuario)).all()
        usuario_role.permisos = permisos_obj
    
    return [admin_role, manager_role, usuario_role]

def create_admin_user():
    """Crea el usuario administrador inicial"""
    from models import Usuario, Rol
    
    admin_user = Usuario.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = Usuario(
            username='admin',
            email='admin@sistema.com',
            nombre='Administrador',
            apellido='Sistema',
            activo=True
        )
        admin_user.set_password('admin')  # Contraseña inicial
        
        # Asignar rol de administrador
        admin_role = Rol.query.filter_by(nombre='admin').first()
        if admin_role:
            admin_user.roles.append(admin_role)
    
    return admin_user

def run_migration():
    """Ejecuta la migración completa del sistema de usuarios y roles"""
    
    print("🚀 Iniciando migración del sistema de usuarios y roles...")
    print(f"📅 Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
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
            
            # Paso 1: Crear tablas
            print("\n📝 Paso 1: Creando tablas del sistema de usuarios...")
            
            try:
                # Crear todas las tablas (solo creará las que no existen)
                db.create_all()
                print("  ✅ Tablas de usuarios y roles creadas/verificadas")
                
                # Verificar que las tablas existen
                result = db.engine.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_name IN ('usuarios', 'roles', 'permisos', 'usuario_roles', 'rol_permisos')
                """)
                tablas_existentes = [row[0] for row in result]
                
                tablas_requeridas = ['usuarios', 'roles', 'permisos', 'usuario_roles', 'rol_permisos']
                tablas_faltantes = [t for t in tablas_requeridas if t not in tablas_existentes]
                
                if tablas_faltantes:
                    print(f"  ⚠️  Tablas faltantes: {tablas_faltantes}")
                else:
                    print("  ✅ Todas las tablas requeridas están presentes")
                
            except Exception as e:
                print(f"  ❌ Error creando tablas: {e}")
                return False
            
            # Paso 2: Crear permisos
            print("\n📝 Paso 2: Creando permisos del sistema...")
            
            try:
                permisos_nuevos = create_default_permissions()
                
                if permisos_nuevos:
                    for permiso in permisos_nuevos:
                        db.session.add(permiso)
                    db.session.flush()
                    print(f"  ✅ {len(permisos_nuevos)} permisos creados")
                else:
                    print("  ℹ️  Todos los permisos ya existen")
                
                # Contar permisos totales
                total_permisos = db.session.query(db.func.count()).select_from(db.session.query(db.text('*')).select_from(db.text('permisos')).subquery()).scalar()
                print(f"  📊 Total de permisos en el sistema: {total_permisos}")
                
            except Exception as e:
                print(f"  ❌ Error creando permisos: {e}")
                db.session.rollback()
                return False
            
            # Paso 3: Crear roles
            print("\n📝 Paso 3: Creando roles predefinidos...")
            
            try:
                roles_nuevos = create_default_roles()
                
                roles_creados = 0
                for rol in roles_nuevos:
                    if not db.session.query(db.exists().where(db.text(f"roles.nombre = '{rol.nombre}'"))).scalar():
                        db.session.add(rol)
                        roles_creados += 1
                
                if roles_creados > 0:
                    db.session.flush()
                    print(f"  ✅ {roles_creados} roles creados")
                else:
                    print("  ℹ️  Todos los roles ya existen")
                
                # Mostrar roles y sus permisos
                from models import Rol
                roles = Rol.query.all()
                for rol in roles:
                    print(f"    - {rol.nombre}: {len(rol.permisos)} permisos")
                
            except Exception as e:
                print(f"  ❌ Error creando roles: {e}")
                db.session.rollback()
                return False
            
            # Paso 4: Crear usuario administrador
            print("\n📝 Paso 4: Creando usuario administrador...")
            
            try:
                admin_user = create_admin_user()
                
                from models import Usuario
                admin_existente = Usuario.query.filter_by(username='admin').first()
                if not admin_existente:
                    db.session.add(admin_user)
                    db.session.flush()
                    print("  ✅ Usuario administrador creado")
                    print("    - Usuario: admin")
                    print("    - Contraseña: admin")
                    print("    - Email: admin@sistema.com")
                else:
                    print("  ℹ️  Usuario administrador ya existe")
                
            except Exception as e:
                print(f"  ❌ Error creando usuario administrador: {e}")
                db.session.rollback()
                return False
            
            # Paso 5: Confirmar cambios
            print("\n📝 Paso 5: Confirmando cambios...")
            
            try:
                db.session.commit()
                print("  ✅ Todos los cambios confirmados en la base de datos")
                
            except Exception as e:
                print(f"  ❌ Error confirmando cambios: {e}")
                db.session.rollback()
                return False
            
            # Paso 6: Verificar integridad
            print("\n📝 Paso 6: Verificando integridad del sistema...")
            
            try:
                from models import Usuario, Rol, Permiso
                
                # Contar registros
                total_usuarios = Usuario.query.count()
                total_roles = Rol.query.count()
                total_permisos = Permiso.query.count()
                
                print(f"  📊 Estadísticas finales:")
                print(f"    - Usuarios: {total_usuarios}")
                print(f"    - Roles: {total_roles}")
                print(f"    - Permisos: {total_permisos}")
                
                # Verificar usuario admin
                admin = Usuario.query.filter_by(username='admin').first()
                if admin and admin.has_role('admin'):
                    print(f"  ✅ Usuario administrador verificado")
                    print(f"    - Roles: {[r.nombre for r in admin.roles]}")
                    print(f"    - Permisos: {len(admin.get_permissions())}")
                else:
                    print(f"  ❌ Error en configuración del usuario administrador")
                    return False
                
            except Exception as e:
                print(f"  ❌ Error en verificación: {e}")
                return False
            
            print("\n" + "=" * 70)
            print("🎉 ¡Migración completada exitosamente!")
            print("\n📋 Resumen de cambios:")
            print("  ✅ Tablas de usuarios, roles y permisos creadas")
            print("  ✅ Permisos del sistema configurados")
            print("  ✅ Roles predefinidos creados:")
            print("     - admin: Acceso completo al sistema")
            print("     - manager: Gestión de contenido sin administración de usuarios")
            print("     - usuario: Permisos básicos de visualización")
            print("  ✅ Usuario administrador inicial creado")
            
            # Crear usuario dgarcia con rol manager
            print("\n📝 Paso 7: Creando usuario dgarcia...")
            try:
                dgarcia_existente = Usuario.query.filter_by(username='dgarcia').first()
                if not dgarcia_existente:
                    dgarcia = Usuario(
                        username='dgarcia',
                        email='dgarcia@empresa.com',
                        nombre='Daniel',
                        apellido='García',
                        activo=True
                    )
                    dgarcia.set_password('admin')
                    
                    # Asignar rol manager
                    manager_role = Rol.query.filter_by(nombre='manager').first()
                    if manager_role:
                        dgarcia.roles.append(manager_role)
                    
                    db.session.add(dgarcia)
                    db.session.commit()
                    
                    print("  ✅ Usuario 'dgarcia' creado exitosamente")
                    print("    - Usuario: dgarcia")
                    print("    - Contraseña: admin")
                    print("    - Email: dgarcia@empresa.com")
                    print("    - Rol: manager (todos los permisos)")
                else:
                    print("  ℹ️  Usuario 'dgarcia' ya existe")
                    
            except Exception as e:
                print(f"  ⚠️  Error creando usuario dgarcia: {e}")

            print("\n🚀 Próximos pasos:")
            print("  1. Reiniciar la aplicación: python app.py")
            print("  2. Acceder al sistema: http://localhost:5000/auth/login")
            print("  3. Credenciales disponibles:")
            print("     - Admin: admin / admin")
            print("     - Manager: dgarcia / admin")
            print("  4. ¡IMPORTANTE! Cambiar las contraseñas después del primer login")
            print("  5. dgarcia tiene rol 'manager' con TODOS los permisos")
            
            return True
            
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        print("💡 Asegúrese de que está ejecutando desde el directorio raíz del proyecto")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    success = run_migration()
    
    if success:
        print("\n✅ Migración completada exitosamente")
        sys.exit(0)
    else:
        print("\n❌ Migración falló")
        sys.exit(1)