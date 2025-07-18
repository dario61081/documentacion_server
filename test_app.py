#!/usr/bin/env python3
"""
Script de prueba para verificar que la aplicación funciona correctamente
"""

import sys
import os

def test_imports():
    """Prueba que todas las importaciones funcionen"""
    print("🔍 Probando importaciones...")
    
    try:
        from flask import Flask
        print("✅ Flask importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando Flask: {e}")
        return False
    
    try:
        from models import db, Empresa, Proyecto, Tarea, Agenda
        print("✅ Modelos importados correctamente")
    except ImportError as e:
        print(f"❌ Error importando modelos: {e}")
        return False
    
    try:
        from controllers import main_bp, empresa_bp, proyecto_bp, tarea_bp, agenda_bp
        print("✅ Controladores importados correctamente")
    except ImportError as e:
        print(f"❌ Error importando controladores: {e}")
        return False
    
    try:
        from forms.empresa_forms import EmpresaForm
        from forms.proyecto_forms import ProyectoForm
        from forms.tarea_forms import TareaForm
        from forms.agenda_forms import AgendaForm
        print("✅ Formularios importados correctamente")
    except ImportError as e:
        print(f"❌ Error importando formularios: {e}")
        return False
    
    return True

def test_app_creation():
    """Prueba que la aplicación se pueda crear"""
    print("\n🏗️  Probando creación de aplicación...")
    
    try:
        from app import create_app
        app = create_app()
        print("✅ Aplicación creada correctamente")
        return True
    except Exception as e:
        print(f"❌ Error creando aplicación: {e}")
        return False

def test_database():
    """Prueba que la base de datos se pueda inicializar"""
    print("\n💾 Probando base de datos...")
    
    try:
        from app import create_app
        from models import db
        
        app = create_app()
        with app.app_context():
            db.create_all()
            print("✅ Base de datos inicializada correctamente")
        return True
    except Exception as e:
        print(f"❌ Error con base de datos: {e}")
        return False

def main():
    """Función principal de pruebas"""
    print("🧪 Ejecutando pruebas del Sistema de Gestión de Proyectos")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_app_creation,
        test_database
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("📊 Resultados de las pruebas:")
    print(f"   ✅ Pasaron: {passed}/{total}")
    print(f"   ❌ Fallaron: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 ¡Todas las pruebas pasaron! La aplicación está lista para usar.")
        print("💡 Ejecuta 'python start.py' para iniciar la aplicación")
        return True
    else:
        print("\n⚠️  Algunas pruebas fallaron. Revisa los errores arriba.")
        print("💡 Instala las dependencias: pip install -r requirements.txt")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)