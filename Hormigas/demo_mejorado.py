"""
SCRIPT DE DEMOSTRACIÓN COMPLETA - VERSIÓN MEJORADA
Algoritmos de Optimización por Colonia de Hormigas

✨ Incluye las nuevas versiones mejoradas que resuelven todos los problemas:
• Interfaz sin sobreposiciones
• Botones totalmente responsivos  
• Slider de velocidad funcional
• Área de información con scroll
"""

import sys
import os
import time
import subprocess

def instalar_dependencias():
    """Instala las dependencias necesarias"""
    print("🔧 Verificando e instalando dependencias...")
    try:
        dependencias = ["numpy", "matplotlib", "pandas", "seaborn", "tkinter"]
        for dep in dependencias:
            if dep != "tkinter":  # tkinter viene incluido con Python
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", dep, "--quiet"])
                    print(f"   ✅ {dep}")
                except:
                    print(f"   ⚠️ {dep} (puede que ya esté instalado)")
        print("✅ Dependencias verificadas.\n")
    except Exception as e:
        print(f"⚠️ Advertencia: {e}")
        print("Continuando de todas formas...\n")

def mostrar_menu():
    """Muestra el menú principal mejorado"""
    print("\n" + "🐜" + "="*80 + "🐜")
    print("                   🏛️ DEMO COMPLETA - ALGORITMO DE COLONIA DE HORMIGAS")
    print("🐜" + "="*80 + "🐜")
    print()
    print("📚 Selecciona el ejemplo que deseas ejecutar:")
    print()
    print("   1️⃣  Ejemplo Básico TSP (Traveling Salesman Problem)")
    print("       📝 Implementación educativa con explicaciones paso a paso")
    print()
    print("   2️⃣  Ejemplo Avanzado Pathfinding (Búsqueda de Caminos)")
    print("       🗺️ Navegación en grid con obstáculos y análisis completo")
    print()
    print("   3️⃣  Versión Visual Simple TSP")
    print("       🎨 Visualización interactiva simplificada (matplotlib)")
    print()
    print("   4️⃣  Versión Visual Interactiva TSP (Original)")
    print("       🎮 Control con sliders matplotlib (puede tener problemas UI)")
    print()
    print("   5️⃣  Pathfinding Visual Interactivo (Original)")  
    print("       🕹️ Grid editable con matplotlib (puede tener problemas UI)")
    print()
    print("   🆕 ===== VERSIONES MEJORADAS (RECOMENDADAS) ===== 🆕")
    print()
    print("   6️⃣  🌟 ACO Visual MEJORADO (TSP)")
    print("       ✨ Interfaz Tkinter sin sobreposiciones, botones responsivos")
    print("       ✨ Slider de velocidad funcional, scroll completo")
    print()
    print("   7️⃣  🌟 Pathfinding MEJORADO")
    print("       ✨ Completamente mejorado, sin problemas de interfaz")  
    print("       ✨ Edición de obstáculos fluida, controles perfectos")
    print()
    print("   ⭐ ===== VERSIONES FUNCIONALES (SIMPLES Y ESTABLES) ===== ⭐")
    print()
    print("   8️⃣  ⭐ ACO FUNCIONAL")
    print("       � Versión SIMPLE, botones grandes, 100% estable")
    print("       🎯 RECOMENDADO si tienes problemas con otras versiones")
    print()
    print("   9️⃣  ⭐ Pathfinding FUNCIONAL")
    print("       🎯 Versión SIMPLE, interfaz clara, 100% funcional")
    print("       � RECOMENDADO si tienes problemas con otras versiones")
    print()
    print("   🔟  📚 Información Teórica")
    print("       🎓 Fundamentos del algoritmo ACO")
    print()
    print("   0️⃣  ❌ Salir")
    print()
    print("🐜" + "="*80 + "🐜")

def mostrar_informacion_teorica():
    """Muestra información teórica sobre ACO"""
    print("\n" + "="*80)
    print("📚 FUNDAMENTOS TEÓRICOS DEL ALGORITMO DE COLONIA DE HORMIGAS (ACO)")
    print("="*80)
    
    teoria = """
🐜 INSPIRACIÓN BIOLÓGICA:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Las hormigas reales encuentran caminos óptimos entre su nido y fuentes de comida
mediante el uso de FEROMONAS. Cuando una hormiga encuentra comida, regresa al nido
depositando feromonas. Otras hormigas siguen este rastro y refuerzan el camino
si también encuentran comida.

🧮 PRINCIPIOS MATEMÁTICOS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣ REGLA DE TRANSICIÓN:
   P_ij = (τ_ij^α × η_ij^β) / Σ(τ_ik^α × η_ik^β)
   
   Donde:
   • P_ij: Probabilidad de ir del nodo i al j
   • τ_ij: Concentración de feromonas en el arco (i,j)
   • η_ij: Información heurística (ej: 1/distancia)
   • α: Influencia de las feromonas
   • β: Influencia de la heurística

2️⃣ ACTUALIZACIÓN DE FEROMONAS:
   τ_ij(t+1) = (1-ρ) × τ_ij(t) + Σ Δτ_ij^k
   
   Donde:
   • ρ: Factor de evaporación (0 < ρ < 1)
   • Δτ_ij^k: Feromonas depositadas por la hormiga k

🎯 PARÁMETROS CLAVE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• α (Alpha): Controla la importancia del rastro de feromonas
  - α = 0: Algoritmo greedy puro
  - α alto: Más explotación, menos exploración

• β (Beta): Controla la importancia de la información heurística
  - β = 0: Ignora información local
  - β alto: Más importancia a la heurística

• ρ (Rho): Factor de evaporación
  - ρ pequeño: Memoria larga
  - ρ grande: Olvida rápidamente rastros antiguos

🔄 ALGORITMO GENERAL:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Inicializar feromonas
2. Para cada iteración:
   a. Cada hormiga construye una solución
   b. Evaluar soluciones
   c. Actualizar feromonas (evaporación + depósito)
   d. Actualizar mejor solución
3. Repetir hasta criterio de parada

🎯 APLICACIONES PRINCIPALES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• TSP (Traveling Salesman Problem)
• Ruteo de vehículos
• Scheduling de trabajos
• Diseño de redes
• Pathfinding y navegación
• Asignación de recursos

🔍 VENTAJAS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Encuentra buenas soluciones en tiempo razonable
✅ Paralelizable naturalmente
✅ Adaptable a cambios en el problema
✅ No requiere información previa del espacio de soluciones
✅ Equilibrio entre exploración y explotación

⚠️ LIMITACIONES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Convergencia lenta en algunos casos
• Sensible a la configuración de parámetros
• Puede estancarse en óptimos locales
• Requiere ajuste fino de α, β, ρ
"""
    print(teoria)

def ejecutar_ejemplo_basico():
    """Ejecuta el ejemplo básico del TSP"""
    print("\n🏪 Ejecutando ejemplo básico del TSP...")
    print("📝 Este ejemplo muestra la implementación paso a paso")
    try:
        if os.path.exists('ejemplo_basico_tsp.py'):
            exec(open('ejemplo_basico_tsp.py').read())
        else:
            print("❌ Error: No se encontró 'ejemplo_basico_tsp.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_ejemplo_avanzado():
    """Ejecuta el ejemplo avanzado de pathfinding"""
    print("\n🗺️ Ejecutando ejemplo avanzado de pathfinding...")
    print("🧭 Navegación inteligente con obstáculos")
    try:
        if os.path.exists('ejemplo_avanzado_pathfinding.py'):
            exec(open('ejemplo_avanzado_pathfinding.py').read())
        else:
            print("❌ Error: No se encontró 'ejemplo_avanzado_pathfinding.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_visual_simple():
    """Ejecuta la versión visual simple del TSP"""
    print("\n🎨 Ejecutando visualización simple del TSP...")
    print("🖼️ Interfaz limpia y clara")
    try:
        if os.path.exists('aco_visual_simple.py'):
            exec(open('aco_visual_simple.py').read())
        else:
            print("❌ Error: No se encontró 'aco_visual_simple.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_visual_interactivo():
    """Ejecuta la versión visual interactiva original del TSP"""
    print("\n🎮 Ejecutando visualización interactiva original del TSP...")
    print("⚠️ Nota: Esta versión puede tener problemas de interfaz")
    try:
        if os.path.exists('aco_visual_interactivo.py'):
            exec(open('aco_visual_interactivo.py').read())
        else:
            print("❌ Error: No se encontró 'aco_visual_interactivo.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_pathfinding_visual():
    """Ejecuta la versión de pathfinding visual original"""
    print("\n🕹️ Ejecutando pathfinding visual original...")
    print("⚠️ Nota: Esta versión puede tener problemas de interfaz")
    try:
        if os.path.exists('pathfinding_visual_interactivo.py'):
            exec(open('pathfinding_visual_interactivo.py').read())
        else:
            print("❌ Error: No se encontró 'pathfinding_visual_interactivo.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_aco_mejorado():
    """Ejecuta la versión mejorada del ACO TSP"""
    print("\n🌟 Ejecutando ACO Visual MEJORADO...")
    print("✨ Interfaz Tkinter sin problemas de sobreposición")
    print("✨ Botones completamente responsivos")
    print("✨ Slider de velocidad funcional en tiempo real")
    print("✨ Área de información con scroll completo")
    try:
        if os.path.exists('aco_visual_mejorado.py'):
            exec(open('aco_visual_mejorado.py').read())
        else:
            print("❌ Error: No se encontró 'aco_visual_mejorado.py'")
            print("💡 Asegúrate de que el archivo esté en el directorio actual")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_pathfinding_mejorado():
    """Ejecuta la versión mejorada del pathfinding"""
    print("\n🌟 Ejecutando Pathfinding MEJORADO...")
    print("✨ Interfaz completamente rediseñada")
    print("✨ Sin problemas de elementos superpuestos")  
    print("✨ Controles perfectamente funcionales")
    print("✨ Edición de obstáculos fluida")
    try:
        if os.path.exists('pathfinding_visual_mejorado.py'):
            exec(open('pathfinding_visual_mejorado.py').read())
        else:
            print("❌ Error: No se encontró 'pathfinding_visual_mejorado.py'")
            print("💡 Asegúrate de que el archivo esté en el directorio actual")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_aco_funcional():
    """Ejecuta la versión funcional simplificada del ACO"""
    print("\n⭐ Ejecutando ACO FUNCIONAL (Simplificado)...")
    print("✨ Versión simple y completamente estable")
    print("✨ Botones grandes y siempre visibles")
    print("✨ Sin problemas de interfaz")
    print("✨ RECOMENDADO para demostraciones")
    try:
        if os.path.exists('aco_funcional.py'):
            exec(open('aco_funcional.py').read())
        else:
            print("❌ Error: No se encontró 'aco_funcional.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_pathfinding_funcional():
    """Ejecuta la versión funcional simplificada del pathfinding"""
    print("\n⭐ Ejecutando Pathfinding FUNCIONAL (Simplificado)...")
    print("✨ Versión simple y completamente estable")
    print("✨ Interfaz clara y sin complicaciones")
    print("✨ Botones siempre funcionales")
    print("✨ RECOMENDADO para demostraciones")
    try:
        if os.path.exists('pathfinding_funcional.py'):
            exec(open('pathfinding_funcional.py').read())
        else:
            print("❌ Error: No se encontró 'pathfinding_funcional.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_secuencia_completa():
    """Ejecuta una secuencia completa de demostración"""
    print("\n🎬 SECUENCIA COMPLETA DE DEMOSTRACIÓN")
    print("="*60)
    
    print("\n¿Qué tipo de demostración prefieres?")
    print("1. 📚 Solo ejemplos educativos (rápido)")
    print("2. 🎨 Solo versiones visuales mejoradas")
    print("3. 🔬 Demostración completa (todos)")
    
    opcion = input("\nSelecciona (1-3): ").strip()
    
    if opcion == "1":
        print("\n📚 EJEMPLOS EDUCATIVOS:")
        print("\n1️⃣ Ejemplo Básico TSP:")
        ejecutar_ejemplo_basico()
        input("\nPresiona ENTER para continuar...")
        print("\n2️⃣ Ejemplo Avanzado Pathfinding:")
        ejecutar_ejemplo_avanzado()
        
    elif opcion == "2":
        print("\n🎨 VERSIONES VISUALES MEJORADAS:")
        print("\n1️⃣ ACO Visual Mejorado:")
        ejecutar_aco_mejorado()
        input("\nPresiona ENTER para continuar...")
        print("\n2️⃣ Pathfinding Mejorado:")
        ejecutar_pathfinding_mejorado()
        
    elif opcion == "3":
        print("\n🔬 DEMOSTRACIÓN COMPLETA:")
        demos = [
            ("📝 Ejemplo Básico TSP", ejecutar_ejemplo_basico),
            ("🗺️ Ejemplo Avanzado Pathfinding", ejecutar_ejemplo_avanzado),
            ("🎨 Visual Simple TSP", ejecutar_visual_simple),
            ("✨ ACO Visual Mejorado", ejecutar_aco_mejorado),
            ("✨ Pathfinding Mejorado", ejecutar_pathfinding_mejorado),
        ]
        
        for i, (nombre, funcion) in enumerate(demos, 1):
            print(f"\n{i}️⃣ {nombre}:")
            funcion()
            if i < len(demos):
                input("\nPresiona ENTER para continuar con el siguiente ejemplo...")
    else:
        print("❌ Opción no válida")

def verificar_archivos():
    """Verifica que los archivos necesarios existan"""
    archivos_necesarios = {
        'ejemplo_basico_tsp.py': 'Ejemplo básico TSP',
        'ejemplo_avanzado_pathfinding.py': 'Ejemplo avanzado pathfinding',
        'aco_visual_simple.py': 'Visual simple TSP',
        'aco_visual_mejorado.py': 'ACO mejorado (NUEVO)',
        'pathfinding_visual_mejorado.py': 'Pathfinding mejorado (NUEVO)'
    }
    
    archivos_faltantes = []
    archivos_disponibles = []
    
    for archivo, descripcion in archivos_necesarios.items():
        if os.path.exists(archivo):
            archivos_disponibles.append((archivo, descripcion))
        else:
            archivos_faltantes.append((archivo, descripcion))
    
    if archivos_faltantes:
        print("\n⚠️ ARCHIVOS FALTANTES:")
        for archivo, desc in archivos_faltantes:
            print(f"   ❌ {archivo} - {desc}")
        print()
    
    if archivos_disponibles:
        print("✅ ARCHIVOS DISPONIBLES:")
        for archivo, desc in archivos_disponibles:
            print(f"   ✅ {archivo} - {desc}")
        print()
    
    return len(archivos_faltantes) == 0

def main():
    """Función principal del script de demostración mejorado"""
    
    print("🎯 Verificando archivos del sistema...")
    
    # Verificar archivos
    if not verificar_archivos():
        print("❌ Algunos archivos no están disponibles.")
        print("💡 Puedes ejecutar los ejemplos disponibles de todas formas.")
        input("Presiona ENTER para continuar...")
    
    # Instalar dependencias
    instalar_dependencias()
    
    # Mensaje de bienvenida
    print("🎉 ¡Bienvenido a la Demostración de Algoritmos de Colonia de Hormigas!")
    print("✨ Incluye las NUEVAS versiones mejoradas que resuelven todos los problemas")
    print("   de interfaz de las versiones anteriores.")
    print()
    
    while True:
        mostrar_menu()
        
        try:
            opcion = input("Ingresa tu opción (0-10): ").strip()
            
            if opcion == "0":
                print("\n👋 ¡Gracias por usar la demostración de ACO!")
                print("🐜 ¡Que las feromonas te guíen hacia la solución óptima!")
                break
                
            elif opcion == "1":
                ejecutar_ejemplo_basico()
                
            elif opcion == "2":
                ejecutar_ejemplo_avanzado()
                
            elif opcion == "3":
                ejecutar_visual_simple()
                
            elif opcion == "4":
                ejecutar_visual_interactivo()
                
            elif opcion == "5":
                ejecutar_pathfinding_visual()
                
            elif opcion == "6":
                ejecutar_aco_mejorado()
                
            elif opcion == "7":
                ejecutar_pathfinding_mejorado()
                
            elif opcion == "8":
                ejecutar_aco_funcional()
                
            elif opcion == "9":
                ejecutar_pathfinding_funcional()
                
            elif opcion == "10":
                mostrar_informacion_teorica()
                
            else:
                print("❌ Opción no válida. Por favor selecciona un número del 0 al 10.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Ejecución interrumpida por el usuario. ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            print("Intenta nuevamente o selecciona otra opción.")
        
        # Pausa antes de mostrar el menú nuevamente
        input("\nPresiona ENTER para volver al menú...")
        print("\n" * 2)  # Espaciado

if __name__ == "__main__":
    main()
