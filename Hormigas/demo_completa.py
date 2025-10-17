"""
SCRIPT DE DEMOSTRACIÓN COMPLETA
Algoritmos de Optimización por Colonia de Hormigas

Este script ejecuta ambos ejemplos y muestra las capacidades
del algoritmo ACO en diferentes contextos.
"""

import sys
import os
import time
import subprocess

def instalar_dependencias():
    """Instala las dependencias necesarias"""
    print("🔧 Verificando e instalando dependencias...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente.\n")
    except subprocess.CalledProcessError:
        print("❌ Error al instalar dependencias. Instalando manualmente...")
        dependencias = ["numpy", "matplotlib", "pandas", "seaborn"]
        for dep in dependencias:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
                print(f"   ✅ {dep} instalado")
            except:
                print(f"   ❌ Error instalando {dep}")
        print()

def mostrar_menu():
    """Muestra el menú de opciones"""
    print("="*60)
    print("🐜 DEMOSTRACIÓN: ALGORITMO DE COLONIA DE HORMIGAS")
    print("="*60)
    print()
    print("Selecciona una opción:")
    print("1. 🏪 Ejemplo Básico - Problema del Vendedor Viajero (TSP)")
    print("2. 🗺️  Ejemplo Avanzado - Búsqueda de Caminos con Obstáculos")
    print("3. 🎨 Visualización Simple TSP (RECOMENDADO)")
    print("4. 🎮 Visualización Interactiva Pathfinding")
    print("5. 🔬 Visualización Avanzada TSP")
    print("6. 🔄 Ejecutar Todos los Ejemplos")
    print("7. 📚 Mostrar Información Teórica")
    print("8. ⚙️  Configuración Personalizada")
    print("0. ❌ Salir")
    print()

def mostrar_informacion_teorica():
    """Muestra información teórica sobre ACO"""
    print("\n" + "="*60)
    print("📚 FUNDAMENTOS TEÓRICOS DEL ALGORITMO ACO")
    print("="*60)
    
    teoria = """
🐜 INSPIRACIÓN BIOLÓGICA:
Las hormigas reales encuentran caminos óptimos entre su nido y fuentes de comida
mediante el uso de feromonas. Cuando una hormiga encuentra comida, regresa al nido
depositando feromonas. Otras hormigas siguen este rastro y refuerzan el camino
si también encuentran comida.

🧮 PRINCIPIOS MATEMÁTICOS:

1. REGLA DE TRANSICIÓN:
   P_ij = (τ_ij^α × η_ij^β) / Σ(τ_ik^α × η_ik^β)
   
   Donde:
   - P_ij: Probabilidad de ir del nodo i al j
   - τ_ij: Concentración de feromonas en el arco (i,j)
   - η_ij: Información heurística (ej: 1/distancia)
   - α: Influencia de las feromonas
   - β: Influencia de la heurística

2. ACTUALIZACIÓN DE FEROMONAS:
   τ_ij(t+1) = (1-ρ) × τ_ij(t) + Σ Δτ_ij^k
   
   Donde:
   - ρ: Factor de evaporación (0 < ρ < 1)
   - Δτ_ij^k: Feromonas depositadas por la hormiga k

🎯 PARÁMETROS CLAVE:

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
1. Inicializar feromonas
2. Para cada iteración:
   a. Cada hormiga construye una solución
   b. Evaluar soluciones
   c. Actualizar feromonas
   d. Aplicar evaporación
3. Devolver la mejor solución encontrada

💡 VENTAJAS:
• Encuentran buenas soluciones para problemas NP-difíciles
• Paralelización natural
• Adaptación dinámica
• Balance exploración/explotación

⚠️ DESVENTAJAS:
• Convergencia puede ser lenta
• Muchos parámetros para ajustar
• Puede quedarse en óptimos locales
• Sensible a la inicialización
"""
    print(teoria)
    input("\nPresiona ENTER para continuar...")

def configuracion_personalizada():
    """Permite al usuario personalizar parámetros"""
    print("\n" + "="*60)
    print("⚙️ CONFIGURACIÓN PERSONALIZADA")
    print("="*60)
    
    print("\n🎛️ Configurar parámetros del algoritmo ACO:")
    
    try:
        num_hormigas = int(input("Número de hormigas (10-100) [25]: ") or "25")
        alpha = float(input("Alpha - Influencia feromonas (0.1-3.0) [1.0]: ") or "1.0")
        beta = float(input("Beta - Influencia heurística (0.1-5.0) [2.0]: ") or "2.0")
        rho = float(input("Rho - Factor evaporación (0.01-0.5) [0.1]: ") or "0.1")
        max_iter = int(input("Máximo de iteraciones (10-200) [100]: ") or "100")
        
        print(f"\n✅ Configuración personalizada:")
        print(f"   Hormigas: {num_hormigas}")
        print(f"   Alpha: {alpha}")
        print(f"   Beta: {beta}")
        print(f"   Rho: {rho}")
        print(f"   Iteraciones: {max_iter}")
        
        # Ejecutar con configuración personalizada
        print("\n¿Qué ejemplo quieres ejecutar con esta configuración?")
        print("1. TSP")
        print("2. Pathfinding")
        
        opcion = input("Selecciona (1 o 2): ")
        
        if opcion == "1":
            ejecutar_tsp_personalizado(num_hormigas, alpha, beta, rho, max_iter)
        elif opcion == "2":
            ejecutar_pathfinding_personalizado(num_hormigas, alpha, beta, rho, max_iter)
        else:
            print("Opción no válida.")
            
    except ValueError:
        print("❌ Error: Por favor ingresa valores numéricos válidos.")
    except Exception as e:
        print(f"❌ Error: {e}")

def ejecutar_tsp_personalizado(num_hormigas, alpha, beta, rho, max_iter):
    """Ejecuta TSP con parámetros personalizados"""
    print("\n🔄 Ejecutando TSP con configuración personalizada...")
    
    # Importar y modificar parámetros
    try:
        from ejemplo_basico_tsp import crear_ciudades_ejemplo, ColoniaDeHormigas
        
        ciudades = crear_ciudades_ejemplo()
        colonia = ColoniaDeHormigas(
            ciudades=ciudades,
            num_hormigas=num_hormigas,
            alpha=alpha,
            beta=beta,
            rho=rho,
            max_iteraciones=max_iter
        )
        
        mejor_ruta, mejor_distancia = colonia.resolver()
        colonia.visualizar_resultados()
        
    except ImportError as e:
        print(f"❌ Error al importar módulos: {e}")
    except Exception as e:
        print(f"❌ Error durante ejecución: {e}")

def ejecutar_pathfinding_personalizado(num_hormigas, alpha, beta, rho, max_iter):
    """Ejecuta Pathfinding con parámetros personalizados"""
    print("\n🔄 Ejecutando Pathfinding con configuración personalizada...")
    
    try:
        from ejemplo_avanzado_pathfinding import crear_mundo_ejemplo, ACOBuscadorCaminos
        
        mundo = crear_mundo_ejemplo()
        aco = ACOBuscadorCaminos(
            mundo=mundo,
            num_hormigas=num_hormigas,
            alpha=alpha,
            beta=beta,
            rho=rho
        )
        
        mejor_camino = aco.resolver(max_iteraciones=max_iter)
        aco.visualizar_resultados()
        
    except ImportError as e:
        print(f"❌ Error al importar módulos: {e}")
    except Exception as e:
        print(f"❌ Error durante ejecución: {e}")

def ejecutar_ejemplo_basico():
    """Ejecuta el ejemplo básico del TSP"""
    print("\n🔄 Ejecutando ejemplo básico (TSP)...")
    try:
        exec(open('ejemplo_basico_tsp.py').read())
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo 'ejemplo_basico_tsp.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_ejemplo_avanzado():
    """Ejecuta el ejemplo avanzado de pathfinding"""
    print("\n🔄 Ejecutando ejemplo avanzado (Pathfinding)...")
    try:
        exec(open('ejemplo_avanzado_pathfinding.py').read())
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo 'ejemplo_avanzado_pathfinding.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_visual_simple():
    """Ejecuta la versión visual simplificada del TSP"""
    print("\n🎨 Ejecutando visualización simplificada del TSP...")
    try:
        exec(open('aco_visual_simple.py').read())
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo 'aco_visual_simple.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_visual_pathfinding():
    """Ejecuta la versión visual interactiva del pathfinding"""
    print("\n🎮 Ejecutando visualización interactiva del pathfinding...")
    try:
        exec(open('pathfinding_visual_interactivo.py').read())
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo 'pathfinding_visual_interactivo.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def ejecutar_visual_avanzado():
    """Ejecuta la versión visual avanzada del TSP"""
    print("\n🔬 Ejecutando visualización avanzada del TSP...")
    try:
        exec(open('aco_visual_interactivo.py').read())
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo 'aco_visual_interactivo.py'")
    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")

def main():
    """Función principal del script de demostración"""
    
    # Verificar si estamos en el directorio correcto
    archivos_necesarios = ['ejemplo_basico_tsp.py', 'ejemplo_avanzado_pathfinding.py', 'requirements.txt']
    archivos_faltantes = [archivo for archivo in archivos_necesarios if not os.path.exists(archivo)]
    
    if archivos_faltantes:
        print("❌ Error: Archivos faltantes:")
        for archivo in archivos_faltantes:
            print(f"   - {archivo}")
        print("\nAsegúrate de ejecutar este script desde el directorio correcto.")
        return
    
    # Instalar dependencias
    instalar_dependencias()
    
    while True:
        mostrar_menu()
        
        try:
            opcion = input("Ingresa tu opción (0-8): ").strip()
            
            if opcion == "0":
                print("👋 ¡Gracias por usar la demostración de ACO!")
                break
                
            elif opcion == "1":
                ejecutar_ejemplo_basico()
                
            elif opcion == "2":
                ejecutar_ejemplo_avanzado()
                
            elif opcion == "3":
                ejecutar_visual_simple()
                
            elif opcion == "4":
                ejecutar_visual_pathfinding()
                
            elif opcion == "5":
                ejecutar_visual_avanzado()
                
            elif opcion == "6":
                print("\n🔄 Ejecutando todos los ejemplos...")
                print("\n1️⃣ Ejemplo básico TSP:")
                ejecutar_ejemplo_basico()
                time.sleep(1)
                print("\n2️⃣ Ejemplo avanzado Pathfinding:")
                ejecutar_ejemplo_avanzado()
                time.sleep(1)
                print("\n3️⃣ ¿Ejecutar versiones visuales? (puede tardar más)")
                respuesta = input("Ejecutar visuales (s/n): ").lower()
                if respuesta in ['s', 'si', 'yes', 'y']:
                    print("\n🎨 Visualización Simple TSP:")
                    ejecutar_visual_simple()
                    print("\n🎮 Visualización Pathfinding:")
                    ejecutar_visual_pathfinding()
                
            elif opcion == "7":
                mostrar_informacion_teorica()
                
            elif opcion == "8":
                configuracion_personalizada()
                
            else:
                print("❌ Opción no válida. Por favor selecciona un número del 0 al 8.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Ejecución interrumpida por el usuario. ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            print("Intenta nuevamente o selecciona otra opción.")
        
        # Pausa antes de mostrar el menú nuevamente
        input("\nPresiona ENTER para continuar...")
        print("\n" * 2)  # Espaciado

if __name__ == "__main__":
    main()
