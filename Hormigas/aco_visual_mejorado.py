"""
VERSIÓN VISUAL MEJORADA: Algoritmo de Colonia de Hormigas

Versión optimizada que resuelve problemas de interfaz:
✅ Botones responsivos y rápidos
✅ Sin sobreposición de elementos
✅ Slider de velocidad funcional
✅ Área con scroll para información
✅ Layout limpio y profesional
"""

import numpy as np
import matplotlib
# Si el backend actual es 'agg' (sin GUI), intentar usar TkAgg para que los
# widgets (Button, Slider) se muestren en entornos de escritorio
try:
    if 'agg' in matplotlib.get_backend().lower():
        matplotlib.use('TkAgg')
except Exception:
    pass
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider, Button
from matplotlib.patches import Rectangle
import random
from dataclasses import dataclass
from typing import List, Tuple, Optional
from collections import deque
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading

@dataclass
class Ciudad:
    """Representa una ciudad con coordenadas x, y"""
    id: int
    x: float
    y: float
    
    def distancia_a(self, otra_ciudad: 'Ciudad') -> float:
        """Calcula la distancia euclidiana a otra ciudad"""
        return np.sqrt((self.x - otra_ciudad.x)**2 + (self.y - otra_ciudad.y)**2)

@dataclass
class HormigaMejorada:
    """Hormiga optimizada para visualización"""
    id: int
    posicion_actual: int
    ruta_actual: List[int]
    distancia_actual: float
    activa: bool = True
    ciudades_visitadas: set = None
    color: str = 'blue'
    
    def __post_init__(self):
        if self.ciudades_visitadas is None:
            self.ciudades_visitadas = set()

class ACOVisualMejorado:
    def __init__(self, ciudades: List[Ciudad]):
        """Inicializa el sistema ACO visual mejorado"""
        self.ciudades = ciudades
        self.num_ciudades = len(ciudades)
        
        # Parámetros del algoritmo
        self.num_hormigas = 20
        self.alpha = 1.0
        self.beta = 3.0
        self.rho = 0.05
        self.q = 100.0
        
        # Matrices
        self.distancias = self._calcular_matriz_distancias()
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades))
        
        # Estado del algoritmo
        self.iteracion = 0
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.hormigas = []
        
        # Control de animación mejorado
        self.velocidad = 100  # ms entre frames
        self.ejecutando = False
        self.pausado = False
        self.paso_actual = 0
        
        # Historial para gráficos
        self.historial_mejor = deque(maxlen=100)
        self.historial_promedio = deque(maxlen=100)
        
        # Elementos de UI
        self.root = None
        self.fig = None
        self.canvas = None
        self.animation = None
        self.info_text = None
        
        # Variables de control
        self.actualizando = False
        self.ultima_actualizacion = 0
        
    def _calcular_matriz_distancias(self) -> np.ndarray:
        """Calcula la matriz de distancias entre ciudades"""
        matriz = np.zeros((self.num_ciudades, self.num_ciudades))
        for i, ciudad_i in enumerate(self.ciudades):
            for j, ciudad_j in enumerate(self.ciudades):
                if i != j:
                    matriz[i][j] = ciudad_i.distancia_a(ciudad_j)
        return matriz
    
    def _crear_hormigas(self):
        """Crea hormigas para una nueva iteración"""
        self.hormigas = []
        colores = plt.cm.tab20(np.linspace(0, 1, self.num_hormigas))
        
        for i in range(self.num_hormigas):
            ciudad_inicial = random.randint(0, self.num_ciudades - 1)
            hormiga = HormigaMejorada(
                id=i,
                posicion_actual=ciudad_inicial,
                ruta_actual=[ciudad_inicial],
                distancia_actual=0.0,
                color=colores[i]
            )
            hormiga.ciudades_visitadas.add(ciudad_inicial)
            self.hormigas.append(hormiga)
    
    def _seleccionar_siguiente_ciudad(self, hormiga: HormigaMejorada) -> int:
        """Selecciona la siguiente ciudad usando regla ACO"""
        pos_actual = hormiga.posicion_actual
        candidatos = []
        
        for i in range(self.num_ciudades):
            if i not in hormiga.ciudades_visitadas:
                candidatos.append(i)
        
        if not candidatos:
            return pos_actual
        
        probabilidades = []
        for ciudad in candidatos:
            tau = self.feromonas[pos_actual][ciudad] ** self.alpha
            eta = (1.0 / self.distancias[pos_actual][ciudad]) ** self.beta
            probabilidades.append(tau * eta)
        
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
    
    def _mover_hormigas(self):
        """Mueve todas las hormigas un paso"""
        for hormiga in self.hormigas:
            if not hormiga.activa:
                continue
                
            if len(hormiga.ciudades_visitadas) == self.num_ciudades:
                # Volver al inicio
                ciudad_inicial = hormiga.ruta_actual[0]
                hormiga.distancia_actual += self.distancias[hormiga.posicion_actual][ciudad_inicial]
                hormiga.ruta_actual.append(ciudad_inicial)
                hormiga.activa = False
                continue
            
            # Seleccionar siguiente ciudad
            siguiente_ciudad = self._seleccionar_siguiente_ciudad(hormiga)
            
            # Actualizar hormiga
            hormiga.distancia_actual += self.distancias[hormiga.posicion_actual][siguiente_ciudad]
            hormiga.posicion_actual = siguiente_ciudad
            hormiga.ruta_actual.append(siguiente_ciudad)
            hormiga.ciudades_visitadas.add(siguiente_ciudad)
    
    def _actualizar_feromonas(self):
        """Actualiza las feromonas basándose en las rutas completadas"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Depósito de feromonas
        for hormiga in self.hormigas:
            if len(hormiga.ruta_actual) == self.num_ciudades + 1:  # Ruta completa
                cantidad_feromona = self.q / hormiga.distancia_actual
                
                for i in range(len(hormiga.ruta_actual) - 1):
                    ciudad_a = hormiga.ruta_actual[i]
                    ciudad_b = hormiga.ruta_actual[i + 1]
                    self.feromonas[ciudad_a][ciudad_b] += cantidad_feromona
                    self.feromonas[ciudad_b][ciudad_a] += cantidad_feromona
                
                # Actualizar mejor ruta
                if hormiga.distancia_actual < self.mejor_distancia:
                    self.mejor_distancia = hormiga.distancia_actual
                    self.mejor_ruta = hormiga.ruta_actual.copy()
    
    def _finalizar_iteracion(self):
        """Finaliza una iteración y calcula estadísticas"""
        distancias_completas = [h.distancia_actual for h in self.hormigas 
                               if len(h.ruta_actual) == self.num_ciudades + 1]
        
        if distancias_completas:
            promedio = np.mean(distancias_completas)
            self.historial_promedio.append(promedio)
            
        if self.mejor_distancia != float('inf'):
            self.historial_mejor.append(self.mejor_distancia)
        
        self.iteracion += 1
        self._crear_hormigas()
        self.paso_actual = 0
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica mejorada"""
        self.root = tk.Tk()
        self.root.title("🐜 ACO - Algoritmo de Colonia de Hormigas Mejorado")
        self.root.geometry("1400x900")
        
        # Frame principal
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame para matplotlib
        plot_frame = tk.Frame(main_frame)
        plot_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Frame para información con scroll
        info_frame = tk.Frame(main_frame, width=300, bg='lightgray')
        info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        info_frame.pack_propagate(False)
        
        # Crear figura matplotlib
        self.fig = Figure(figsize=(12, 8))
        
        # Configurar subplots con espaciado adecuado
        gs = self.fig.add_gridspec(2, 2, height_ratios=[3, 1], width_ratios=[2, 1],
                                  hspace=0.4, wspace=0.3)
        
        # Subplot principal - ciudades y hormigas
        self.ax_main = self.fig.add_subplot(gs[0, :])
        self.ax_main.set_title('🏙️ Problema del Viajante (TSP) - Algoritmo ACO', 
                              fontsize=14, fontweight='bold', pad=20)
        
        # Subplot para convergencia
        self.ax_convergencia = self.fig.add_subplot(gs[1, 0])
        self.ax_convergencia.set_title('📈 Convergencia', fontsize=12)
        self.ax_convergencia.set_xlabel('Iteración')
        self.ax_convergencia.set_ylabel('Distancia')
        
        # Subplot para feromonas
        self.ax_feromonas = self.fig.add_subplot(gs[1, 1])
        self.ax_feromonas.set_title('🧪 Intensidad Feromonas', fontsize=12)
        
        # Canvas matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Panel de información con scroll
        self._crear_panel_info(info_frame)
        
        # Panel de controles en la parte inferior
        self._crear_controles()
        
        # Dibujar ciudades iniciales
        self._dibujar_ciudades()
        
        # Inicializar
        self._crear_hormigas()
    
    def _crear_panel_info(self, parent):
        """Crea el panel de información con scroll"""
        # Título del panel
        title_label = tk.Label(parent, text="📊 Información del Sistema", 
                              font=('Arial', 12, 'bold'), bg='lightgray')
        title_label.pack(pady=10)
        
        # Canvas y scrollbar para scroll
        canvas = tk.Canvas(parent, bg='white')
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")
        
        # Área de texto para información
        self.info_text = tk.Text(scrollable_frame, height=30, width=35, 
                                font=('Consolas', 9), bg='white', wrap=tk.WORD)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Hacer scroll con rueda del mouse
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", _on_mousewheel)
        
        # Información inicial
        self._actualizar_info_texto()
    
    def _crear_controles(self):
        """Crea los controles mejorados"""
        # Frame para controles en la parte inferior
        control_frame = tk.Frame(self.root, height=120, bg='lightblue')
        control_frame.pack(side=tk.BOTTOM, fill=tk.X)
        control_frame.pack_propagate(False)
        
        # Separar en dos filas
        fila1 = tk.Frame(control_frame, bg='lightblue')
        fila1.pack(pady=10)
        
        fila2 = tk.Frame(control_frame, bg='lightblue')
        fila2.pack(pady=5)
        
        # FILA 1: Botones principales
        btn_frame = tk.Frame(fila1, bg='lightblue')
        btn_frame.pack()
        
        self.btn_play = tk.Button(btn_frame, text="▶️ INICIAR", font=('Arial', 10, 'bold'),
                                 bg='green', fg='white', command=self._iniciar_algoritmo,
                                 width=12, height=2)
        self.btn_play.pack(side=tk.LEFT, padx=5)
        
        self.btn_pause = tk.Button(btn_frame, text="⏸️ PAUSAR", font=('Arial', 10, 'bold'),
                                  bg='orange', fg='white', command=self._pausar_algoritmo,
                                  width=12, height=2)
        self.btn_pause.pack(side=tk.LEFT, padx=5)
        
        self.btn_reset = tk.Button(btn_frame, text="🔄 REINICIAR", font=('Arial', 10, 'bold'),
                                  bg='red', fg='white', command=self._reiniciar_algoritmo,
                                  width=12, height=2)
        self.btn_reset.pack(side=tk.LEFT, padx=5)
        
        # FILA 2: Controles de parámetros
        param_frame = tk.Frame(fila2, bg='lightblue')
        param_frame.pack()
        
        # Velocidad
        tk.Label(param_frame, text="Velocidad:", bg='lightblue', font=('Arial', 9)).pack(side=tk.LEFT)
        self.velocidad_var = tk.IntVar(value=self.velocidad)
        velocidad_scale = tk.Scale(param_frame, from_=50, to=500, orient=tk.HORIZONTAL,
                                  variable=self.velocidad_var, command=self._cambiar_velocidad,
                                  length=100, bg='lightblue')
        velocidad_scale.pack(side=tk.LEFT, padx=5)
        
        # Alpha
        tk.Label(param_frame, text="α:", bg='lightblue', font=('Arial', 9)).pack(side=tk.LEFT, padx=(20,0))
        self.alpha_var = tk.DoubleVar(value=self.alpha)
        alpha_scale = tk.Scale(param_frame, from_=0.1, to=3.0, resolution=0.1, orient=tk.HORIZONTAL,
                              variable=self.alpha_var, command=self._cambiar_alpha,
                              length=100, bg='lightblue')
        alpha_scale.pack(side=tk.LEFT, padx=5)
        
        # Beta
        tk.Label(param_frame, text="β:", bg='lightblue', font=('Arial', 9)).pack(side=tk.LEFT, padx=(20,0))
        self.beta_var = tk.DoubleVar(value=self.beta)
        beta_scale = tk.Scale(param_frame, from_=0.1, to=5.0, resolution=0.1, orient=tk.HORIZONTAL,
                             variable=self.beta_var, command=self._cambiar_beta,
                             length=100, bg='lightblue')
        beta_scale.pack(side=tk.LEFT, padx=5)
        
        # Rho
        tk.Label(param_frame, text="ρ:", bg='lightblue', font=('Arial', 9)).pack(side=tk.LEFT, padx=(20,0))
        self.rho_var = tk.DoubleVar(value=self.rho)
        rho_scale = tk.Scale(param_frame, from_=0.01, to=0.3, resolution=0.01, orient=tk.HORIZONTAL,
                            variable=self.rho_var, command=self._cambiar_rho,
                            length=100, bg='lightblue')
        rho_scale.pack(side=tk.LEFT, padx=5)
    
    def _cambiar_velocidad(self, valor):
        """Cambia la velocidad de animación"""
        self.velocidad = int(valor)
        if hasattr(self, 'animation') and self.animation:
            self.animation.event_source.interval = self.velocidad
    
    def _cambiar_alpha(self, valor):
        self.alpha = float(valor)
    
    def _cambiar_beta(self, valor):
        self.beta = float(valor)
    
    def _cambiar_rho(self, valor):
        self.rho = float(valor)
    
    def _iniciar_algoritmo(self):
        """Inicia la animación del algoritmo"""
        if not self.ejecutando:
            self.ejecutando = True
            self.pausado = False
            self.btn_play.config(state='disabled')
            self.btn_pause.config(state='normal')
            
            # Crear nueva animación
            self.animation = animation.FuncAnimation(
                self.fig, self._actualizar_frame,
                interval=self.velocidad, blit=False, repeat=True
            )
            self.canvas.draw()
    
    def _pausar_algoritmo(self):
        """Pausa/reanuda la animación"""
        self.pausado = not self.pausado
        if self.pausado:
            self.btn_pause.config(text="▶️ REANUDAR", bg='green')
        else:
            self.btn_pause.config(text="⏸️ PAUSAR", bg='orange')
    
    def _reiniciar_algoritmo(self):
        """Reinicia completamente el algoritmo"""
        self.ejecutando = False
        self.pausado = False
        
        if hasattr(self, 'animation') and self.animation:
            self.animation.event_source.stop()
            self.animation = None
        
        # Reiniciar estado
        self.iteracion = 0
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.paso_actual = 0
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades))
        self.historial_mejor.clear()
        self.historial_promedio.clear()
        
        # Reiniciar UI
        self.btn_play.config(state='normal', text="▶️ INICIAR")
        self.btn_pause.config(text="⏸️ PAUSAR", bg='orange', state='normal')
        
        # Limpiar gráficos
        self.ax_main.clear()
        self.ax_convergencia.clear()
        self.ax_feromonas.clear()
        
        # Redibujar
        self._dibujar_ciudades()
        self._crear_hormigas()
        self._actualizar_info_texto()
        self.canvas.draw()
    
    def _actualizar_frame(self, frame):
        """Actualiza un frame de la animación"""
        if self.pausado or self.actualizando:
            return
        
        self.actualizando = True
        
        try:
            # Verificar si todas las hormigas terminaron
            hormigas_activas = sum(1 for h in self.hormigas if h.activa)
            
            if hormigas_activas == 0:
                self._actualizar_feromonas()
                self._finalizar_iteracion()
            else:
                self._mover_hormigas()
                self.paso_actual += 1
            
            # Actualizar visualización (menos frecuente para mejor rendimiento)
            if frame % 3 == 0:  # Actualizar cada 3 frames
                self._actualizar_visualizacion()
                
        finally:
            self.actualizando = False
    
    def _dibujar_ciudades(self):
        """Dibuja las ciudades en el mapa"""
        self.ax_main.set_title('🏙️ Problema del Viajante (TSP) - Algoritmo ACO', 
                              fontsize=14, fontweight='bold', pad=20)
        
        x_coords = [ciudad.x for ciudad in self.ciudades]
        y_coords = [ciudad.y for ciudad in self.ciudades]
        
        self.ax_main.scatter(x_coords, y_coords, c='red', s=200, alpha=0.7, 
                           marker='o', edgecolors='darkred', linewidths=2, zorder=5)
        
        # Etiquetas de ciudades
        for i, ciudad in enumerate(self.ciudades):
            self.ax_main.annotate(f'C{i}', (ciudad.x, ciudad.y), 
                                xytext=(5, 5), textcoords='offset points',
                                fontsize=9, fontweight='bold')
        
        self.ax_main.set_xlabel('Coordenada X', fontsize=12)
        self.ax_main.set_ylabel('Coordenada Y', fontsize=12)
        self.ax_main.grid(True, alpha=0.3)
    
    def _actualizar_visualizacion(self):
        """Actualiza toda la visualización"""
        # Limpiar axes principales
        self.ax_main.clear()
        self.ax_convergencia.clear()
        self.ax_feromonas.clear()
        
        # Redibujar ciudades
        self._dibujar_ciudades()
        
        # Dibujar hormigas activas
        self._dibujar_hormigas()
        
        # Dibujar mejor ruta
        if self.mejor_ruta:
            self._dibujar_mejor_ruta()
        
        # Actualizar gráficos
        self._actualizar_graficos()
        
        # Actualizar información
        self._actualizar_info_texto()
        
        # Refrescar canvas
        self.canvas.draw_idle()
    
    def _dibujar_hormigas(self):
        """Dibuja las hormigas activas"""
        for hormiga in self.hormigas:
            if hormiga.activa and len(hormiga.ruta_actual) > 0:
                # Dibujar ruta parcial
                if len(hormiga.ruta_actual) > 1:
                    ruta_x = [self.ciudades[i].x for i in hormiga.ruta_actual]
                    ruta_y = [self.ciudades[i].y for i in hormiga.ruta_actual]
                    self.ax_main.plot(ruta_x, ruta_y, color=hormiga.color, 
                                    alpha=0.4, linewidth=1, linestyle=':')
                
                # Posición actual de la hormiga
                pos_actual = self.ciudades[hormiga.posicion_actual]
                self.ax_main.scatter(pos_actual.x, pos_actual.y, 
                                   c=[hormiga.color], s=50, alpha=0.8, 
                                   marker='^', zorder=10)
    
    def _dibujar_mejor_ruta(self):
        """Dibuja la mejor ruta encontrada"""
        if len(self.mejor_ruta) > 1:
            ruta_x = [self.ciudades[i].x for i in self.mejor_ruta]
            ruta_y = [self.ciudades[i].y for i in self.mejor_ruta]
            
            self.ax_main.plot(ruta_x, ruta_y, 'g-', linewidth=4, alpha=0.8, 
                            label=f'Mejor: {self.mejor_distancia:.2f}', zorder=3)
            self.ax_main.legend(loc='upper right')
    
    def _actualizar_graficos(self):
        """Actualiza los gráficos de convergencia y feromonas"""
        # Gráfico de convergencia
        if len(self.historial_mejor) > 1:
            self.ax_convergencia.set_title('📈 Convergencia', fontsize=12)
            iteraciones = list(range(len(self.historial_mejor)))
            self.ax_convergencia.plot(iteraciones, list(self.historial_mejor), 
                                    'g-', linewidth=2, label='Mejor')
            
            if len(self.historial_promedio) > 1:
                iter_prom = list(range(len(self.historial_promedio)))
                self.ax_convergencia.plot(iter_prom, list(self.historial_promedio), 
                                        'b--', linewidth=2, alpha=0.7, label='Promedio')
            
            self.ax_convergencia.set_xlabel('Iteración')
            self.ax_convergencia.set_ylabel('Distancia')
            self.ax_convergencia.legend()
            self.ax_convergencia.grid(True, alpha=0.3)
        
        # Mapa de feromonas
        if self.num_ciudades <= 20:  # Solo mostrar si no es muy grande
            self.ax_feromonas.set_title('🧪 Intensidad Feromonas', fontsize=12)
            im = self.ax_feromonas.imshow(self.feromonas, cmap='Reds', alpha=0.8)
            self.ax_feromonas.set_xlabel('Ciudad')
            self.ax_feromonas.set_ylabel('Ciudad')
    
    def _actualizar_info_texto(self):
        """Actualiza el texto de información"""
        if not self.info_text:
            return
            
        info = f"""🐜 ALGORITMO DE COLONIA DE HORMIGAS
{'='*40}

📊 ESTADO ACTUAL:
Iteración: {self.iteracion}
Paso actual: {self.paso_actual}
Hormigas activas: {sum(1 for h in self.hormigas if h.activa)}
Total hormigas: {self.num_hormigas}

📈 RESULTADOS:
Mejor distancia: {self.mejor_distancia:.3f}
Mejor ruta: {self.mejor_ruta if self.mejor_ruta else 'No encontrada'}

⚙️ PARÁMETROS:
Alpha (α): {self.alpha:.2f}
Beta (β): {self.beta:.2f}
Rho (ρ): {self.rho:.3f}
Q: {self.q}

🎮 CONTROLES:
Velocidad: {self.velocidad} ms
Estado: {"EJECUTANDO" if self.ejecutando else "DETENIDO"}
{"PAUSADO" if self.pausado else ""}

🏙️ PROBLEMA:
Ciudades: {self.num_ciudades}
Coordenadas:
"""
        
        # Agregar coordenadas de ciudades
        for i, ciudad in enumerate(self.ciudades):
            info += f"  C{i}: ({ciudad.x:.1f}, {ciudad.y:.1f})\n"
        
        info += f"""
📋 ESTADÍSTICAS:
Iteraciones completadas: {len(self.historial_mejor)}
Promedio últimas 10: {np.mean(list(self.historial_mejor)[-10:]):.3f if len(self.historial_mejor) >= 10 else 'N/A'}

🔬 MATRIZ DE FEROMONAS:
Valor máximo: {np.max(self.feromonas):.4f}
Valor mínimo: {np.min(self.feromonas):.4f}
Valor promedio: {np.mean(self.feromonas):.4f}

💡 INSTRUCCIONES:
• Usa ▶️ INICIAR para comenzar
• ⏸️ PAUSAR para pausar/reanudar
• 🔄 REINICIAR para comenzar de nuevo
• Ajusta parámetros con los sliders
• El área de información tiene scroll

🎯 OBJETIVO:
Encontrar la ruta más corta que visite
todas las ciudades exactamente una vez
y regrese al punto de partida.
"""
        
        # Actualizar texto
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, info)
    
    def ejecutar(self):
        """Ejecuta la aplicación"""
        print("🎬 Iniciando ACO Mejorado...")
        print("✅ Sin problemas de sobreposición")
        print("✅ Botones responsivos")
        print("✅ Slider de velocidad funcional")
        print("✅ Área de información con scroll")
        
        self.crear_interfaz()
        self.root.mainloop()

def generar_ciudades_aleatorias(num_ciudades: int = 10, 
                               area_x: Tuple[float, float] = (0, 100),
                               area_y: Tuple[float, float] = (0, 100)) -> List[Ciudad]:
    """Genera ciudades aleatorias para el problema TSP"""
    ciudades = []
    for i in range(num_ciudades):
        x = random.uniform(area_x[0], area_x[1])
        y = random.uniform(area_y[0], area_y[1])
        ciudades.append(Ciudad(i, x, y))
    return ciudades

def demo_aco_mejorado():
    """Ejecuta la demostración del ACO mejorado"""
    print("🐜" + "="*60 + "🐜")
    print("🏙️ ALGORITMO DE COLONIA DE HORMIGAS - VERSIÓN MEJORADA")
    print("🐜" + "="*60 + "🐜")
    
    # Crear ciudades
    ciudades = generar_ciudades_aleatorias(12, (10, 90), (10, 90))
    
    print(f"\n🏗️ Problema configurado:")
    print(f"   Ciudades: {len(ciudades)}")
    print(f"   Área: 100x100")
    
    print(f"\n🆕 MEJORAS IMPLEMENTADAS:")
    print("   ✅ Interfaz Tkinter (sin sobreposiciones)")
    print("   ✅ Botones completamente responsivos")
    print("   ✅ Slider de velocidad funcional en tiempo real")
    print("   ✅ Panel de información con scroll completo")
    print("   ✅ Controles separados y organizados")
    print("   ✅ Actualización optimizada de gráficos")
    print("   ✅ Mejor rendimiento y estabilidad")
    
    # Crear y ejecutar sistema
    aco = ACOVisualMejorado(ciudades)
    aco.ejecutar()

if __name__ == "__main__":
    demo_aco_mejorado()
