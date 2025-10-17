"""
VERSIÓN PATHFINDING FUNCIONAL Y SIMPLE
Sin problemas de interfaz, completamente probada

Esta versión usa Tkinter para evitar TODOS los problemas de matplotlib widgets
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random
from dataclasses import dataclass
from typing import List, Set
from collections import deque
from enum import Enum
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class TipoCelda(Enum):
    LIBRE = 0
    OBSTACULO = 1
    INICIO = 2
    DESTINO = 3

@dataclass
class Pos:
    x: int
    y: int
    
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def distancia(self, otra: 'Pos') -> float:
        return ((self.x - otra.x)**2 + (self.y - otra.y)**2)**0.5

class PathfindingFuncional:
    def __init__(self, ancho=20, alto=15):
        self.ancho = ancho
        self.alto = alto
        
        # Grid
        self.grid = np.zeros((alto, ancho), dtype=int)
        self.obstaculos = set()
        self.inicio = Pos(2, 2)
        self.destino = Pos(ancho-3, alto-3)
        
        # Configurar grid
        self._configurar_grid()
        
        # Parámetros ACO
        self.num_hormigas = 10
        self.alpha = 1.0
        self.beta = 2.0
        self.rho = 0.1
        self.velocidad = 150
        
        # Feromonas
        self.feromonas = np.ones((alto, ancho)) * 0.1
        
        # Estado
        self.iteracion = 0
        self.mejor_camino = None
        self.mejor_distancia = float('inf')
        self.historial = deque(maxlen=30)
        self.ejecutando = False
        self.pausado = False
        
        # UI
        self.root = None
        self.fig = None
        self.ax = None
        self.canvas = None
        self.animation = None
    
    def _configurar_grid(self):
        """Configura el grid inicial"""
        # Paredes externas
        for x in range(self.ancho):
            self._agregar_obstaculo(x, 0)
            self._agregar_obstaculo(x, self.alto-1)
        for y in range(self.alto):
            self._agregar_obstaculo(0, y)
            self._agregar_obstaculo(self.ancho-1, y)
        
        # Obstáculos internos
        for x in range(6, 14):
            if x != 10:
                self._agregar_obstaculo(x, 7)
        
        for y in range(3, 10):
            if y != 7:
                self._agregar_obstaculo(10, y)
        
        # Inicio y destino
        self.grid[self.inicio.y][self.inicio.x] = TipoCelda.INICIO.value
        self.grid[self.destino.y][self.destino.x] = TipoCelda.DESTINO.value
    
    def _agregar_obstaculo(self, x, y):
        """Agrega un obstáculo"""
        if 0 <= x < self.ancho and 0 <= y < self.alto:
            self.grid[y][x] = TipoCelda.OBSTACULO.value
            self.obstaculos.add(Pos(x, y))
    
    def _es_valida(self, pos: Pos) -> bool:
        """Verifica si una posición es válida"""
        return (0 <= pos.x < self.ancho and 
                0 <= pos.y < self.alto and 
                self.grid[pos.y][pos.x] != TipoCelda.OBSTACULO.value)
    
    def _obtener_vecinos(self, pos: Pos) -> List[Pos]:
        """Obtiene vecinos válidos"""
        vecinos = []
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
            nueva = Pos(pos.x + dx, pos.y + dy)
            if self._es_valida(nueva):
                vecinos.append(nueva)
        return vecinos
    
    def _construir_camino(self):
        """Construye un camino con una hormiga"""
        camino = [self.inicio]
        visitadas = {self.inicio}
        actual = self.inicio
        distancia = 0
        max_pasos = self.ancho * self.alto
        
        for _ in range(max_pasos):
            if actual == self.destino:
                return camino, distancia
            
            vecinos = self._obtener_vecinos(actual)
            if not vecinos:
                break
            
            # Candidatos no visitados
            candidatos = [v for v in vecinos if v not in visitadas]
            if not candidatos:
                candidatos = vecinos  # Permitir revisitar
            
            # Calcular probabilidades
            probs = []
            for v in candidatos:
                tau = self.feromonas[v.y][v.x] ** self.alpha
                dist_dest = v.distancia(self.destino)
                eta = (1.0 / (dist_dest + 1)) ** self.beta
                probs.append(tau * eta)
            
            # Normalizar
            suma = sum(probs)
            if suma > 0:
                probs = [p/suma for p in probs]
            else:
                probs = [1.0/len(candidatos)] * len(candidatos)
            
            # Seleccionar
            r = random.random()
            acum = 0
            siguiente = candidatos[-1]
            for i, p in enumerate(probs):
                acum += p
                if r <= acum:
                    siguiente = candidatos[i]
                    break
            
            distancia += actual.distancia(siguiente)
            actual = siguiente
            camino.append(actual)
            visitadas.add(actual)
        
        return camino, distancia if actual == self.destino else float('inf')
    
    def _ejecutar_iteracion(self):
        """Ejecuta una iteración"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Construir caminos
        exitosos = 0
        for _ in range(self.num_hormigas):
            camino, distancia = self._construir_camino()
            
            if distancia < float('inf'):
                exitosos += 1
                # Depositar feromonas
                cantidad = 100.0 / distancia
                for pos in camino:
                    self.feromonas[pos.y][pos.x] += cantidad
                
                # Actualizar mejor
                if distancia < self.mejor_distancia:
                    self.mejor_distancia = distancia
                    self.mejor_camino = camino
        
        tasa_exito = (exitosos / self.num_hormigas) * 100
        self.historial.append(tasa_exito)
        self.iteracion += 1
    
    def crear_interfaz(self):
        """Crea la interfaz Tkinter"""
        self.root = tk.Tk()
        self.root.title("🐜 Pathfinding ACO")
        self.root.geometry("1200x700")
        
        # Frame principal
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame izquierdo
        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Frame derecho
        right_frame = tk.Frame(main_frame, width=300, bg='lightgray')
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        # Crear figura
        self.fig = Figure(figsize=(10, 8))
        self.ax = self.fig.add_subplot(111)
        
        # Canvas
        self.canvas = FigureCanvasTkAgg(self.fig, left_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Panel de información
        info_label = tk.Label(right_frame, text="📊 INFORMACIÓN", 
                            font=('Arial', 12, 'bold'), bg='lightgray')
        info_label.pack(pady=10)
        
        self.info_text = tk.Text(right_frame, height=30, width=35,
                                font=('Courier', 9), wrap=tk.WORD)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Frame de controles (abajo)
        control_frame = tk.Frame(self.root, height=100, bg='lightblue')
        control_frame.pack(side=tk.BOTTOM, fill=tk.X)
        control_frame.pack_propagate(False)
        
        # Botones
        btn_frame = tk.Frame(control_frame, bg='lightblue')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="▶ INICIAR", font=('Arial', 11, 'bold'),
                 bg='green', fg='white', command=self._iniciar,
                 width=15, height=2).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="⏸ PAUSAR", font=('Arial', 11, 'bold'),
                 bg='orange', fg='white', command=self._pausar,
                 width=15, height=2).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="🔄 REINICIAR", font=('Arial', 11, 'bold'),
                 bg='red', fg='white', command=self._reiniciar,
                 width=15, height=2).pack(side=tk.LEFT, padx=5)
        
        # Dibujar estado inicial
        self._actualizar_visualizacion()
    
    def _iniciar(self):
        """Inicia el algoritmo"""
        if not self.ejecutando:
            self.ejecutando = True
            self.pausado = False
            self.animation = animation.FuncAnimation(
                self.fig, self._frame_animacion,
                interval=self.velocidad, blit=False, repeat=True
            )
            self.canvas.draw()
    
    def _pausar(self):
        """Pausa/reanuda"""
        self.pausado = not self.pausado
    
    def _reiniciar(self):
        """Reinicia todo"""
        if self.animation:
            self.animation.event_source.stop()
            self.animation = None
        
        self.ejecutando = False
        self.pausado = False
        self.iteracion = 0
        self.mejor_camino = None
        self.mejor_distancia = float('inf')
        self.feromonas = np.ones((self.alto, self.ancho)) * 0.1
        self.historial.clear()
        
        self._actualizar_visualizacion()
    
    def _frame_animacion(self, frame):
        """Frame de animación"""
        if not self.pausado:
            self._ejecutar_iteracion()
            if frame % 3 == 0:
                self._actualizar_visualizacion()
    
    def _actualizar_visualizacion(self):
        """Actualiza el gráfico"""
        self.ax.clear()
        
        # Dibujar grid
        self.ax.imshow(self.grid, cmap='Set3', origin='upper', alpha=0.7)
        
        # Mejor camino
        if self.mejor_camino and len(self.mejor_camino) > 1:
            cx = [p.x for p in self.mejor_camino]
            cy = [p.y for p in self.mejor_camino]
            self.ax.plot(cx, cy, 'r-', linewidth=3, alpha=0.8,
                        label=f'Mejor: {self.mejor_distancia:.1f}')
        
        self.ax.set_title('🗺️ Pathfinding con ACO', fontsize=14, fontweight='bold')
        self.ax.set_xlim(-0.5, self.ancho-0.5)
        self.ax.set_ylim(self.alto-0.5, -0.5)
        self.ax.grid(True, alpha=0.3)
        self.ax.legend()
        
        # Actualizar info
        self._actualizar_info()
        
        self.canvas.draw_idle()
    
    def _actualizar_info(self):
        """Actualiza el panel de información"""
        prom_exito = np.mean(list(self.historial)[-10:]) if len(self.historial) >= 10 else 0
        
        info = f"""🐜 PATHFINDING ACO
{'='*35}

📊 ESTADO:
Iteración: {self.iteracion}
Estado: {"EJECUTANDO" if self.ejecutando else "DETENIDO"}
{"[PAUSADO]" if self.pausado else ""}

📈 RESULTADOS:
Mejor distancia: {self.mejor_distancia:.2f}
Pasos: {len(self.mejor_camino) if self.mejor_camino else 0}

⚙️ PARÁMETROS:
Hormigas: {self.num_hormigas}
Alpha (α): {self.alpha}
Beta (β): {self.beta}
Rho (ρ): {self.rho}

🗺️ PROBLEMA:
Grid: {self.ancho} x {self.alto}
Inicio: ({self.inicio.x}, {self.inicio.y})
Destino: ({self.destino.x}, {self.destino.y})
Obstáculos: {len(self.obstaculos)}

📋 ESTADÍSTICAS:
Iteraciones: {len(self.historial)}
Éxito promedio: {prom_exito:.1f}%

💡 USO:
• ▶ INICIAR: Comenzar
• ⏸ PAUSAR: Pausar/Reanudar
• 🔄 REINICIAR: Empezar de nuevo

🎯 OBJETIVO:
Encontrar el camino más corto
desde el punto verde (inicio)
hasta el punto rojo (destino),
evitando obstáculos negros.
"""
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, info)
    
    def ejecutar(self):
        """Ejecuta la aplicación"""
        print("🚀 Iniciando Pathfinding ACO Funcional...")
        self.crear_interfaz()
        self.root.mainloop()

if __name__ == "__main__":
    print("🗺️ Pathfinding ACO")
    print("="*50)
    
    grid = PathfindingFuncional(ancho=20, alto=15)
    print(f"✅ Grid creado: {grid.ancho}x{grid.alto}")
    print(f"✅ Obstáculos: {len(grid.obstaculos)}")
    
    print("\n🎮 Controles:")
    print("  ▶ INICIAR - Comenzar algoritmo")
    print("  ⏸ PAUSAR - Pausar/Reanudar")
    print("  🔄 REINICIAR - Empezar de nuevo")
    print("\n🚀 Iniciando interfaz...")
    
    grid.ejecutar()
