"""
VERSIÓN ACO FUNCIONAL Y SIMPLE
Sin problemas de interfaz, completamente probada

Esta versión usa Tkinter para evitar TODOS los problemas de matplotlib widgets
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random
from dataclasses import dataclass
from typing import List
from collections import deque
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

@dataclass
class Ciudad:
    id: int
    x: float
    y: float
    
    def distancia_a(self, otra: 'Ciudad') -> float:
        return np.sqrt((self.x - otra.x)**2 + (self.y - otra.y)**2)

class ACOFuncional:
    def __init__(self, ciudades: List[Ciudad]):
        self.ciudades = ciudades
        self.num_ciudades = len(ciudades)
        
        # Parámetros ACO
        self.num_hormigas = 15
        self.alpha = 1.0
        self.beta = 2.0
        self.rho = 0.1
        self.velocidad = 100
        
        # Matrices
        self.distancias = self._calcular_distancias()
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades))
        
        # Estado
        self.iteracion = 0
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.historial = deque(maxlen=50)
        self.ejecutando = False
        self.pausado = False
        
        # UI
        self.root = None
        self.fig = None
        self.ax = None
        self.canvas = None
        self.animation = None
        
    def _calcular_distancias(self):
        n = self.num_ciudades
        matriz = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    matriz[i][j] = self.ciudades[i].distancia_a(self.ciudades[j])
        return matriz
    
    def _construir_solucion(self):
        """Construye una solución con una hormiga"""
        ruta = []
        visitadas = set()
        actual = random.randint(0, self.num_ciudades - 1)
        ruta.append(actual)
        visitadas.add(actual)
        distancia = 0
        
        # Construir tour
        while len(visitadas) < self.num_ciudades:
            candidatos = [i for i in range(self.num_ciudades) if i not in visitadas]
            
            # Calcular probabilidades
            probs = []
            for c in candidatos:
                tau = self.feromonas[actual][c] ** self.alpha
                eta = (1.0 / self.distancias[actual][c]) ** self.beta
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
            
            distancia += self.distancias[actual][siguiente]
            actual = siguiente
            ruta.append(actual)
            visitadas.add(actual)
        
        # Volver al inicio
        distancia += self.distancias[ruta[-1]][ruta[0]]
        ruta.append(ruta[0])
        
        return ruta, distancia
    
    def _ejecutar_iteracion(self):
        """Ejecuta una iteración del ACO"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Construir soluciones
        mejor_iter = float('inf')
        for _ in range(self.num_hormigas):
            ruta, distancia = self._construir_solucion()
            
            # Depositar feromonas
            cantidad = 100.0 / distancia
            for i in range(len(ruta)-1):
                a, b = ruta[i], ruta[i+1]
                self.feromonas[a][b] += cantidad
                self.feromonas[b][a] += cantidad
            
            # Actualizar mejor
            if distancia < self.mejor_distancia:
                self.mejor_distancia = distancia
                self.mejor_ruta = ruta
            
            mejor_iter = min(mejor_iter, distancia)
        
        self.historial.append(mejor_iter)
        self.iteracion += 1
    
    def crear_interfaz(self):
        """Crea la interfaz Tkinter"""
        self.root = tk.Tk()
        self.root.title("🐜 ACO - Algoritmo de Colonia de Hormigas")
        self.root.geometry("1200x700")
        
        # Frame principal
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame izquierdo para gráfico
        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Frame derecho para info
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
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades))
        self.historial.clear()
        
        self._actualizar_visualizacion()
    
    def _frame_animacion(self, frame):
        """Frame de animación"""
        if not self.pausado:
            self._ejecutar_iteracion()
            if frame % 5 == 0:  # Actualizar cada 5 frames
                self._actualizar_visualizacion()
    
    def _actualizar_visualizacion(self):
        """Actualiza el gráfico"""
        self.ax.clear()
        
        # Dibujar ciudades
        x = [c.x for c in self.ciudades]
        y = [c.y for c in self.ciudades]
        self.ax.scatter(x, y, c='red', s=200, zorder=5, edgecolors='darkred', linewidths=2)
        
        # Etiquetas
        for i, c in enumerate(self.ciudades):
            self.ax.annotate(f'C{i}', (c.x, c.y), xytext=(5, 5),
                           textcoords='offset points', fontweight='bold')
        
        # Mejor ruta
        if self.mejor_ruta and len(self.mejor_ruta) > 1:
            rx = [self.ciudades[i].x for i in self.mejor_ruta]
            ry = [self.ciudades[i].y for i in self.mejor_ruta]
            self.ax.plot(rx, ry, 'g-', linewidth=3, alpha=0.7,
                        label=f'Mejor: {self.mejor_distancia:.2f}')
        
        self.ax.set_title('🐜 Problema del Viajante - ACO', fontsize=14, fontweight='bold')
        self.ax.set_xlabel('X')
        self.ax.set_ylabel('Y')
        self.ax.grid(True, alpha=0.3)
        self.ax.legend()
        
        # Actualizar info
        self._actualizar_info()
        
        self.canvas.draw_idle()
    
    def _actualizar_info(self):
        """Actualiza el panel de información"""
        info = f"""🐜 ALGORITMO ACO
{'='*35}

📊 ESTADO:
Iteración: {self.iteracion}
Estado: {"EJECUTANDO" if self.ejecutando else "DETENIDO"}
{"[PAUSADO]" if self.pausado else ""}

📈 RESULTADOS:
Mejor distancia: {self.mejor_distancia:.3f}
Mejor ruta: {self.mejor_ruta if self.mejor_ruta else "N/A"}

⚙️ PARÁMETROS:
Hormigas: {self.num_hormigas}
Alpha (α): {self.alpha}
Beta (β): {self.beta}
Rho (ρ): {self.rho}

🏙️ PROBLEMA:
Ciudades: {self.num_ciudades}
Coordenadas:
"""
        for i, c in enumerate(self.ciudades):
            info += f"  C{i}: ({c.x:.1f}, {c.y:.1f})\n"
        
        info += f"""
📋 ESTADÍSTICAS:
Iteraciones: {len(self.historial)}
Mejor últimas 10: {min(list(self.historial)[-10:]) if len(self.historial) >= 10 else "N/A"}

💡 USO:
• ▶ INICIAR: Comenzar
• ⏸ PAUSAR: Pausar/Reanudar
• 🔄 REINICIAR: Empezar de nuevo
"""
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, info)
    
    def ejecutar(self):
        """Ejecuta la aplicación"""
        print("🚀 Iniciando ACO Funcional...")
        self.crear_interfaz()
        self.root.mainloop()

def crear_ciudades_demo(n=10):
    """Crea ciudades de demostración"""
    ciudades = []
    for i in range(n):
        x = random.uniform(10, 90)
        y = random.uniform(10, 90)
        ciudades.append(Ciudad(i, x, y))
    return ciudades

if __name__ == "__main__":
    print("🐜 ACO - Algoritmo de Colonia de Hormigas")
    print("="*50)
    
    ciudades = crear_ciudades_demo(12)
    print(f"✅ Ciudades creadas: {len(ciudades)}")
    
    aco = ACOFuncional(ciudades)
    print("✅ Sistema ACO inicializado")
    print("\n🎮 Controles:")
    print("  ▶ INICIAR - Comenzar algoritmo")
    print("  ⏸ PAUSAR - Pausar/Reanudar")
    print("  🔄 REINICIAR - Empezar de nuevo")
    print("\n🚀 Iniciando interfaz...")
    
    aco.ejecutar()
