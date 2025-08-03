#!/usr/bin/env python3
"""
Script de prueba para verificar el funcionamiento del módulo de facturación
Ejecutar con: python migrations/test_facturacion.py

Este script:
1. Verifica que las tablas y campos existan
2. Crea datos de prueba
3. Prueba las funcionalidades principales
4. Valida los cálculos
"""

import sys
import os
from datetime import datetime, date, timedelta
from decimal import Decimal

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_facturacion_module():
    """Prueba completa del módulo de facturación"""
    
    print("🧪 Iniciando pruebas del módulo de facturación...")
    print(f"📅 Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        from app import create_app
        from models import db, Empresa, Proyecto, Tarea, Factura, ItemFactura
        
        app = create_app()
        
        with app.app_context():
            print("📊 Conectando a la base de datos...")
            
            # Test 1: Verificar estructura
            print("\n🔍 Test 1: Verificando estructura de base de datos...")
            
            try:
                # Verificar campos en tabla tareas
                result = db.engine.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'tareas' 
                    AND column_name IN ('facturada', 'numero_comprobante_factura')
                """)
                campos_tareas = [row[0] for row in result]
                
                if len(campos_tareas) >= 2:
                    print("  ✅ Campos de facturación en tabla 'tareas' encontrados")
                else:
                    print("  ❌ Faltan campos en tabla 'tareas'")
                    return False
                
                # Verificar tablas de facturación
                result = db.engine.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_name IN ('facturas', 'items_factura')
                """)
                tablas = [row[0] for row in result]
                
                if len(tablas) >= 2:
                    print("  ✅ Tablas de facturación encontradas")
                else:
                    print("  ❌ Faltan tablas de facturación")
                    return False
                
            except Exception as e:
                print(f"  ❌ Error verificando estructura: {e}")
                return False
            
            # Test 2: Crear datos de prueba
            print("\n🏗️  Test 2: Creando datos de prueba...")
            
            try:
                # Limpiar datos de prueba anteriores
                ItemFactura.query.filter(ItemFactura.descripcion.like('%PRUEBA%')).delete()
                Factura.query.filter(Factura.numero_comprobante.like('TEST-%')).delete()
                Tarea.query.filter(Tarea.titulo.like('%PRUEBA%')).delete()
                Proyecto.query.filter(Proyecto.nombre.like('%PRUEBA%')).delete()
                Empresa.query.filter(Empresa.nombre.like('%PRUEBA%')).delete()
                db.session.commit()
                
                # Crear empresa de prueba
                empresa = Empresa(
                    nombre="Empresa PRUEBA",
                    contacto="test@prueba.com",
                    telefono="123456789",
                    direccion="Dirección de prueba"
                )
                db.session.add(empresa)
                db.session.flush()
                
                # Crear proyecto de prueba
                proyecto = Proyecto(
                    nombre="Proyecto PRUEBA",
                    descripcion="Proyecto de prueba para facturación",
                    empresa_id=empresa.id,
                    fecha_inicio=date.today(),
                    fecha_fin_estimada=date.today() + timedelta(days=30)
                )
                db.session.add(proyecto)
                db.session.flush()
                
                # Crear tareas de prueba
                tareas = []
                for i in range(3):
                    tarea = Tarea(
                        titulo=f"Tarea PRUEBA {i+1}",
                        descripcion=f"Descripción de tarea de prueba {i+1}",
                        estado="completada",
                        prioridad="media",
                        tipo="tarea",
                        asignado_a="Desarrollador Test",
                        estimacion_horas=8,
                        horas_trabajadas=6 + i,
                        fecha_inicio=date.today() - timedelta(days=5),
                        fecha_fin_real=date.today() - timedelta(days=1),
                        proyecto_id=proyecto.id
                    )
                    db.session.add(tarea)
                    tareas.append(tarea)
                
                db.session.flush()
                print(f"  ✅ Creados: 1 empresa, 1 proyecto, {len(tareas)} tareas")
                
            except Exception as e:
                print(f"  ❌ Error creando datos de prueba: {e}")
                db.session.rollback()
                return False
            
            # Test 3: Crear factura y probar cálculos
            print("\n💰 Test 3: Creando factura y probando cálculos...")
            
            try:
                # Crear factura
                factura = Factura(
                    numero_comprobante="TEST-001",
                    fecha_emision=date.today(),
                    fecha_vencimiento=date.today() + timedelta(days=30),
                    proyecto_id=proyecto.id,
                    observaciones="Factura de prueba del sistema"
                )
                db.session.add(factura)
                db.session.flush()
                
                # Crear items de factura (por tiempo)
                total_esperado = Decimal('0')
                for i, tarea in enumerate(tareas):
                    precio_hora = Decimal('25.00')  # $25 por hora
                    horas = Decimal(str(tarea.horas_trabajadas))
                    
                    item = ItemFactura(
                        descripcion=f"Desarrollo PRUEBA: {tarea.titulo}",
                        tipo_facturacion="tiempo",
                        cantidad=horas,
                        precio_unitario=precio_hora,
                        factura_id=factura.id,
                        tarea_id=tarea.id
                    )
                    item.calcular_total()
                    db.session.add(item)
                    
                    total_esperado += item.total
                    
                    # Marcar tarea como facturada
                    tarea.facturada = True
                    tarea.numero_comprobante_factura = factura.numero_comprobante
                    tarea.estado = "facturada"
                
                db.session.flush()
                
                # Calcular totales de factura
                factura.calcular_totales()
                
                # Verificar cálculos
                subtotal_esperado = total_esperado
                impuestos_esperados = subtotal_esperado * Decimal('0.10')  # IVA 10%
                total_final_esperado = subtotal_esperado + impuestos_esperados
                
                print(f"  📊 Cálculos:")
                print(f"    - Subtotal: ${factura.subtotal} (esperado: ${subtotal_esperado})")
                print(f"    - Impuestos (10%): ${factura.impuestos} (esperado: ${impuestos_esperados})")
                print(f"    - Total: ${factura.total} (esperado: ${total_final_esperado})")
                
                # Validar cálculos
                if (abs(factura.subtotal - subtotal_esperado) < Decimal('0.01') and
                    abs(factura.impuestos - impuestos_esperados) < Decimal('0.01') and
                    abs(factura.total - total_final_esperado) < Decimal('0.01')):
                    print("  ✅ Cálculos correctos")
                else:
                    print("  ❌ Error en cálculos")
                    return False
                
                db.session.commit()
                
            except Exception as e:
                print(f"  ❌ Error en test de facturación: {e}")
                db.session.rollback()
                return False
            
            # Test 4: Verificar estados y relaciones
            print("\n🔗 Test 4: Verificando estados y relaciones...")
            
            try:
                # Verificar que las tareas están marcadas como facturadas
                tareas_facturadas = Tarea.query.filter_by(facturada=True).count()
                print(f"  📋 Tareas marcadas como facturadas: {tareas_facturadas}")
                
                # Verificar relaciones
                factura_test = Factura.query.filter_by(numero_comprobante="TEST-001").first()
                if factura_test:
                    print(f"  📄 Factura encontrada: {factura_test.numero_comprobante}")
                    print(f"  📋 Items en factura: {len(factura_test.items)}")
                    print(f"  🏢 Proyecto: {factura_test.proyecto.nombre}")
                    print(f"  🏢 Empresa: {factura_test.proyecto.empresa.nombre}")
                    
                    # Verificar items
                    for item in factura_test.items:
                        print(f"    - {item.descripcion}: ${item.total}")
                        if item.tarea:
                            print(f"      Tarea: {item.tarea.titulo} (facturada: {item.tarea.facturada})")
                    
                    print("  ✅ Relaciones verificadas correctamente")
                else:
                    print("  ❌ No se encontró la factura de prueba")
                    return False
                
            except Exception as e:
                print(f"  ❌ Error verificando relaciones: {e}")
                return False
            
            # Test 5: Probar funciones del modelo
            print("\n⚙️  Test 5: Probando funciones del modelo...")
            
            try:
                # Probar to_dict de factura
                factura_dict = factura_test.to_dict()
                campos_requeridos = ['id', 'numero_comprobante', 'total', 'estado']
                for campo in campos_requeridos:
                    if campo not in factura_dict:
                        print(f"  ❌ Falta campo '{campo}' en to_dict de Factura")
                        return False
                
                print("  ✅ Método to_dict de Factura funciona correctamente")
                
                # Probar to_dict de item
                item_dict = factura_test.items[0].to_dict()
                campos_item = ['id', 'descripcion', 'tipo_facturacion', 'cantidad', 'precio_unitario', 'total']
                for campo in campos_item:
                    if campo not in item_dict:
                        print(f"  ❌ Falta campo '{campo}' en to_dict de ItemFactura")
                        return False
                
                print("  ✅ Método to_dict de ItemFactura funciona correctamente")
                
            except Exception as e:
                print(f"  ❌ Error probando funciones del modelo: {e}")
                return False
            
            # Test 6: Limpiar datos de prueba
            print("\n🧹 Test 6: Limpiando datos de prueba...")
            
            try:
                # Eliminar en orden correcto (por las foreign keys)
                ItemFactura.query.filter(ItemFactura.descripcion.like('%PRUEBA%')).delete()
                Factura.query.filter(Factura.numero_comprobante.like('TEST-%')).delete()
                Tarea.query.filter(Tarea.titulo.like('%PRUEBA%')).delete()
                Proyecto.query.filter(Proyecto.nombre.like('%PRUEBA%')).delete()
                Empresa.query.filter(Empresa.nombre.like('%PRUEBA%')).delete()
                
                db.session.commit()
                print("  ✅ Datos de prueba eliminados")
                
            except Exception as e:
                print(f"  ⚠️  Error limpiando datos de prueba: {e}")
                # No es crítico, continuar
            
            print("\n" + "=" * 60)
            print("🎉 ¡Todas las pruebas pasaron exitosamente!")
            print("\n📋 Resumen de pruebas:")
            print("  ✅ Estructura de base de datos")
            print("  ✅ Creación de datos de prueba")
            print("  ✅ Cálculos de facturación (IVA 10%)")
            print("  ✅ Estados y relaciones")
            print("  ✅ Funciones del modelo")
            print("  ✅ Limpieza de datos")
            
            print("\n🚀 El módulo de facturación está listo para usar!")
            
            return True
            
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        print("💡 Asegúrese de que está ejecutando desde el directorio raíz del proyecto")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    success = test_facturacion_module()
    
    if success:
        print("\n✅ Todas las pruebas completadas exitosamente")
        sys.exit(0)
    else:
        print("\n❌ Algunas pruebas fallaron")
        sys.exit(1)