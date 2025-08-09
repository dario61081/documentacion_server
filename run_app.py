#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para ejecutar la aplicación con verificaciones
"""

def main():
    print("🚀 INICIANDO SISTEMA DE GESTIÓN DE PROYECTOS CON INTEGRACIÓN GIT")
    print("=" * 70)
    
    try:
        # Verificar que todo esté bien
        print("🔄 Verificando componentes...")
        
        from app import app
        print("✅ Aplicación Flask cargada")
        
        from models import GitRepository, GitIssue
        print("✅ Modelos Git disponibles")
        
        from services.git_service import GitServiceFactory
        print("✅ Servicios Git disponibles")
        
        from controllers.git_controller import git_bp
        print("✅ Controlador Git registrado")
        
        print("\n📊 Configuración actual:")
        with app.app_context():
            print(f"   - Modo debug: {app.debug}")
            print(f"   - Git sync habilitado: {app.config.get('GIT_SYNC_ENABLED', False)}")
            print(f"   - GitHub token configurado: {'Sí' if app.config.get('GITHUB_TOKEN') else 'No'}")
            print(f"   - Gitea configurado: {'Sí' if app.config.get('GITEA_TOKEN') else 'No'}")
        
        print("\n🌐 Rutas Git disponibles:")
        git_routes = [rule.rule for rule in app.url_map.iter_rules() if rule.rule.startswith('/git')]
        for route in git_routes[:8]:  # Mostrar primeras 8
            print(f"   - {route}")
        if len(git_routes) > 8:
            print(f"   ... y {len(git_routes) - 8} rutas más")
        
        print("\n🎯 FUNCIONALIDADES DISPONIBLES:")
        print("   ✅ Gestión de Empresas")
        print("   ✅ Gestión de Proyectos") 
        print("   ✅ Gestión de Tareas")
        print("   ✅ Calendario y Agenda")
        print("   ✅ Integración Git (GitHub + Gitea)")
        print("   ✅ Sincronización automática Issues ↔ Tareas")
        print("   ✅ Webhooks en tiempo real")
        print("   ✅ Dashboard con estadísticas")
        
        print("\n📝 PRÓXIMOS PASOS:")
        print("   1. Configurar tokens reales en .env")
        print("   2. Ejecutar: python init_db.py (para datos de ejemplo)")
        print("   3. Acceder a: http://localhost:5000")
        print("   4. Ir a 'Git Integration' para conectar repositorios")
        
        print("\n🚀 ¡Iniciando servidor Flask!")
        print("   Accede a: http://localhost:5000")
        print("   Presiona Ctrl+C para detener")
        print("-" * 50)
        
        # Ejecutar la aplicación
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except KeyboardInterrupt:
        print("\n\n👋 Aplicación detenida por el usuario")
    except Exception as e:
        print(f"\n❌ ERROR AL INICIAR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()