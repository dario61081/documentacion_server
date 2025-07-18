#!/usr/bin/env python3
"""
Script simple para iniciar la aplicación sin dependencias externas
"""

import sys
import os

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app
    print("🚀 Iniciando Sistema de Gestión de Proyectos...")
    print("📍 La aplicación estará disponible en: http://localhost:5000")
    print("⏹️  Presiona Ctrl+C para detener el servidor")
    print("-" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
    
except ImportError as e:
    print("❌ Error de importación:")
    print(f"   {e}")
    print("\n💡 Soluciones:")
    print("   1. Instalar dependencias: pip install -r requirements.txt")
    print("   2. Verificar que todos los archivos estén presentes")
    
except Exception as e:
    print(f"❌ Error inesperado: {e}")
    print("\n💡 Verifique que:")
    print("   1. Todas las dependencias estén instaladas")
    print("   2. Los archivos de configuración sean correctos")
    print("   3. No haya conflictos de puertos")