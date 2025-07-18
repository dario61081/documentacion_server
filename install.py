#!/usr/bin/env python3
"""
Script de instalación para el Sistema de Gestión de Proyectos
"""

import os
import sys
import subprocess
import platform

def run_command(command, description):
    """Ejecuta un comando y maneja errores"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completado exitosamente")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error en {description}:")
        print(f"   Comando: {command}")
        print(f"   Error: {e.stderr}")
        return False

def check_python_version():
    """Verifica la versión de Python"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Se requiere Python 3.8 o superior")
        print(f"   Versión actual: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    return True

def create_virtual_environment():
    """Crea el entorno virtual"""
    if os.path.exists('venv'):
        print("📁 Entorno virtual ya existe")
        return True
    
    return run_command('python -m venv venv', 'Creando entorno virtual')

def get_pip_command():
    """Obtiene el comando pip correcto según el sistema operativo"""
    if platform.system() == "Windows":
        return 'venv\\Scripts\\pip'
    else:
        return 'venv/bin/pip'

def get_python_command():
    """Obtiene el comando python correcto según el sistema operativo"""
    if platform.system() == "Windows":
        return 'venv\\Scripts\\python'
    else:
        return 'venv/bin/python'

def install_dependencies():
    """Instala las dependencias"""
    pip_cmd = get_pip_command()
    return run_command(f'{pip_cmd} install -r requirements.txt', 'Instalando dependencias')

def initialize_database():
    """Inicializa la base de datos"""
    python_cmd = get_python_command()
    return run_command(f'{python_cmd} init_db.py', 'Inicializando base de datos')

def create_env_file():
    """Crea el archivo .env si no existe"""
    if os.path.exists('.env'):
        print("📁 Archivo .env ya existe")
        return True
    
    env_content = """SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=sqlite:///app.db
FLASK_ENV=development
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Archivo .env creado")
        return True
    except Exception as e:
        print(f"❌ Error creando archivo .env: {e}")
        return False

def main():
    """Función principal de instalación"""
    print("🚀 Instalador del Sistema de Gestión de Proyectos")
    print("=" * 50)
    
    # Verificar versión de Python
    if not check_python_version():
        sys.exit(1)
    
    # Crear entorno virtual
    if not create_virtual_environment():
        print("❌ No se pudo crear el entorno virtual")
        sys.exit(1)
    
    # Instalar dependencias
    if not install_dependencies():
        print("❌ No se pudieron instalar las dependencias")
        sys.exit(1)
    
    # Crear archivo .env
    if not create_env_file():
        print("❌ No se pudo crear el archivo .env")
        sys.exit(1)
    
    # Inicializar base de datos
    if not initialize_database():
        print("❌ No se pudo inicializar la base de datos")
        sys.exit(1)
    
    print("\n🎉 ¡Instalación completada exitosamente!")
    print("\n📋 Próximos pasos:")
    print("   1. Activar el entorno virtual:")
    
    if platform.system() == "Windows":
        print("      venv\\Scripts\\activate")
    else:
        print("      source venv/bin/activate")
    
    print("   2. Ejecutar la aplicación:")
    print("      python run.py")
    print("   3. Abrir en el navegador:")
    print("      http://localhost:5000")
    
    print("\n📚 Documentación:")
    print("   - README.md: Guía de uso")
    print("   - PRD.md: Documentación técnica completa")
    
    print("\n✨ ¡Disfruta usando el Sistema de Gestión de Proyectos!")

if __name__ == "__main__":
    main()