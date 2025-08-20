#!/usr/bin/env python3
"""
CLI para gestión de usuarios del Sistema de Gestión de Proyectos
Uso: python cli_usuarios.py [comando] [opciones]

Comandos disponibles:
- crear: Crear un nuevo usuario
- listar: Listar todos los usuarios
- activar: Activar un usuario
- desactivar: Desactivar un usuario
- reset-password: Resetear contraseña de un usuario
- eliminar: Eliminar un usuario
- roles: Gestionar roles de un usuario
"""

import sys
import os
import argparse
from getpass import getpass
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def setup_app():
    """Configurar la aplicación Flask"""
    from app import create_app
    from models import db
    
    app = create_app()
    return app

def crear_usuario(args):
    """Crear un nuevo usuario"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario, Rol
        
        print("Crear Nuevo Usuario")
        print("=" * 30)
        
        # Obtener datos del usuario
        username = args.username or input("Usuario: ")
        email = args.email or input("Email: ")
        nombre = args.nombre or input("Nombre: ")
        apellido = args.apellido or input("Apellido: ")
        
        # Verificar que el usuario no exista
        if Usuario.query.filter_by(username=username).first():
            print(f"Error: El usuario '{username}' ya existe")
            return False
        
        if Usuario.query.filter_by(email=email).first():
            print(f"Error: El email '{email}' ya está registrado")
            return False
        
        # Obtener contraseña
        if args.password:
            password = args.password
        else:
            password = getpass("Contraseña: ")
            password_confirm = getpass("Confirmar contraseña: ")
            if password != password_confirm:
                print("Error: Las contraseñas no coinciden")
                return False
        
        # Crear usuario
        try:
            usuario = Usuario(
                username=username,
                email=email,
                nombre=nombre,
                apellido=apellido,
                activo=True
            )
            usuario.set_password(password)
            
            # Asignar roles si se especificaron
            if args.roles:
                roles_nombres = [r.strip() for r in args.roles.split(',')]
                roles = Rol.query.filter(Rol.nombre.in_(roles_nombres)).all()
                if len(roles) != len(roles_nombres):
                    roles_encontrados = [r.nombre for r in roles]
                    roles_no_encontrados = [r for r in roles_nombres if r not in roles_encontrados]
                    print(f"Advertencia: Roles no encontrados: {roles_no_encontrados}")
                usuario.roles = roles
            else:
                # Asignar rol de usuario por defecto
                rol_usuario = Rol.query.filter_by(nombre='usuario').first()
                if rol_usuario:
                    usuario.roles.append(rol_usuario)
            
            from models import db
            db.session.add(usuario)
            db.session.commit()
            
            print(f"Usuario '{username}' creado exitosamente")
            print(f"Email: {email}")
            print(f"Nombre: {nombre} {apellido}")
            print(f"Roles: {[r.nombre for r in usuario.roles]}")
            
            return True
            
        except Exception as e:
            print(f"Error creando usuario: {e}")
            return False

def listar_usuarios(args):
    """Listar todos los usuarios"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario
        
        print("Lista de Usuarios")
        print("=" * 50)
        
        query = Usuario.query
        
        # Filtros
        if args.activo is not None:
            query = query.filter_by(activo=args.activo)
        
        if args.rol:
            from models import Rol
            query = query.join(Usuario.roles).filter(Rol.nombre == args.rol)
        
        usuarios = query.order_by(Usuario.fecha_creacion.desc()).all()
        
        if not usuarios:
            print("No hay usuarios registrados")
            return
        
        # Mostrar usuarios
        print(f"{'ID':<4} {'Usuario':<15} {'Nombre':<20} {'Email':<25} {'Estado':<8} {'Roles':<20} {'Último Login'}")
        print("-" * 110)
        
        for usuario in usuarios:
            ultimo_login = usuario.ultimo_login.strftime('%d/%m/%Y') if usuario.ultimo_login else 'Nunca'
            roles_str = ', '.join([r.nombre for r in usuario.roles])
            estado = 'Activo' if usuario.activo else 'Inactivo'
            
            print(f"{usuario.id:<4} {usuario.username:<15} {usuario.nombre_completo:<20} {usuario.email:<25} {estado:<8} {roles_str:<20} {ultimo_login}")
        
        print(f"\nTotal: {len(usuarios)} usuarios")

def cambiar_estado_usuario(args, activar=True):
    """Activar o desactivar un usuario"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario, db
        
        usuario = Usuario.query.filter_by(username=args.username).first()
        if not usuario:
            print(f"Error: Usuario '{args.username}' no encontrado")
            return False
        
        accion = "activar" if activar else "desactivar"
        
        if usuario.activo == activar:
            estado_actual = "activo" if activar else "inactivo"
            print(f"Info: El usuario '{args.username}' ya está {estado_actual}")
            return True
        
        usuario.activo = activar
        db.session.commit()
        
        estado_nuevo = "activado" if activar else "desactivado"
        print(f"Usuario '{args.username}' {estado_nuevo} exitosamente")
        return True

def reset_password(args):
    """Resetear contraseña de un usuario"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario, db
        
        usuario = Usuario.query.filter_by(username=args.username).first()
        if not usuario:
            print(f"❌ Error: Usuario '{args.username}' no encontrado")
            return False
        
        if args.password:
            nueva_password = args.password
        else:
            nueva_password = getpass("Nueva contraseña: ")
            password_confirm = getpass("Confirmar contraseña: ")
            if nueva_password != password_confirm:
                print("Error: Las contraseñas no coinciden")
                return False
        
        usuario.set_password(nueva_password)
        db.session.commit()
        
        print(f"Contraseña de '{args.username}' reseteada exitosamente")
        return True

def eliminar_usuario(args):
    """Eliminar un usuario"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario, db
        
        usuario = Usuario.query.filter_by(username=args.username).first()
        if not usuario:
            print(f"❌ Error: Usuario '{args.username}' no encontrado")
            return False
        
        if usuario.username == 'admin':
            print("Error: No se puede eliminar el usuario administrador")
            return False
        
        if not args.force:
            confirmacion = input(f"¿Está seguro de eliminar el usuario '{args.username}'? (s/N): ")
            if confirmacion.lower() != 's':
                print("Operacion cancelada")
                return False
        
        username = usuario.username
        db.session.delete(usuario)
        db.session.commit()
        
        print(f"Usuario '{username}' eliminado exitosamente")
        return True

def gestionar_roles(args):
    """Gestionar roles de un usuario"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario, Rol, db
        
        usuario = Usuario.query.filter_by(username=args.username).first()
        if not usuario:
            print(f"❌ Error: Usuario '{args.username}' no encontrado")
            return False
        
        if args.accion == 'listar':
            print(f"Roles de '{args.username}':")
            for rol in usuario.roles:
                print(f"  - {rol.nombre}: {rol.descripcion}")
            return True
        
        elif args.accion == 'agregar':
            if not args.rol:
                print("Error: Debe especificar un rol con --rol")
                return False
            
            rol = Rol.query.filter_by(nombre=args.rol).first()
            if not rol:
                print(f"Error: Rol '{args.rol}' no encontrado")
                return False
            
            if rol in usuario.roles:
                print(f"Info: El usuario '{args.username}' ya tiene el rol '{args.rol}'")
                return True
            
            usuario.roles.append(rol)
            db.session.commit()
            print(f"Rol '{args.rol}' agregado a '{args.username}'")
            return True
        
        elif args.accion == 'quitar':
            if not args.rol:
                print("❌ Error: Debe especificar un rol con --rol")
                return False
            
            rol = Rol.query.filter_by(nombre=args.rol).first()
            if not rol:
                print(f"❌ Error: Rol '{args.rol}' no encontrado")
                return False
            
            if rol not in usuario.roles:
                print(f"Info: El usuario '{args.username}' no tiene el rol '{args.rol}'")
                return True
            
            if args.rol == 'admin' and len([r for r in usuario.roles if r.nombre == 'admin']) == 1:
                # Verificar que no sea el último admin
                from models import Usuario
                otros_admins = Usuario.query.join(Usuario.roles).filter(
                    Rol.nombre == 'admin',
                    Usuario.id != usuario.id
                ).count()
                if otros_admins == 0:
                    print("Error: No se puede quitar el rol admin del ultimo administrador")
                    return False
            
            usuario.roles.remove(rol)
            db.session.commit()
            print(f"Rol '{args.rol}' quitado de '{args.username}'")
            return True

def listar_roles(args):
    """Listar todos los roles disponibles"""
    app = setup_app()
    
    with app.app_context():
        from models import Rol
        
        print("Roles Disponibles")
        print("=" * 40)
        
        roles = Rol.query.filter_by(activo=True).order_by(Rol.nombre).all()
        
        if not roles:
            print("No hay roles disponibles")
            return
        
        print(f"{'Nombre':<15} {'Descripción':<30} {'Usuarios':<8} {'Permisos'}")
        print("-" * 70)
        
        for rol in roles:
            usuarios_count = len(rol.usuarios)
            permisos_count = len(rol.permisos)
            descripcion = (rol.descripcion[:27] + '...') if rol.descripcion and len(rol.descripcion) > 30 else (rol.descripcion or '')
            
            print(f"{rol.nombre:<15} {descripcion:<30} {usuarios_count:<8} {permisos_count}")

def roles_bulk(args):
    """Asignar o quitar un rol a múltiples usuarios"""
    app = setup_app()
    
    with app.app_context():
        from models import Usuario, Rol, db
        
        if not args.rol:
            print("Error: Debe especificar un rol con --rol")
            return False
        if not args.usernames:
            print("Error: Debe especificar usuarios con --usernames (separados por coma)")
            return False
        
        rol = Rol.query.filter_by(nombre=args.rol).first()
        if not rol:
            print(f"Error: Rol '{args.rol}' no encontrado")
            return False
        
        usernames = [u.strip() for u in args.usernames.split(',') if u.strip()]
        usuarios = Usuario.query.filter(Usuario.username.in_(usernames)).all()
        encontrados = {u.username: u for u in usuarios}
        no_encontrados = [u for u in usernames if u not in encontrados]
        
        asignados, quitados, sin_cambio = [], [], []
        
        if args.accion == 'agregar':
            for username in usernames:
                user = encontrados.get(username)
                if not user:
                    continue
                if rol in user.roles:
                    sin_cambio.append(username)
                else:
                    user.roles.append(rol)
                    asignados.append(username)
            if asignados:
                db.session.commit()
            print(f"Agregados al rol '{rol.nombre}': {', '.join(asignados) if asignados else 'ninguno'}")
            if sin_cambio:
                print(f"Ya tenian el rol: {', '.join(sin_cambio)}")
        elif args.accion == 'quitar':
            # Salvaguarda: no dejar al sistema sin administradores
            if rol.nombre == 'admin':
                total_admins = Usuario.query.join(Usuario.roles).filter(Rol.nombre == 'admin').count()
                candidatos_quitar = [u for u in usuarios if any(r.nombre == 'admin' for r in u.roles)]
                if total_admins - len(candidatos_quitar) <= 0:
                    print("Error: No se puede quitar 'admin' de todos los administradores (dejaria 0)")
                    return False
            for username in usernames:
                user = encontrados.get(username)
                if not user:
                    continue
                if rol in user.roles:
                    user.roles.remove(rol)
                    quitados.append(username)
                else:
                    sin_cambio.append(username)
            if quitados:
                db.session.commit()
            print(f"Quitados del rol '{rol.nombre}': {', '.join(quitados) if quitados else 'ninguno'}")
            if sin_cambio:
                print(f"No tenian el rol: {', '.join(sin_cambio)}")
        
        if no_encontrados:
            print(f"Usuarios no encontrados: {', '.join(no_encontrados)}")
        return True

def main():
    """Función principal del CLI"""
    parser = argparse.ArgumentParser(
        description='CLI para gestión de usuarios del Sistema de Gestión de Proyectos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python cli_usuarios.py crear --username juan --email juan@email.com --nombre Juan --apellido Pérez
  python cli_usuarios.py listar
  python cli_usuarios.py listar --activo true --rol admin
  python cli_usuarios.py activar --username juan
  python cli_usuarios.py reset-password --username juan
  python cli_usuarios.py roles --username juan --accion listar
  python cli_usuarios.py roles --username juan --accion agregar --rol manager
  python cli_usuarios.py roles-bulk --accion agregar --rol manager --usernames "juan, maria"
        """
    )
    
    subparsers = parser.add_subparsers(dest='comando', help='Comandos disponibles')
    
    # Comando crear
    parser_crear = subparsers.add_parser('crear', help='Crear un nuevo usuario')
    parser_crear.add_argument('--username', help='Nombre de usuario')
    parser_crear.add_argument('--email', help='Email del usuario')
    parser_crear.add_argument('--nombre', help='Nombre del usuario')
    parser_crear.add_argument('--apellido', help='Apellido del usuario')
    parser_crear.add_argument('--password', help='Contraseña (si no se especifica, se pedirá)')
    parser_crear.add_argument('--roles', help='Roles separados por coma (ej: admin,manager)')
    
    # Comando listar
    parser_listar = subparsers.add_parser('listar', help='Listar usuarios')
    parser_listar.add_argument('--activo', type=bool, help='Filtrar por estado activo (true/false)')
    parser_listar.add_argument('--rol', help='Filtrar por rol')
    
    # Comando activar
    parser_activar = subparsers.add_parser('activar', help='Activar un usuario')
    parser_activar.add_argument('--username', required=True, help='Nombre de usuario')
    
    # Comando desactivar
    parser_desactivar = subparsers.add_parser('desactivar', help='Desactivar un usuario')
    parser_desactivar.add_argument('--username', required=True, help='Nombre de usuario')
    
    # Comando reset-password
    parser_reset = subparsers.add_parser('reset-password', help='Resetear contraseña')
    parser_reset.add_argument('--username', required=True, help='Nombre de usuario')
    parser_reset.add_argument('--password', help='Nueva contraseña (si no se especifica, se pedirá)')
    
    # Comando eliminar
    parser_eliminar = subparsers.add_parser('eliminar', help='Eliminar un usuario')
    parser_eliminar.add_argument('--username', required=True, help='Nombre de usuario')
    parser_eliminar.add_argument('--force', action='store_true', help='Forzar eliminación sin confirmación')
    
    # Comando roles
    parser_roles = subparsers.add_parser('roles', help='Gestionar roles de usuario')
    parser_roles.add_argument('--username', required=True, help='Nombre de usuario')
    parser_roles.add_argument('--accion', choices=['listar', 'agregar', 'quitar'], required=True, help='Acción a realizar')
    parser_roles.add_argument('--rol', help='Nombre del rol (requerido para agregar/quitar)')
    
    # Comando listar-roles
    subparsers.add_parser('listar-roles', help='Listar todos los roles disponibles')
    
    # Comando roles-bulk
    parser_roles_bulk = subparsers.add_parser('roles-bulk', help='Asignar o quitar un rol a múltiples usuarios')
    parser_roles_bulk.add_argument('--accion', choices=['agregar', 'quitar'], required=True, help='Acción a realizar')
    parser_roles_bulk.add_argument('--rol', required=True, help='Nombre del rol a asignar/quitar')
    parser_roles_bulk.add_argument('--usernames', required=True, help='Lista de usuarios separados por coma')
    
    args = parser.parse_args()
    
    if not args.comando:
        parser.print_help()
        return
    
    try:
        if args.comando == 'crear':
            crear_usuario(args)
        elif args.comando == 'listar':
            listar_usuarios(args)
        elif args.comando == 'activar':
            cambiar_estado_usuario(args, activar=True)
        elif args.comando == 'desactivar':
            cambiar_estado_usuario(args, activar=False)
        elif args.comando == 'reset-password':
            reset_password(args)
        elif args.comando == 'eliminar':
            eliminar_usuario(args)
        elif args.comando == 'roles':
            gestionar_roles(args)
        elif args.comando == 'listar-roles':
            listar_roles(args)
        elif args.comando == 'roles-bulk':
            roles_bulk(args)
    except Exception as e:
        print(f"Error inesperado: {e}")
        if '--debug' in sys.argv:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()