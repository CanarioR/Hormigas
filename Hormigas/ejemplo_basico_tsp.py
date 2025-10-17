"""
EJEMPLO BÁSICO: Algoritmo de Colonia de Hormigas para el Problema del Vendedor Viajero (TSP)

Este ejemplo implementa el algoritmo básico ACO para resolver el problema del vendedor viajero.
El objetivo es encontrar el camino más corto que visite todas las ciudades exactamente una vez.

Conceptos clave:
- Feromonas: Rastros químicos que las hormigas depositan
- Heurística: Información adicional (distancia entre ciudades)
- Evaporación: Las feromonas se evaporan con el tiempo
- Refuerzo: Las mejores rutas reciben más feromonas
"""

import numpy as np
import random
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Tuple
import math

@dataclass
class Ciudad:
    """Representa una ciudad con coordenadas x, y"""
    id: int
    x: float
    y: float
    
    def distancia_a(self, otra_ciudad: 'Ciudad') -> float:
        """Calcula la distancia euclidiana a otra ciudad"""
        return math.sqrt((self.x - otra_ciudad.x)**2 + (self.y - otra_ciudad.y)**2)

class ColoniaDeHormigas:
    def __init__(self, ciudades: List[Ciudad], num_hormigas: int = 20, alpha: float = 1.0, 
                 beta: float = 2.0, rho: float = 0.1, q: float = 100.0, max_iteraciones: int = 100):
        """
        Inicializa la colonia de hormigas
        
        Parámetros:
        - ciudades: Lista de ciudades a visitar
        - num_hormigas: Número de hormigas en la colonia
        - alpha: Influencia de las feromonas (α)
        - beta: Influencia de la heurística (β) 
        - rho: Factor de evaporación (ρ)
        - q: Constante para el cálculo de feromonas
        - max_iteraciones: Número máximo de iteraciones
        """
        self.ciudades = ciudades
        self.num_ciudades = len(ciudades)
        self.num_hormigas = num_hormigas
        self.alpha = alpha  # Importancia de las feromonas
        self.beta = beta    # Importancia de la heurística (distancia)
        self.rho = rho      # Factor de evaporación
        self.q = q          # Constante para depositar feromonas
        self.max_iteraciones = max_iteraciones
        
        # Matriz de distancias entre ciudades
        self.distancias = self._calcular_matriz_distancias()
        
        # Matriz de feromonas (inicializada con valores pequeños)
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades)) * 0.1
        
        # Información heurística (inverso de la distancia)
        self.heuristica = 1.0 / (self.distancias + np.eye(self.num_ciudades))
        
        # Mejor solución encontrada
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.historial_distancias = []
    
    def _calcular_matriz_distancias(self) -> np.ndarray:
        """Calcula la matriz de distancias entre todas las ciudades"""
        matriz = np.zeros((self.num_ciudades, self.num_ciudades))
        for i in range(self.num_ciudades):
            for j in range(self.num_ciudades):
                if i != j:
                    matriz[i][j] = self.ciudades[i].distancia_a(self.ciudades[j])
        return matriz
    
    def _construir_ruta(self) -> Tuple[List[int], float]:
        """Una hormiga construye una ruta completa"""
        # Comenzar en una ciudad aleatoria
        ciudad_actual = random.randint(0, self.num_ciudades - 1)
        ruta = [ciudad_actual]
        ciudades_no_visitadas = set(range(self.num_ciudades))
        ciudades_no_visitadas.remove(ciudad_actual)
        
        # Construir la ruta visitando todas las ciudades
        while ciudades_no_visitadas:
            siguiente_ciudad = self._seleccionar_siguiente_ciudad(ciudad_actual, ciudades_no_visitadas)
            ruta.append(siguiente_ciudad)
            ciudades_no_visitadas.remove(siguiente_ciudad)
            ciudad_actual = siguiente_ciudad
        
        # Calcular la distancia total de la ruta
        distancia_total = self._calcular_distancia_ruta(ruta)
        
        return ruta, distancia_total
    
    def _seleccionar_siguiente_ciudad(self, ciudad_actual: int, ciudades_disponibles: set) -> int:
        """Selecciona la siguiente ciudad usando la regla de transición de ACO"""
        probabilidades = []
        
        for ciudad in ciudades_disponibles:
            # Fórmula ACO: P = (τ^α) * (η^β)
            feromona = self.feromonas[ciudad_actual][ciudad] ** self.alpha
            heuristica_valor = self.heuristica[ciudad_actual][ciudad] ** self.beta
            probabilidad = feromona * heuristica_valor
            probabilidades.append(probabilidad)
        
        # Normalizar probabilidades
        suma_total = sum(probabilidades)
        if suma_total == 0:
            return random.choice(list(ciudades_disponibles))
        
        probabilidades = [p / suma_total for p in probabilidades]
        
        # Selección por ruleta
        r = random.random()
        acumulado = 0
        ciudades_lista = list(ciudades_disponibles)
        
        for i, prob in enumerate(probabilidades):
            acumulado += prob
            if r <= acumulado:
                return ciudades_lista[i]
        
        return ciudades_lista[-1]
    
    def _calcular_distancia_ruta(self, ruta: List[int]) -> float:
        """Calcula la distancia total de una ruta (incluyendo regreso al inicio)"""
        distancia = 0
        for i in range(len(ruta)):
            ciudad_origen = ruta[i]
            ciudad_destino = ruta[(i + 1) % len(ruta)]  # Regreso al inicio
            distancia += self.distancias[ciudad_origen][ciudad_destino]
        return distancia
    
    def _actualizar_feromonas(self, rutas: List[Tuple[List[int], float]]):
        """Actualiza las feromonas después de que todas las hormigas han construido sus rutas"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Depósito de feromonas
        for ruta, distancia in rutas:
            cantidad_feromona = self.q / distancia  # Mejores rutas depositan más
            
            for i in range(len(ruta)):
                ciudad_origen = ruta[i]
                ciudad_destino = ruta[(i + 1) % len(ruta)]
                
                # Depósito bidireccional
                self.feromonas[ciudad_origen][ciudad_destino] += cantidad_feromona
                self.feromonas[ciudad_destino][ciudad_origen] += cantidad_feromona
    
    def resolver(self, mostrar_progreso: bool = True) -> Tuple[List[int], float]:
        """Ejecuta el algoritmo completo"""
        print("🐜 Iniciando optimización por colonia de hormigas...")
        print(f"Ciudades: {self.num_ciudades}, Hormigas: {self.num_hormigas}")
        print("-" * 50)
        
        for iteracion in range(self.max_iteraciones):
            rutas_iteracion = []
            
            # Cada hormiga construye una ruta
            for _ in range(self.num_hormigas):
                ruta, distancia = self._construir_ruta()
                rutas_iteracion.append((ruta, distancia))
                
                # Actualizar mejor solución
                if distancia < self.mejor_distancia:
                    self.mejor_distancia = distancia
                    self.mejor_ruta = ruta.copy()
            
            # Actualizar feromonas
            self._actualizar_feromonas(rutas_iteracion)
            
            # Guardar progreso
            self.historial_distancias.append(self.mejor_distancia)
            
            # Mostrar progreso
            if mostrar_progreso and (iteracion + 1) % 10 == 0:
                print(f"Iteración {iteracion + 1:3d}: Mejor distancia = {self.mejor_distancia:.2f}")
        
        print(f"\n✅ Optimización completada!")
        print(f"🏆 Mejor distancia encontrada: {self.mejor_distancia:.2f}")
        print(f"🗺️  Mejor ruta: {' → '.join(map(str, self.mejor_ruta))} → {self.mejor_ruta[0]}")
        
        return self.mejor_ruta, self.mejor_distancia
    
    def visualizar_resultados(self):
        """Visualiza la mejor ruta encontrada y la convergencia del algoritmo"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Gráfico 1: Mejor ruta encontrada
        ax1.set_title("🐜 Mejor Ruta Encontrada", fontsize=14, fontweight='bold')
        
        # Dibujar ciudades
        x_coords = [ciudad.x for ciudad in self.ciudades]
        y_coords = [ciudad.y for ciudad in self.ciudades]
        ax1.scatter(x_coords, y_coords, c='red', s=100, zorder=5)
        
        # Etiquetar ciudades
        for i, ciudad in enumerate(self.ciudades):
            ax1.annotate(f'C{i}', (ciudad.x, ciudad.y), xytext=(5, 5), 
                        textcoords='offset points', fontweight='bold')
        
        # Dibujar la mejor ruta
        if self.mejor_ruta:
            ruta_x = [self.ciudades[i].x for i in self.mejor_ruta] + [self.ciudades[self.mejor_ruta[0]].x]
            ruta_y = [self.ciudades[i].y for i in self.mejor_ruta] + [self.ciudades[self.mejor_ruta[0]].y]
            ax1.plot(ruta_x, ruta_y, 'b-', linewidth=2, alpha=0.7)
            ax1.plot(ruta_x, ruta_y, 'bo', markersize=4)
        
        ax1.set_xlabel("Coordenada X")
        ax1.set_ylabel("Coordenada Y")
        ax1.grid(True, alpha=0.3)
        
        # Gráfico 2: Convergencia del algoritmo
        ax2.set_title("📈 Convergencia del Algoritmo", fontsize=14, fontweight='bold')
        ax2.plot(self.historial_distancias, 'g-', linewidth=2)
        ax2.set_xlabel("Iteración")
        ax2.set_ylabel("Mejor Distancia")
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()

def crear_ciudades_ejemplo() -> List[Ciudad]:
    """Crea un conjunto de ciudades de ejemplo"""
    # Ciudades distribuidas aleatoriamente
    random.seed(42)  # Para resultados reproducibles
    ciudades = []
    
    # Generar ciudades aleatorias
    for i in range(8):
        x = random.uniform(0, 100)
        y = random.uniform(0, 100)
        ciudades.append(Ciudad(i, x, y))
    
    return ciudades

def ejemplo_basico():
    """Ejemplo básico de uso del algoritmo"""
    print("=" * 60)
    print("🐜 ALGORITMO DE COLONIA DE HORMIGAS - EJEMPLO BÁSICO")
    print("   Problema del Vendedor Viajero (TSP)")
    print("=" * 60)
    
    # Crear ciudades de ejemplo
    ciudades = crear_ciudades_ejemplo()
    
    print("\n📍 Ciudades creadas:")
    for ciudad in ciudades:
        print(f"   Ciudad {ciudad.id}: ({ciudad.x:.1f}, {ciudad.y:.1f})")
    
    # Crear y configurar la colonia
    colonia = ColoniaDeHormigas(
        ciudades=ciudades,
        num_hormigas=15,      # Número de hormigas
        alpha=1.0,           # Influencia de feromonas
        beta=2.0,            # Influencia de distancia
        rho=0.1,             # Evaporación
        q=100.0,             # Constante de depósito
        max_iteraciones=50   # Iteraciones
    )
    
    # Resolver el problema
    mejor_ruta, mejor_distancia = colonia.resolver()
    
    # Visualizar resultados
    colonia.visualizar_resultados()
    
    return colonia

if __name__ == "__main__":
    colonia = ejemplo_basico()
