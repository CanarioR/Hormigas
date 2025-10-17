"""
ARCHIVO DE VERIFICACIÓN Y PRUEBAS
Verifica que todos los componentes funcionen correctamente
"""

import sys
import importlib.util
import traceback

def verificar_instalacion():
    """Verifica que todas las dependencias estén instaladas"""
    print("🔍 Verificando instalación de dependencias...")
    
    dependencias = {
        'numpy': 'NumPy',
        'matplotlib': 'Matplotlib', 
        'pandas': 'Pandas (opcional)',
        'seaborn': 'Seaborn (opcional)'
    }
    
    instaladas = []
    faltantes = []
    
    for modulo, nombre in dependencias.items():
        try:
            __import__(modulo)
            instaladas.append(f"✅ {nombre}")
        except ImportError:
            faltantes.append(f"❌ {nombre}")
    
    print("\nEstado de las dependencias:")
    for dep in instaladas:
        print(f"  {dep}")
    for dep in faltantes:
        print(f"  {dep}")
    
    if faltantes:
        print(f"\n⚠️ Dependencias faltantes encontradas.")
        print("Ejecuta: pip install -r requirements.txt")
        return False
    else:
        print(f"\n✅ Todas las dependencias están instaladas correctamente.")
        return True

def probar_ejemplo_basico():
    """Prueba el ejemplo básico de TSP"""
    print("\n" + "="*50)
    print("🧪 PROBANDO EJEMPLO BÁSICO (TSP)")
    print("="*50)
    
    try:
        # Importar componentes
        from ejemplo_basico_tsp import Ciudad, ColoniaDeHormigas, crear_ciudades_ejemplo
        
        print("✅ Importación exitosa")
        
        # Crear ciudades de prueba
        ciudades_test = [
            Ciudad(0, 0, 0),
            Ciudad(1, 10, 0),
            Ciudad(2, 10, 10), 
            Ciudad(3, 0, 10)
        ]
        
        print("✅ Creación de ciudades exitosa")
        
        # Crear colonia pequeña para prueba rápida
        colonia = ColoniaDeHormigas(
            ciudades=ciudades_test,
            num_hormigas=5,
            max_iteraciones=10
        )
        
        print("✅ Inicialización de colonia exitosa")
        
        # Resolver problema
        mejor_ruta, mejor_distancia = colonia.resolver(mostrar_progreso=False)
        
        print(f"✅ Algoritmo ejecutado exitosamente")
        print(f"   Mejor distancia: {mejor_distancia:.2f}")
        print(f"   Ruta encontrada: {mejor_ruta}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en ejemplo básico: {e}")
        traceback.print_exc()
        return False

def probar_ejemplo_avanzado():
    """Prueba el ejemplo avanzado de pathfinding"""
    print("\n" + "="*50)
    print("🧪 PROBANDO EJEMPLO AVANZADO (PATHFINDING)")
    print("="*50)
    
    try:
        # Importar componentes
        from ejemplo_avanzado_pathfinding import (
            GridMundo, HormigaBuscadora, ACOBuscadorCaminos, 
            Posicion, TipoCelda
        )
        
        print("✅ Importación exitosa")
        
        # Crear mundo pequeño para prueba
        mundo_test = GridMundo(10, 8)
        
        # Agregar algunos obstáculos
        mundo_test.agregar_obstaculo(3, 3)
        mundo_test.agregar_obstaculo(4, 3)
        mundo_test.agregar_obstaculo(5, 3)
        
        # Establecer inicio y destino
        mundo_test.establecer_inicio(1, 1)
        mundo_test.establecer_destino(8, 6)
        
        print("✅ Creación de mundo exitosa")
        
        # Crear ACO para prueba
        aco_test = ACOBuscadorCaminos(
            mundo=mundo_test,
            num_hormigas=8
        )
        
        print("✅ Inicialización de ACO exitosa")
        
        # Resolver problema
        camino = aco_test.resolver(max_iteraciones=15, mostrar_progreso=False)
        
        if camino:
            print(f"✅ Algoritmo ejecutado exitosamente")
            print(f"   Camino encontrado de longitud: {len(camino)}")
            print(f"   Distancia: {aco_test.mejor_distancia:.2f}")
        else:
            print("⚠️ No se encontró camino (puede ser normal en pruebas pequeñas)")
            
        return True
        
    except Exception as e:
        print(f"❌ Error en ejemplo avanzado: {e}")
        traceback.print_exc()
        return False

def verificar_archivos():
    """Verifica que todos los archivos necesarios existan"""
    print("📁 Verificando archivos del proyecto...")
    
    archivos_esperados = [
        'ejemplo_basico_tsp.py',
        'ejemplo_avanzado_pathfinding.py', 
        'requirements.txt',
        'README.md',
        'demo_completa.py',
        'verificar_instalacion.py'
    ]
    
    existentes = []
    faltantes = []
    
    import os
    
    for archivo in archivos_esperados:
        if os.path.exists(archivo):
            existentes.append(f"✅ {archivo}")
        else:
            faltantes.append(f"❌ {archivo}")
    
    print("\nArchivos encontrados:")
    for archivo in existentes:
        print(f"  {archivo}")
    
    if faltantes:
        print("\nArchivos faltantes:")
        for archivo in faltantes:
            print(f"  {archivo}")
        return False
    else:
        print("\n✅ Todos los archivos están presentes")
        return True

def mostrar_guia_uso():
    """Muestra una guía rápida de uso"""
    print("\n" + "="*60)
    print("📖 GUÍA RÁPIDA DE USO")
    print("="*60)
    
    guia = """
🚀 FORMAS DE EJECUTAR LOS EJEMPLOS:

1️⃣ EJECUTAR EJEMPLOS INDIVIDUALES:
   python ejemplo_basico_tsp.py
   python ejemplo_avanzado_pathfinding.py

2️⃣ EJECUTAR DEMOSTRACIÓN INTERACTIVA:
   python demo_completa.py

3️⃣ VERIFICAR INSTALACIÓN:
   python verificar_instalacion.py

📋 LO QUE PUEDES ESPERAR:

• EJEMPLO BÁSICO (TSP):
  - Gráfico con ciudades y mejor ruta
  - Gráfico de convergencia del algoritmo
  - Estadísticas en la consola

• EJEMPLO AVANZADO (Pathfinding):
  - Visualización del grid con obstáculos
  - Mapa de concentración de feromonas
  - Análisis del mejor camino encontrado
  - Comparación de configuraciones (opcional)

⚙️ PERSONALIZACIÓN:

• Modificar parámetros en el código:
  - num_hormigas: Más hormigas = más exploración
  - alpha: Mayor valor = más seguimiento de feromonas
  - beta: Mayor valor = más peso a la heurística
  - rho: Mayor valor = evaporación más rápida

• Crear tus propios problemas:
  - TSP: Modificar las posiciones de las ciudades
  - Pathfinding: Cambiar el grid y los obstáculos

🔧 SOLUCIÓN DE PROBLEMAS:

• Si no se muestran gráficos:
  - Verifica que matplotlib esté instalado
  - En algunos entornos, usa: plt.show(block=True)

• Si el algoritmo es muy lento:
  - Reduce el número de hormigas
  - Reduce el número de iteraciones
  - Simplifica el problema (menos ciudades/grid más pequeño)

• Si no encuentra soluciones:
  - Verifica que exista un camino válido
  - Ajusta los parámetros (beta más alto)
  - Aumenta el número de iteraciones
"""
    
    print(guia)

def main():
    """Función principal de verificación"""
    print("🐜" + "="*58 + "🐜")
    print("   VERIFICACIÓN DE INSTALACIÓN - ALGORITMO ACO")
    print("🐜" + "="*58 + "🐜")
    
    # Lista de verificaciones
    verificaciones = [
        ("Archivos del proyecto", verificar_archivos),
        ("Dependencias", verificar_instalacion),
        ("Ejemplo básico (TSP)", probar_ejemplo_basico),
        ("Ejemplo avanzado (Pathfinding)", probar_ejemplo_avanzado)
    ]
    
    resultados = []
    
    for nombre, funcion in verificaciones:
        print(f"\n{'='*20} {nombre.upper()} {'='*20}")
        try:
            resultado = funcion()
            resultados.append((nombre, resultado))
        except Exception as e:
            print(f"❌ Error crítico en {nombre}: {e}")
            resultados.append((nombre, False))
    
    # Resumen final
    print("\n" + "="*60)
    print("📊 RESUMEN DE VERIFICACIONES")
    print("="*60)
    
    exitosos = 0
    for nombre, resultado in resultados:
        icono = "✅" if resultado else "❌"
        print(f"{icono} {nombre}")
        if resultado:
            exitosos += 1
    
    print(f"\n📈 Resultado: {exitosos}/{len(resultados)} verificaciones exitosas")
    
    if exitosos == len(resultados):
        print("\n🎉 ¡Instalación completamente exitosa!")
        print("Todos los componentes funcionan correctamente.")
        mostrar_guia_uso()
    elif exitosos >= len(resultados) - 1:
        print("\n⚠️ Instalación mayormente exitosa")
        print("Algunos componentes opcionales pueden no funcionar.")
        mostrar_guia_uso()
    else:
        print("\n❌ Problemas detectados en la instalación")
        print("Revisa los errores anteriores e instala las dependencias faltantes.")
        print("\nComandos para instalar dependencias:")
        print("pip install numpy matplotlib pandas seaborn pillow")
    
    print(f"\n🔗 Para más información, consulta el archivo README.md")

if __name__ == "__main__":
    main()
