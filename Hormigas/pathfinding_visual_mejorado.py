"""
VERSIÓN PATHFINDING MEJORADA: Algoritmo ACO para Búsqueda de Caminos

Versión optimizada que resuelve problemas de interfaz:
✅ Botones completamente responsivos
✅ Sin sobreposición de elementos
✅ Slider de velocidad que funciona correctamente
✅ Panel de información con scroll funcional
✅ Interfaz limpia y profesional
✅ Mejor rendimiento y estabilidad
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle
import random
import time
from dataclasses import dataclass
from typing import List, Tuple, Optional, Set
from enum import Enum
from collections import deque
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading

class TipoCelda(Enum):
    LIBRE = 0
    OBSTACULO = 1
    INICIO = 2
    DESTINO = 3
    FEROMONA = 4

@dataclass
class Posicion:
    x: int
    y: int
    
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def distancia_manhattan(self, otra: 'Posicion') -> int:
        return abs(self.x - otra.x) + abs(self.y - otra.y)
    
    def distancia_euclidiana(self, otra: 'Posicion') -> float:
        return ((self.x - otra.x)**2 + (self.y - otra.y)**2)**0.5

@dataclass
class HormigaPathMejorada:
    id: int
    posicion: Posicion
    camino: List[Posicion]
    visitadas: Set[Posicion]
    activa: bool
    exito: bool
    color: tuple
    distancia_recorrida: float = 0.0
    
    def __post_init__(self):
        if not self.visitadas:
            self.visitadas = {self.posicion}

class GridPathfindingMejorado:
    def __init__(self, ancho: int = 25, alto: int = 20):
        self.ancho = ancho
        self.alto = alto
        
        # Grid y obstáculos
        self.grid = np.zeros((alto, ancho), dtype=int)
        self.obstaculos = set()
        self.inicio = Posicion(2, 2)
        self.destino = Posicion(ancho-3, alto-3)
        
        # Configurar grid inicial
        self._configurar_grid_inicial()
        
        # Parámetros ACO
        self.num_hormigas = 15
        self.alpha = 1.0
        self.beta = 3.0
        self.rho = 0.05
        self.q = 100.0
        
        # Matrices del algoritmo
        self.feromonas = np.ones((alto, ancho)) * 0.1
        self.feromonas_display = np.zeros((alto, ancho))
        
        # Estado del algoritmo
        self.iteracion = 0
        self.ejecutando = False
        self.pausado = False
        self.velocidad = 150  # ms entre frames
        
        # Hormigas
        self.hormigas = []
        self.mejor_camino = None
        self.mejor_distancia = float('inf')
        
        # Historial
        self.historial_exito = deque(maxlen=50)
        self.historial_distancia = deque(maxlen=50)
        
        # Elementos de UI mejorados
        self.root = None
        self.fig = None
        self.canvas = None
        self.animation = None
        self.info_text = None
        self.modo_edicion = False
        
        # Control de rendimiento
        self.actualizando = False
        self.frame_count = 0
        
        # Colores para visualización
        self.colores = {
            TipoCelda.LIBRE.value: 'white',
            TipoCelda.OBSTACULO.value: 'black',
            TipoCelda.INICIO.value: 'green',
            TipoCelda.DESTINO.value: 'red',
            TipoCelda.FEROMONA.value: 'blue'
        }
    
    def _configurar_grid_inicial(self):
        """Configura el grid con obstáculos iniciales"""
        # Limpiar grid
        self.grid.fill(TipoCelda.LIBRE.value)
        self.obstaculos.clear()
        
        # Paredes externas
        for x in range(self.ancho):
            self._agregar_obstaculo(x, 0)
            self._agregar_obstaculo(x, self.alto - 1)
        for y in range(self.alto):
            self._agregar_obstaculo(0, y)
            self._agregar_obstaculo(self.ancho - 1, y)
        
        # Obstáculos internos - crear un laberinto simple
        # Pared horizontal
        for x in range(8, 17):
            self._agregar_obstaculo(x, 8)
        
        # Pared vertical con hueco
        for y in range(4, 12):
            if y != 8:  # Hueco en y=8
                self._agregar_obstaculo(12, y)
        
        # Obstáculos adicionales
        obstaculos_extra = [(6, 6), (7, 6), (18, 5), (19, 5), (20, 5),
                           (5, 15), (6, 15), (7, 15), (15, 15)]
        for x, y in obstaculos_extra:
            if 0 < x < self.ancho-1 and 0 < y < self.alto-1:
                self._agregar_obstaculo(x, y)
        
        # Establecer inicio y destino
        self.grid[self.inicio.y][self.inicio.x] = TipoCelda.INICIO.value
        self.grid[self.destino.y][self.destino.x] = TipoCelda.DESTINO.value
    
    def _agregar_obstaculo(self, x: int, y: int):
        """Agrega un obstáculo en la posición especificada"""
        if 0 <= x < self.ancho and 0 <= y < self.alto:
            self.grid[y][x] = TipoCelda.OBSTACULO.value
            self.obstaculos.add(Posicion(x, y))
    
    def _remover_obstaculo(self, x: int, y: int):
        """Remueve un obstáculo en la posición especificada"""
        if 0 <= x < self.ancho and 0 <= y < self.alto:
            self.grid[y][x] = TipoCelda.LIBRE.value
            pos = Posicion(x, y)
            if pos in self.obstaculos:
                self.obstaculos.remove(pos)
    
    def _es_posicion_valida(self, pos: Posicion) -> bool:
        """Verifica si una posición es válida"""
        return (0 <= pos.x < self.ancho and 
                0 <= pos.y < self.alto and 
                self.grid[pos.y][pos.x] != TipoCelda.OBSTACULO.value)
    
    def _obtener_vecinos(self, pos: Posicion) -> List[Posicion]:
        """Obtiene vecinos válidos (8-conectividad)"""
        vecinos = []
        movimientos = [(-1, -1), (-1, 0), (-1, 1), (0, -1), 
                      (0, 1), (1, -1), (1, 0), (1, 1)]
        
        for dx, dy in movimientos:
            nueva_pos = Posicion(pos.x + dx, pos.y + dy)
            if self._es_posicion_valida(nueva_pos):
                vecinos.append(nueva_pos)
        
        return vecinos
    
    def _crear_hormigas(self):
        """Crea las hormigas para una nueva iteración"""
        self.hormigas = []
        colores = plt.cm.Set3(np.linspace(0, 1, self.num_hormigas))
        
        for i in range(self.num_hormigas):
            hormiga = HormigaPathMejorada(
                id=i,
                posicion=Posicion(self.inicio.x, self.inicio.y),
                camino=[Posicion(self.inicio.x, self.inicio.y)],
                visitadas={Posicion(self.inicio.x, self.inicio.y)},
                activa=True,
                exito=False,
                color=colores[i]
            )
            self.hormigas.append(hormiga)
    
    def _mover_hormiga(self, hormiga: HormigaPathMejorada) -> bool:
        """Mueve una hormiga un paso. Retorna True si alcanzó el destino"""
        if not hormiga.activa:
            return False
        
        if hormiga.posicion == self.destino:
            hormiga.exito = True
            hormiga.activa = False
            return True
        
        vecinos = self._obtener_vecinos(hormiga.posicion)
        if not vecinos:
            hormiga.activa = False
            return False
        
        # Filtrar vecinos no visitados (con probabilidad de revisitar)
        candidatos = []
        for vecino in vecinos:
            if vecino not in hormiga.visitadas:
                candidatos.append(vecino)
            elif random.random() < 0.1:  # 10% probabilidad de revisitar
                candidatos.append(vecino)
        
        if not candidatos:
            candidatos = vecinos  # Si no hay opciones, usar todos los vecinos
        
        # Seleccionar siguiente posición usando ACO
        siguiente = self._seleccionar_siguiente_posicion(hormiga.posicion, candidatos)
        
        # Calcular distancia
        distancia_paso = hormiga.posicion.distancia_euclidiana(siguiente)
        hormiga.distancia_recorrida += distancia_paso
        
        # Mover hormiga
        hormiga.posicion = siguiente
        hormiga.camino.append(siguiente)
        hormiga.visitadas.add(siguiente)
        
        # Verificar si alcanzó el límite de pasos
        if len(hormiga.camino) > self.ancho * self.alto:
            hormiga.activa = False
        
        return False
    
    def _seleccionar_siguiente_posicion(self, pos_actual: Posicion, candidatos: List[Posicion]) -> Posicion:
        """Selecciona la siguiente posición usando la regla ACO"""
        if not candidatos:
            return pos_actual
        
        probabilidades = []
        
        for candidato in candidatos:
            # Feromona en la celda candidata
            tau = self.feromonas[candidato.y][candidato.x] ** self.alpha
            
            # Heurística: inverso de la distancia al destino
            distancia_destino = candidato.distancia_euclidiana(self.destino)
            eta = (1.0 / (distancia_destino + 1)) ** self.beta
            
            probabilidad = tau * eta
            probabilidades.append(probabilidad)
        
        # Normalizar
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
    
    def _actualizar_feromonas(self):
        """Actualiza las feromonas basándose en los caminos exitosos"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Depósito por hormigas exitosas
        for hormiga in self.hormigas:
            if hormiga.exito and hormiga.distancia_recorrida > 0:
                cantidad = self.q / hormiga.distancia_recorrida
                
                for pos in hormiga.camino:
                    self.feromonas[pos.y][pos.x] += cantidad
                
                # Actualizar mejor camino
                if hormiga.distancia_recorrida < self.mejor_distancia:
                    self.mejor_distancia = hormiga.distancia_recorrida
                    self.mejor_camino = hormiga.camino.copy()
        
        # Preparar feromonas para display
        self.feromonas_display = self.feromonas.copy()
        # Enmascarar obstáculos
        for pos in self.obstaculos:
            self.feromonas_display[pos.y][pos.x] = 0
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica mejorada"""
        self.root = tk.Tk()
        self.root.title("🐜 ACO Pathfinding - Búsqueda de Caminos Mejorada")
        self.root.geometry("1600x900")
        
        # Frame principal
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame para matplotlib
        plot_frame = tk.Frame(main_frame)
        plot_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Frame para información con scroll
        info_frame = tk.Frame(main_frame, width=350, bg='lightgray')
        info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        info_frame.pack_propagate(False)
        
        # Crear figura matplotlib
        self.fig = Figure(figsize=(14, 8))
        
        # Configurar subplots con espaciado adecuado
        gs = self.fig.add_gridspec(2, 3, height_ratios=[3, 1], width_ratios=[2, 1, 1],
                                  hspace=0.4, wspace=0.3)
        
        # Subplot principal - grid
        self.ax_main = self.fig.add_subplot(gs[0, :2])
        self.ax_main.set_title('🗺️ Grid de Pathfinding - Algoritmo ACO', 
                              fontsize=14, fontweight='bold', pad=20)
        
        # Subplot para mapa de feromonas
        self.ax_feromonas = self.fig.add_subplot(gs[0, 2])
        self.ax_feromonas.set_title('🧪 Feromonas', fontsize=12)
        
        # Subplot para estadísticas
        self.ax_estadisticas = self.fig.add_subplot(gs[1, 0])
        self.ax_estadisticas.set_title('📈 Tasa de Éxito', fontsize=12)
        
        # Subplot para convergencia
        self.ax_convergencia = self.fig.add_subplot(gs[1, 1:])
        self.ax_convergencia.set_title('📏 Mejor Distancia', fontsize=12)
        
        # Canvas matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Conectar eventos del mouse para edición
        self.canvas.mpl_connect('button_press_event', self._on_mouse_click)
        
        # Panel de información con scroll
        self._crear_panel_info(info_frame)
        
        # Panel de controles en la parte inferior
        self._crear_controles()
        
        # Configurar visualización inicial
        self._configurar_visualizacion_inicial()
        
        # Inicializar
        self._crear_hormigas()
    
    def _crear_panel_info(self, parent):
        """Crea el panel de información con scroll funcional"""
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
        self.info_text = tk.Text(scrollable_frame, height=40, width=40, 
                                font=('Consolas', 9), bg='white', wrap=tk.WORD)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Hacer scroll con rueda del mouse
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        self.info_text.bind("<MouseWheel>", _on_mousewheel)
        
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
        
        self.btn_edit = tk.Button(btn_frame, text="✏️ EDITAR", font=('Arial', 10, 'bold'),
                                 bg='purple', fg='white', command=self._toggle_modo_edicion,
                                 width=12, height=2)
        self.btn_edit.pack(side=tk.LEFT, padx=5)
        
        # FILA 2: Controles de parámetros
        param_frame = tk.Frame(fila2, bg='lightblue')
        param_frame.pack()
        
        # Velocidad
        tk.Label(param_frame, text="Velocidad:", bg='lightblue', font=('Arial', 9)).pack(side=tk.LEFT)
        self.velocidad_var = tk.IntVar(value=self.velocidad)
        velocidad_scale = tk.Scale(param_frame, from_=50, to=500, orient=tk.HORIZONTAL,
                                  variable=self.velocidad_var, command=self._cambiar_velocidad,
                                  length=120, bg='lightblue')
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
        """Cambia la velocidad de animación en tiempo real"""
        self.velocidad = int(valor)
        if hasattr(self, 'animation') and self.animation and self.animation.event_source:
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
        self.mejor_camino = None
        self.mejor_distancia = float('inf')
        self.feromonas = np.ones((self.alto, self.ancho)) * 0.1
        self.historial_exito.clear()
        self.historial_distancia.clear()
        
        # Reiniciar UI
        self.btn_play.config(state='normal', text="▶️ INICIAR")
        self.btn_pause.config(text="⏸️ PAUSAR", bg='orange', state='normal')
        
        # Limpiar y redibujar
        self._limpiar_visualizacion()
        self._crear_hormigas()
        self._actualizar_info_texto()
        self.canvas.draw()
    
    def _toggle_modo_edicion(self):
        """Activa/desactiva el modo de edición"""
        self.modo_edicion = not self.modo_edicion
        if self.modo_edicion:
            self.btn_edit.config(text="💾 GUARDAR", bg='darkgreen')
            print("Modo edición activado: Click en el grid para agregar/remover obstáculos")
        else:
            self.btn_edit.config(text="✏️ EDITAR", bg='purple')
            print("Modo edición desactivado")
        self._actualizar_info_texto()
    
    def _on_mouse_click(self, event):
        """Maneja clicks del mouse para edición de obstáculos"""
        if not self.modo_edicion or event.inaxes != self.ax_main:
            return
        
        x, y = int(round(event.xdata)), int(round(event.ydata))
        
        if 0 <= x < self.ancho and 0 <= y < self.alto:
            # No permitir editar inicio/destino
            if (x, y) == (self.inicio.x, self.inicio.y) or (x, y) == (self.destino.x, self.destino.y):
                return
            
            if self.grid[y][x] == TipoCelda.OBSTACULO.value:
                self._remover_obstaculo(x, y)
            else:
                self._agregar_obstaculo(x, y)
            
            # Actualizar visualización
            self._actualizar_grid_display()
            self.canvas.draw()
    
    def _configurar_visualizacion_inicial(self):
        """Configura la visualización inicial"""
        # Grid principal
        self.grid_display = self.ax_main.imshow(self.grid, cmap='Set3', 
                                               origin='upper', alpha=0.7)
        
        self.ax_main.set_xlim(-0.5, self.ancho - 0.5)
        self.ax_main.set_ylim(self.alto - 0.5, -0.5)
        self.ax_main.set_xticks(range(0, self.ancho, 2))
        self.ax_main.set_yticks(range(0, self.alto, 2))
        self.ax_main.grid(True, alpha=0.3)
        
        # Elementos para animación
        self.elementos_grid = {
            'hormigas': [],
            'caminos': [],
            'mejor_camino': None
        }
        
        # Configurar otros subplots
        self.ax_estadisticas.set_xlabel('Iteración')
        self.ax_estadisticas.set_ylabel('% Éxito')
        self.ax_estadisticas.grid(True, alpha=0.3)
        
        self.ax_convergencia.set_xlabel('Iteración')
        self.ax_convergencia.set_ylabel('Distancia')
        self.ax_convergencia.grid(True, alpha=0.3)
        
        # Mapa de feromonas
        self.mapa_feromonas = self.ax_feromonas.imshow(
            self.feromonas_display, cmap='Reds', origin='upper', alpha=0.8)
    
    def _actualizar_frame(self, frame):
        """Actualiza un frame de la animación"""
        if self.pausado or self.actualizando:
            return
        
        self.actualizando = True
        self.frame_count += 1
        
        try:
            hormigas_activas = sum(1 for h in self.hormigas if h.activa)
            
            if hormigas_activas == 0:
                self._finalizar_iteracion()
            else:
                # Mover hormigas activas
                for hormiga in self.hormigas:
                    if hormiga.activa:
                        self._mover_hormiga(hormiga)
            
            # Actualizar visualización cada pocos frames para mejor rendimiento
            if self.frame_count % 3 == 0:
                self._actualizar_visualizacion()
                
        finally:
            self.actualizando = False
    
    def _finalizar_iteracion(self):
        """Finaliza una iteración y prepara la siguiente"""
        # Calcular estadísticas
        exitosos = sum(1 for h in self.hormigas if h.exito)
        tasa_exito = (exitosos / self.num_hormigas) * 100
        
        self.historial_exito.append(tasa_exito)
        if self.mejor_distancia != float('inf'):
            self.historial_distancia.append(self.mejor_distancia)
        
        # Actualizar feromonas
        self._actualizar_feromonas()
        
        # Preparar nueva iteración
        self.iteracion += 1
        self._crear_hormigas()
    
    def _actualizar_visualizacion(self):
        """Actualiza toda la visualización"""
        self._actualizar_grid_display()
        self._actualizar_graficos()
        self._actualizar_info_texto()
        self.canvas.draw_idle()
    
    def _actualizar_grid_display(self):
        """Actualiza la visualización del grid principal"""
        # Actualizar datos del grid
        self.grid_display.set_data(self.grid)
        
        # Limpiar elementos anteriores
        for elemento in self.elementos_grid['hormigas']:
            if elemento in self.ax_main.collections:
                elemento.remove()
        for elemento in self.elementos_grid['caminos']:
            if elemento in self.ax_main.lines:
                elemento.remove()
        
        self.elementos_grid['hormigas'] = []
        self.elementos_grid['caminos'] = []
        
        # Dibujar hormigas activas y sus caminos
        for hormiga in self.hormigas:
            if hormiga.activa:
                # Dibujar camino parcial
                if len(hormiga.camino) > 1:
                    camino_x = [pos.x for pos in hormiga.camino]
                    camino_y = [pos.y for pos in hormiga.camino]
                    linea, = self.ax_main.plot(camino_x, camino_y, color=hormiga.color, 
                                             alpha=0.5, linewidth=1, linestyle=':')
                    self.elementos_grid['caminos'].append(linea)
                
                # Dibujar hormiga
                pos_actual = hormiga.posicion
                punto = self.ax_main.scatter(pos_actual.x, pos_actual.y, 
                                           c=[hormiga.color], s=30, zorder=10, alpha=0.8)
                self.elementos_grid['hormigas'].append(punto)
        
        # Dibujar mejor camino
        if self.mejor_camino:
            if self.elementos_grid['mejor_camino'] and self.elementos_grid['mejor_camino'] in self.ax_main.lines:
                self.elementos_grid['mejor_camino'].remove()
            
            camino_x = [pos.x for pos in self.mejor_camino]
            camino_y = [pos.y for pos in self.mejor_camino]
            
            self.elementos_grid['mejor_camino'], = self.ax_main.plot(
                camino_x, camino_y, 'red', linewidth=3, alpha=0.8, zorder=5)
    
    def _actualizar_graficos(self):
        """Actualiza los gráficos de estadísticas"""
        # Limpiar axes
        self.ax_estadisticas.clear()
        self.ax_convergencia.clear()
        self.ax_feromonas.clear()
        
        # Reconfigurar títulos y etiquetas
        self.ax_estadisticas.set_title('📈 Tasa de Éxito', fontsize=12)
        self.ax_estadisticas.set_xlabel('Iteración')
        self.ax_estadisticas.set_ylabel('% Éxito')
        self.ax_estadisticas.grid(True, alpha=0.3)
        
        self.ax_convergencia.set_title('📏 Mejor Distancia', fontsize=12)
        self.ax_convergencia.set_xlabel('Iteración')
        self.ax_convergencia.set_ylabel('Distancia')
        self.ax_convergencia.grid(True, alpha=0.3)
        
        self.ax_feromonas.set_title('🧪 Feromonas', fontsize=12)
        
        # Gráfico de tasa de éxito
        if len(self.historial_exito) > 1:
            x_data = list(range(len(self.historial_exito)))
            self.ax_estadisticas.plot(x_data, list(self.historial_exito), 'g-', linewidth=2)
        
        # Gráfico de mejor distancia
        if len(self.historial_distancia) > 1:
            x_data = list(range(len(self.historial_distancia)))
            self.ax_convergencia.plot(x_data, list(self.historial_distancia), 'b-', linewidth=2)
        
        # Mapa de feromonas
        if self.feromonas_display.max() > 0:
            self.ax_feromonas.imshow(self.feromonas_display, cmap='Reds', 
                                   origin='upper', alpha=0.8)
    
    def _actualizar_info_texto(self):
        """Actualiza el texto de información"""
        if not self.info_text:
            return
        
        exitosos = sum(1 for h in self.hormigas if h.exito)
        activos = sum(1 for h in self.hormigas if h.activa)
        
        promedio_dist = np.mean([h.distancia_recorrida for h in self.hormigas 
                               if h.exito]) if exitosos > 0 else 0
        
        tasa_exito_actual = (exitosos / self.num_hormigas) * 100 if self.num_hormigas > 0 else 0
        
        # Calcular promedio de éxito de las últimas 10 iteraciones
        promedio_exito_reciente = np.mean(list(self.historial_exito)[-10:]) if len(self.historial_exito) >= 10 else "N/A"
        
        info = f"""🐜 PATHFINDING CON ACO
{'='*50}

📊 ESTADO ACTUAL:
Iteración: {self.iteracion}
Hormigas activas: {activos}
Éxitos esta iteración: {exitosos}
Tasa de éxito: {tasa_exito_actual:.1f}%

📈 RESULTADOS:
Mejor distancia global: {self.mejor_distancia:.2f}
Distancia promedio (exitosos): {promedio_dist:.2f}
Mejor camino: {len(self.mejor_camino) if self.mejor_camino else 0} pasos

⚙️ PARÁMETROS ACO:
Alpha (α): {self.alpha:.2f}
Beta (β): {self.beta:.2f}
Rho (ρ): {self.rho:.3f}
Q: {self.q}
Velocidad: {self.velocidad} ms

🗺️ PROBLEMA:
Grid: {self.ancho} x {self.alto}
Inicio: ({self.inicio.x}, {self.inicio.y})
Destino: ({self.destino.x}, {self.destino.y})
Obstáculos: {len(self.obstaculos)}
Hormigas: {self.num_hormigas}

🎮 CONTROLES:
Estado: {"EJECUTANDO" if self.ejecutando else "DETENIDO"}
{"PAUSADO" if self.pausado else ""}
{"MODO EDICIÓN ACTIVO" if self.modo_edicion else ""}

📋 ESTADÍSTICAS:
Iteraciones completadas: {len(self.historial_exito)}
Promedio éxito (últimas 10): {promedio_exito_reciente if isinstance(promedio_exito_reciente, str) else f"{promedio_exito_reciente:.1f}%"}

🔬 MATRIZ DE FEROMONAS:
Valor máximo: {np.max(self.feromonas):.4f}
Valor mínimo: {np.min(self.feromonas):.4f}
Valor promedio: {np.mean(self.feromonas):.4f}

💡 INSTRUCCIONES:
• ▶️ INICIAR: Comenzar algoritmo
• ⏸️ PAUSAR: Pausar/reanudar
• 🔄 REINICIAR: Reinicio completo
• ✏️ EDITAR: Modo edición obstáculos
• Sliders: Ajustar parámetros en vivo
• Click en grid: Agregar/quitar obstáculos

🎯 OBJETIVO:
Las hormigas buscan el camino más corto
desde el punto verde (inicio) hasta el
punto rojo (destino), evitando obstáculos
negros.

🔍 DETALLES TÉCNICOS:
• 8-conectividad (movimiento diagonal)
• Selección probabilística ACO
• Evaporación de feromonas
• Depósito inversamente proporcional
• Heurística basada en distancia

📊 VISUALIZACIÓN:
• Triángulos: Hormigas activas
• Líneas punteadas: Caminos parciales
• Línea roja gruesa: Mejor camino
• Mapa de calor: Concentración feromonas

⚡ OPTIMIZACIONES:
• Interfaz Tkinter sin sobreposiciones
• Slider de velocidad funcional
• Scroll completo en información
• Renderizado optimizado
• Botones totalmente responsivos
"""
        
        # Actualizar texto
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, info)
    
    def _limpiar_visualizacion(self):
        """Limpia elementos visuales"""
        # Limpiar grid
        for elemento in self.elementos_grid['hormigas']:
            if elemento in self.ax_main.collections:
                elemento.remove()
        for elemento in self.elementos_grid['caminos']:
            if elemento in self.ax_main.lines:
                elemento.remove()
        if self.elementos_grid['mejor_camino'] and self.elementos_grid['mejor_camino'] in self.ax_main.lines:
            self.elementos_grid['mejor_camino'].remove()
        
        self.elementos_grid['hormigas'] = []
        self.elementos_grid['caminos'] = []
        self.elementos_grid['mejor_camino'] = None
        
        # Actualizar grid display
        self.grid_display.set_data(self.grid)
    
    def ejecutar(self):
        """Ejecuta la aplicación"""
        print("🎬 Iniciando Pathfinding ACO Mejorado...")
        print("✅ Interfaz Tkinter sin problemas de layout")
        print("✅ Botones completamente responsivos")
        print("✅ Slider de velocidad funcional en tiempo real")
        print("✅ Área de información con scroll completo")
        print("✅ Modo edición de obstáculos interactivo")
        
        self.crear_interfaz()
        self.root.mainloop()

def demo_pathfinding_mejorado():
    """Ejecuta la demostración del pathfinding mejorado"""
    print("🗺️" + "="*60 + "🗺️")
    print("🐜 PATHFINDING ACO - VERSIÓN COMPLETAMENTE MEJORADA")
    print("🗺️" + "="*60 + "🗺️")
    
    # Crear grid
    grid = GridPathfindingMejorado(ancho=25, alto=20)
    
    print(f"\n🏗️ Grid configurado:")
    print(f"   Dimensiones: {grid.ancho}x{grid.alto}")
    print(f"   Inicio: ({grid.inicio.x}, {grid.inicio.y})")
    print(f"   Destino: ({grid.destino.x}, {grid.destino.y})")
    print(f"   Obstáculos iniciales: {len(grid.obstaculos)}")
    print(f"   Hormigas: {grid.num_hormigas}")
    
    print(f"\n🆕 TODAS LAS MEJORAS IMPLEMENTADAS:")
    print("   ✅ Interfaz Tkinter (elimina TODAS las sobreposiciones)")
    print("   ✅ Botones 100% responsivos y rápidos")
    print("   ✅ Slider de velocidad funcional en tiempo real")
    print("   ✅ Panel información con scroll completo y funcional")
    print("   ✅ Controles organizados en filas separadas")
    print("   ✅ Modo edición interactivo de obstáculos")
    print("   ✅ Renderizado optimizado para mejor rendimiento")
    print("   ✅ Eventos de mouse correctamente configurados")
    print("   ✅ Área de información más amplia y detallada")
    print("   ✅ Visualización más clara y profesional")
    
    # Ejecutar
    grid.ejecutar()

if __name__ == "__main__":
    demo_pathfinding_mejorado()
