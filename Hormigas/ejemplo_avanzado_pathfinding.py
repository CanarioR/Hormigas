"""
EJEMPLO AVANZADO: Algoritmo de Colonia de Hormigas para Búsqueda de Caminos con Obstáculos

Este ejemplo implementa un algoritmo ACO más sofisticado para encontrar el camino más corto
entre dos puntos en un grid con obstáculos. Es útil para robótica, videojuegos y navegación.

Conceptos avanzados:
- Grid discreto con obstáculos
- Múltiples objetivos (llegar al destino evitando obstáculos)
- Visualización en tiempo real
- Diferentes estrategias de depósito de feromonas
- Análisis de rendimiento
"""

import numpy as np
import random
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from dataclasses import dataclass
from typing import List, Tuple, Optional, Set
from enum import Enum
import time

class TipoCelda(Enum):
    LIBRE = 0
    OBSTACULO = 1
    INICIO = 2
    DESTINO = 3

@dataclass
class Posicion:
    """Representa una posición en el grid"""
    x: int
    y: int
    
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def distancia_manhattan(self, otra: 'Posicion') -> int:
        """Distancia Manhattan entre dos posiciones"""
        return abs(self.x - otra.x) + abs(self.y - otra.y)
    
    def distancia_euclidiana(self, otra: 'Posicion') -> float:
        """Distancia euclidiana entre dos posiciones"""
        return ((self.x - otra.x)**2 + (self.y - otra.y)**2)**0.5

class GridMundo:
    """Representa el mundo/entorno donde las hormigas buscan caminos"""
    
    def __init__(self, ancho: int, alto: int):
        self.ancho = ancho
        self.alto = alto
        self.grid = np.zeros((alto, ancho), dtype=int)
        self.inicio = None
        self.destino = None
        self.obstaculos = set()
    
    def es_posicion_valida(self, pos: Posicion) -> bool:
        """Verifica si una posición es válida (dentro del grid y no es obstáculo)"""
        return (0 <= pos.x < self.ancho and 
                0 <= pos.y < self.alto and 
                self.grid[pos.y][pos.x] != TipoCelda.OBSTACULO.value)
    
    def obtener_vecinos(self, pos: Posicion) -> List[Posicion]:
        """Obtiene los vecinos válidos de una posición (8-conectividad)"""
        vecinos = []
        # Movimientos: arriba, abajo, izq, der, y diagonales
        movimientos = [(-1, -1), (-1, 0), (-1, 1), (0, -1), 
                      (0, 1), (1, -1), (1, 0), (1, 1)]
        
        for dx, dy in movimientos:
            nuevo_pos = Posicion(pos.x + dx, pos.y + dy)
            if self.es_posicion_valida(nuevo_pos):
                vecinos.append(nuevo_pos)
        
        return vecinos
    
    def agregar_obstaculo(self, x: int, y: int):
        """Agrega un obstáculo en la posición especificada"""
        if 0 <= x < self.ancho and 0 <= y < self.alto:
            self.grid[y][x] = TipoCelda.OBSTACULO.value
            self.obstaculos.add(Posicion(x, y))
    
    def establecer_inicio(self, x: int, y: int):
        """Establece la posición de inicio"""
        self.inicio = Posicion(x, y)
        self.grid[y][x] = TipoCelda.INICIO.value
    
    def establecer_destino(self, x: int, y: int):
        """Establece la posición de destino"""
        self.destino = Posicion(x, y)
        self.grid[y][x] = TipoCelda.DESTINO.value
    
    def crear_laberinto_ejemplo(self):
        """Crea un laberinto de ejemplo con obstáculos"""
        # Limpiar grid
        self.grid.fill(TipoCelda.LIBRE.value)
        self.obstaculos.clear()
        
        # Crear paredes externas
        for x in range(self.ancho):
            self.agregar_obstaculo(x, 0)
            self.agregar_obstaculo(x, self.alto - 1)
        
        for y in range(self.alto):
            self.agregar_obstaculo(0, y)
            self.agregar_obstaculo(self.ancho - 1, y)
        
        # Crear algunos obstáculos internos
        # Pared vertical
        for y in range(5, 15):
            self.agregar_obstaculo(10, y)
        
        # Pared horizontal
        for x in range(15, 25):
            self.agregar_obstaculo(x, 8)
        
        # Obstáculos dispersos
        obstaculos_adicionales = [(5, 5), (6, 5), (7, 5), (15, 15), 
                                 (16, 15), (20, 5), (25, 12), (8, 12)]
        for x, y in obstaculos_adicionales:
            self.agregar_obstaculo(x, y)
        
        # Establecer inicio y destino
        self.establecer_inicio(2, 2)
        self.establecer_destino(28, 18)

class HormigaBuscadora:
    """Una hormiga que busca caminos en el grid"""
    
    def __init__(self, mundo: GridMundo, id_hormiga: int):
        self.mundo = mundo
        self.id = id_hormiga
        self.posicion_actual = None
        self.camino = []
        self.visitadas = set()
        self.exito = False
        self.distancia_recorrida = 0
    
    def reiniciar(self):
        """Reinicia la hormiga para una nueva búsqueda"""
        self.posicion_actual = self.mundo.inicio
        self.camino = [self.posicion_actual]
        self.visitadas = {self.posicion_actual}
        self.exito = False
        self.distancia_recorrida = 0
    
    def buscar_camino(self, feromonas: np.ndarray, alpha: float, beta: float, 
                     max_pasos: int = 1000) -> bool:
        """Busca un camino desde inicio hasta destino"""
        self.reiniciar()
        pasos = 0
        
        while pasos < max_pasos and not self.exito:
            if self.posicion_actual == self.mundo.destino:
                self.exito = True
                break
            
            # Obtener vecinos válidos no visitados (con alguna probabilidad de revisitar)
            vecinos = self.mundo.obtener_vecinos(self.posicion_actual)
            candidatos = []
            
            for vecino in vecinos:
                # Permitir revisitar con baja probabilidad si no hay opciones
                if vecino not in self.visitadas or (len(vecinos) == 1 and random.random() < 0.1):
                    candidatos.append(vecino)
            
            if not candidatos:
                # Sin opciones válidas, retroceder o terminar
                if len(self.camino) > 1:
                    self.camino.pop()
                    self.posicion_actual = self.camino[-1]
                else:
                    break
                continue
            
            # Seleccionar siguiente posición usando ACO
            siguiente = self._seleccionar_siguiente_posicion(candidatos, feromonas, alpha, beta)
            
            # Mover a la siguiente posición
            self.posicion_actual = siguiente
            self.camino.append(siguiente)
            self.visitadas.add(siguiente)
            
            # Calcular distancia (euclidiana para movimientos diagonales)
            if len(self.camino) > 1:
                pos_anterior = self.camino[-2]
                self.distancia_recorrida += pos_anterior.distancia_euclidiana(siguiente)
            
            pasos += 1
        
        return self.exito
    
    def _seleccionar_siguiente_posicion(self, candidatos: List[Posicion], 
                                       feromonas: np.ndarray, alpha: float, beta: float) -> Posicion:
        """Selecciona la siguiente posición usando la regla de transición ACO"""
        if not candidatos:
            return self.posicion_actual
        
        probabilidades = []
        
        for candidato in candidatos:
            # Feromona en la posición candidata
            tau = feromonas[candidato.y][candidato.x] ** alpha
            
            # Heurística: inverso de la distancia al destino
            distancia_destino = candidato.distancia_euclidiana(self.mundo.destino)
            eta = (1.0 / (distancia_destino + 1)) ** beta
            
            # Penalizar posiciones ya visitadas
            penalizacion = 0.1 if candidato in self.visitadas else 1.0
            
            probabilidad = tau * eta * penalizacion
            probabilidades.append(probabilidad)
        
        # Normalizar probabilidades
        suma_total = sum(probabilidades)
        if suma_total == 0:
            return random.choice(candidatos)
        
        probabilidades = [p / suma_total for p in probabilidades]
        
        # Selección por ruleta
        r = random.random()
        acumulado = 0
        
        for i, prob in enumerate(probabilidades):
            acumulado += prob
            if r <= acumulado:
                return candidatos[i]
        
        return candidatos[-1]

class ACOBuscadorCaminos:
    """Algoritmo de Colonia de Hormigas para búsqueda de caminos"""
    
    def __init__(self, mundo: GridMundo, num_hormigas: int = 30, alpha: float = 1.0,
                 beta: float = 2.0, rho: float = 0.1, q: float = 100.0):
        self.mundo = mundo
        self.num_hormigas = num_hormigas
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.q = q
        
        # Matriz de feromonas
        self.feromonas = np.ones((mundo.alto, mundo.ancho)) * 0.1
        
        # Crear hormigas
        self.hormigas = [HormigaBuscadora(mundo, i) for i in range(num_hormigas)]
        
        # Mejor solución
        self.mejor_camino = None
        self.mejor_distancia = float('inf')
        self.historial_convergencia = []
        self.caminos_exitosos = []
    
    def resolver(self, max_iteraciones: int = 100, mostrar_progreso: bool = True) -> Optional[List[Posicion]]:
        """Ejecuta el algoritmo ACO para encontrar el mejor camino"""
        print("🐜 Iniciando búsqueda de caminos con ACO...")
        print(f"Grid: {self.mundo.ancho}x{self.mundo.alto}, Hormigas: {self.num_hormigas}")
        print(f"Inicio: ({self.mundo.inicio.x}, {self.mundo.inicio.y})")
        print(f"Destino: ({self.mundo.destino.x}, {self.mundo.destino.y})")
        print("-" * 60)
        
        for iteracion in range(max_iteraciones):
            caminos_iteracion = []
            hormigas_exitosas = 0
            
            # Cada hormiga busca un camino
            for hormiga in self.hormigas:
                if hormiga.buscar_camino(self.feromonas, self.alpha, self.beta):
                    caminos_iteracion.append((hormiga.camino.copy(), hormiga.distancia_recorrida))
                    hormigas_exitosas += 1
                    
                    # Actualizar mejor solución
                    if hormiga.distancia_recorrida < self.mejor_distancia:
                        self.mejor_distancia = hormiga.distancia_recorrida
                        self.mejor_camino = hormiga.camino.copy()
            
            # Actualizar feromonas
            self._actualizar_feromonas(caminos_iteracion)
            
            # Guardar estadísticas
            self.historial_convergencia.append(self.mejor_distancia)
            
            if mostrar_progreso and (iteracion + 1) % 10 == 0:
                print(f"Iteración {iteracion + 1:3d}: "
                      f"Éxitos: {hormigas_exitosas:2d}/{self.num_hormigas} | "
                      f"Mejor distancia: {self.mejor_distancia:.2f}")
            
            # Criterio de parada temprana
            if hormigas_exitosas == 0 and iteracion > 20:
                print(f"\n⚠️  Sin soluciones en iteración {iteracion + 1}. Deteniendo búsqueda.")
                break
        
        if self.mejor_camino:
            print(f"\n✅ ¡Camino encontrado!")
            print(f"🏆 Distancia: {self.mejor_distancia:.2f}")
            print(f"📏 Longitud del camino: {len(self.mejor_camino)} pasos")
        else:
            print(f"\n❌ No se encontró camino válido.")
        
        return self.mejor_camino
    
    def _actualizar_feromonas(self, caminos: List[Tuple[List[Posicion], float]]):
        """Actualiza las feromonas basándose en los caminos encontrados"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Depósito de feromonas
        for camino, distancia in caminos:
            if distancia > 0:
                cantidad = self.q / distancia  # Mejores caminos depositan más
                
                for pos in camino:
                    self.feromonas[pos.y][pos.x] += cantidad
        
        # Refuerzo del mejor camino global
        if self.mejor_camino:
            cantidad_extra = self.q / self.mejor_distancia
            for pos in self.mejor_camino:
                self.feromonas[pos.y][pos.x] += cantidad_extra * 0.5
    
    def visualizar_resultados(self, mostrar_animacion: bool = False):
        """Visualiza los resultados del algoritmo"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Gráfico 1: Grid con obstáculos y mejor camino
        ax1.set_title("🗺️  Grid con Mejor Camino Encontrado", fontsize=12, fontweight='bold')
        
        # Mostrar grid
        grid_visual = self.mundo.grid.copy().astype(float)
        
        # Colorear el mejor camino
        if self.mejor_camino:
            for i, pos in enumerate(self.mejor_camino):
                grid_visual[pos.y][pos.x] = 4 + i * 0.1  # Gradiente para mostrar dirección
        
        im1 = ax1.imshow(grid_visual, cmap='viridis', origin='upper')
        ax1.set_xlabel("X")
        ax1.set_ylabel("Y")
        
        # Leyenda personalizada
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='darkblue', label='Libre'),
            Patch(facecolor='black', label='Obstáculo'), 
            Patch(facecolor='yellow', label='Camino'),
            Patch(facecolor='red', label='Inicio/Destino')
        ]
        ax1.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(1, 1))
        
        # Gráfico 2: Mapa de feromonas
        ax2.set_title("🧪 Concentración de Feromonas", fontsize=12, fontweight='bold')
        
        # Crear máscara para obstáculos
        feromonas_visual = self.feromonas.copy()
        feromonas_visual[self.mundo.grid == TipoCelda.OBSTACULO.value] = 0
        
        im2 = ax2.imshow(feromonas_visual, cmap='Reds', origin='upper')
        ax2.set_xlabel("X")
        ax2.set_ylabel("Y")
        plt.colorbar(im2, ax=ax2, shrink=0.8)
        
        # Gráfico 3: Convergencia del algoritmo
        ax3.set_title("📈 Convergencia del Algoritmo", fontsize=12, fontweight='bold')
        if self.historial_convergencia:
            ax3.plot(self.historial_convergencia, 'b-', linewidth=2)
            ax3.set_xlabel("Iteración")
            ax3.set_ylabel("Mejor Distancia")
            ax3.grid(True, alpha=0.3)
        
        # Gráfico 4: Estadísticas del camino
        ax4.set_title("📊 Análisis del Mejor Camino", fontsize=12, fontweight='bold')
        if self.mejor_camino:
            # Calcular estadísticas del camino
            distancias_segmento = []
            for i in range(1, len(self.mejor_camino)):
                dist = self.mejor_camino[i-1].distancia_euclidiana(self.mejor_camino[i])
                distancias_segmento.append(dist)
            
            ax4.plot(range(len(distancias_segmento)), distancias_segmento, 'g-o', markersize=4)
            ax4.set_xlabel("Segmento del Camino")
            ax4.set_ylabel("Distancia del Segmento")
            ax4.grid(True, alpha=0.3)
            
            # Agregar estadísticas como texto
            stats_text = f"""
            Pasos totales: {len(self.mejor_camino)}
            Distancia total: {self.mejor_distancia:.2f}
            Distancia promedio por paso: {np.mean(distancias_segmento):.2f}
            Distancia máxima por paso: {np.max(distancias_segmento):.2f}
            """
            ax4.text(0.02, 0.98, stats_text, transform=ax4.transAxes, 
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        plt.tight_layout()
        plt.show()
    
    def crear_animacion(self, nombre_archivo: str = "aco_pathfinding.gif"):
        """Crea una animación del proceso de búsqueda"""
        print("🎬 Creando animación del proceso de búsqueda...")
        # Implementación de animación (simplificada por brevedad)
        pass

def crear_mundo_ejemplo() -> GridMundo:
    """Crea un mundo de ejemplo para demostrar el algoritmo"""
    mundo = GridMundo(30, 20)
    mundo.crear_laberinto_ejemplo()
    return mundo

def ejemplo_avanzado():
    """Ejemplo avanzado de búsqueda de caminos con obstáculos"""
    print("=" * 70)
    print("🐜 ALGORITMO DE COLONIA DE HORMIGAS - EJEMPLO AVANZADO")
    print("   Búsqueda de Caminos con Obstáculos")
    print("=" * 70)
    
    # Crear mundo con obstáculos
    mundo = crear_mundo_ejemplo()
    
    print(f"\n🗺️  Mundo creado: {mundo.ancho}x{mundo.alto}")
    print(f"📍 Inicio: ({mundo.inicio.x}, {mundo.inicio.y})")
    print(f"🎯 Destino: ({mundo.destino.x}, {mundo.destino.y})")
    print(f"🚧 Obstáculos: {len(mundo.obstaculos)}")
    
    # Crear y configurar el algoritmo ACO
    aco = ACOBuscadorCaminos(
        mundo=mundo,
        num_hormigas=25,     # Número de hormigas
        alpha=1.0,           # Influencia de feromonas
        beta=3.0,            # Influencia de heurística (mayor que en TSP)
        rho=0.05,            # Evaporación más lenta
        q=100.0              # Constante de depósito
    )
    
    # Resolver el problema
    inicio_tiempo = time.time()
    mejor_camino = aco.resolver(max_iteraciones=80)
    tiempo_total = time.time() - inicio_tiempo
    
    print(f"\n⏱️  Tiempo de ejecución: {tiempo_total:.2f} segundos")
    
    if mejor_camino:
        # Mostrar detalles del camino
        print(f"\n🛤️  Detalles del camino:")
        print(f"   Pasos: {len(mejor_camino)}")
        print(f"   Distancia euclidiana directa: {mundo.inicio.distancia_euclidiana(mundo.destino):.2f}")
        print(f"   Distancia del camino encontrado: {aco.mejor_distancia:.2f}")
        print(f"   Factor de desviación: {aco.mejor_distancia / mundo.inicio.distancia_euclidiana(mundo.destino):.2f}x")
        
        # Visualizar resultados
        aco.visualizar_resultados()
    else:
        print("\n❌ No se pudo encontrar un camino válido.")
        # Aún así mostrar los resultados parciales
        aco.visualizar_resultados()
    
    return aco, mundo

# Función adicional para comparar diferentes configuraciones
def comparar_configuraciones():
    """Compara diferentes configuraciones del algoritmo ACO"""
    print("\n" + "="*70)
    print("🔬 COMPARACIÓN DE CONFIGURACIONES")
    print("="*70)
    
    mundo = crear_mundo_ejemplo()
    configuraciones = [
        {"nombre": "Conservador", "alpha": 0.5, "beta": 2.0, "rho": 0.05, "hormigas": 20},
        {"nombre": "Balanceado", "alpha": 1.0, "beta": 3.0, "rho": 0.1, "hormigas": 25},
        {"nombre": "Explorativo", "alpha": 2.0, "beta": 1.0, "rho": 0.15, "hormigas": 30},
        {"nombre": "Heurístico", "alpha": 0.5, "beta": 5.0, "rho": 0.08, "hormigas": 15}
    ]
    
    resultados = []
    
    for config in configuraciones:
        print(f"\n🧪 Probando configuración: {config['nombre']}")
        
        aco = ACOBuscadorCaminos(
            mundo=mundo,
            num_hormigas=config["hormigas"],
            alpha=config["alpha"],
            beta=config["beta"],
            rho=config["rho"]
        )
        
        inicio = time.time()
        camino = aco.resolver(max_iteraciones=50, mostrar_progreso=False)
        tiempo = time.time() - inicio
        
        resultado = {
            "nombre": config["nombre"],
            "distancia": aco.mejor_distancia if camino else float('inf'),
            "tiempo": tiempo,
            "exito": camino is not None,
            "pasos": len(camino) if camino else 0
        }
        resultados.append(resultado)
        
        print(f"   Resultado: {'✅' if resultado['exito'] else '❌'} "
              f"Distancia: {resultado['distancia']:.2f} "
              f"Tiempo: {resultado['tiempo']:.2f}s")
    
    # Mostrar resumen
    print(f"\n📊 RESUMEN DE COMPARACIÓN:")
    print("-" * 50)
    for resultado in resultados:
        print(f"{resultado['nombre']:12s}: "
              f"{'✅' if resultado['exito'] else '❌'} "
              f"Dist: {resultado['distancia']:6.2f} "
              f"Tiempo: {resultado['tiempo']:5.2f}s "
              f"Pasos: {resultado['pasos']:3d}")
    
    return resultados

if __name__ == "__main__":
    # Ejecutar ejemplo avanzado
    aco, mundo = ejemplo_avanzado()
    
    # Ejecutar comparación (opcional)
    respuesta = input("\n¿Deseas ejecutar la comparación de configuraciones? (s/n): ")
    if respuesta.lower() in ['s', 'si', 'yes', 'y']:
        comparar_configuraciones()
