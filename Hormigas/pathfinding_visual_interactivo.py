"""
VERSIÓN VISUAL INTERACTIVA: Pathfinding con Colonia de Hormigas

Visualización completa del algoritmo ACO para búsqueda de caminos:
- Animación de hormigas explorando el grid
- Visualización del rastro de feromonas en tiempo real
- Obstáculos interactivos que puedes modificar
- Múltiples configuraciones y comparaciones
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
from matplotlib.widgets import Slider, Button, CheckButtons
from matplotlib.patches import Rectangle
import random
import time
from dataclasses import dataclass
from typing import List, Tuple, Optional, Set
from enum import Enum
from collections import deque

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
class HormigaPathfinding:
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

class GridVisualInteractivo:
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
        self.num_hormigas = 20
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
        
        # Configuración visual
        self.fig = None
        self.axes = {}
        self.widgets = {}
        self.animation = None
        self.modo_edicion = False
        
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
            hormiga = HormigaPathfinding(
                id=i,
                posicion=Posicion(self.inicio.x, self.inicio.y),
                camino=[Posicion(self.inicio.x, self.inicio.y)],
                visitadas={Posicion(self.inicio.x, self.inicio.y)},
                activa=True,
                exito=False,
                color=colores[i]
            )
            self.hormigas.append(hormiga)
    
    def _mover_hormiga(self, hormiga: HormigaPathfinding) -> bool:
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
    
    def configurar_visualizacion(self):
        """Configura la interfaz visual completa"""
        self.fig = plt.figure(figsize=(20, 12))
        
        # Grid de subplots
        gs = self.fig.add_gridspec(3, 4, height_ratios=[3, 1, 1], width_ratios=[2, 1, 1, 1])
        
        # Ejes principales
        self.axes['grid'] = self.fig.add_subplot(gs[0, :2])
        self.axes['feromonas'] = self.fig.add_subplot(gs[0, 2])
        self.axes['estadisticas'] = self.fig.add_subplot(gs[0, 3])
        
        self.axes['exito'] = self.fig.add_subplot(gs[1, 0])
        self.axes['distancia'] = self.fig.add_subplot(gs[1, 1])
        self.axes['info'] = self.fig.add_subplot(gs[1, 2:])
        
        # Área de controles
        ax_controles = self.fig.add_subplot(gs[2, :])
        ax_controles.axis('off')
        
        # Configurar cada componente
        self._configurar_grid_principal()
        self._configurar_mapa_feromonas()
        self._configurar_graficos()
        self._configurar_controles(ax_controles)
        
        # Eventos del mouse para edición
        self.fig.canvas.mpl_connect('button_press_event', self._on_mouse_click)
        
        plt.tight_layout()
    
    def _configurar_grid_principal(self):
        """Configura la visualización del grid principal"""
        ax = self.axes['grid']
        ax.set_title('🐜 Pathfinding con Colonia de Hormigas - Grid Interactivo', 
                    fontsize=14, fontweight='bold')
        
        # Mostrar grid base
        self.grid_display = ax.imshow(self.grid, cmap='Set3', origin='upper', alpha=0.7)
        
        # Configurar límites y ticks
        ax.set_xlim(-0.5, self.ancho - 0.5)
        ax.set_ylim(self.alto - 0.5, -0.5)
        ax.set_xticks(range(0, self.ancho, 2))
        ax.set_yticks(range(0, self.alto, 2))
        ax.grid(True, alpha=0.3)
        
        # Elementos para animación
        self.elementos_grid = {
            'hormigas': [],
            'caminos': [],
            'mejor_camino': None,
            'texto_info': ax.text(0.02, 0.98, '', transform=ax.transAxes,
                                verticalalignment='top', fontsize=10,
                                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))
        }
    
    def _configurar_mapa_feromonas(self):
        """Configura la visualización de feromonas"""
        ax = self.axes['feromonas']
        ax.set_title('🧪 Mapa de Feromonas', fontsize=12, fontweight='bold')
        
        self.mapa_feromonas = ax.imshow(self.feromonas_display, cmap='Reds', 
                                       origin='upper', alpha=0.8)
        
        cbar = plt.colorbar(self.mapa_feromonas, ax=ax, shrink=0.8)
        cbar.set_label('Concentración', fontsize=10)
        
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
    
    def _configurar_graficos(self):
        """Configura los gráficos de seguimiento"""
        # Gráfico de tasa de éxito
        ax_exito = self.axes['exito']
        ax_exito.set_title('📈 Tasa de Éxito', fontsize=12, fontweight='bold')
        ax_exito.set_xlabel('Iteración')
        ax_exito.set_ylabel('% Éxito')
        ax_exito.set_ylim(0, 100)
        ax_exito.grid(True, alpha=0.3)
        
        self.linea_exito, = ax_exito.plot([], [], 'g-', linewidth=2)
        
        # Gráfico de mejor distancia
        ax_dist = self.axes['distancia']
        ax_dist.set_title('📏 Mejor Distancia', fontsize=12, fontweight='bold')
        ax_dist.set_xlabel('Iteración')
        ax_dist.set_ylabel('Distancia')
        ax_dist.grid(True, alpha=0.3)
        
        self.linea_distancia, = ax_dist.plot([], [], 'b-', linewidth=2)
        
        # Panel de información
        ax_info = self.axes['info']
        ax_info.set_title('📊 Información del Sistema', fontsize=12, fontweight='bold')
        ax_info.axis('off')
        
        self.texto_info_sistema = ax_info.text(0.05, 0.95, '', transform=ax_info.transAxes,
                                             verticalalignment='top', fontsize=10,
                                             bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.8))
    
    def _configurar_controles(self, ax_controles):
        """Configura los controles interactivos"""
        # Sliders
        y_pos = 0.8
        x_positions = [0.05, 0.2, 0.35, 0.5, 0.65]
        
        ax_alpha = plt.axes([x_positions[0], y_pos, 0.1, 0.04])
        ax_beta = plt.axes([x_positions[1], y_pos, 0.1, 0.04])
        ax_rho = plt.axes([x_positions[2], y_pos, 0.1, 0.04])
        ax_vel = plt.axes([x_positions[3], y_pos, 0.1, 0.04])
        
        self.widgets['slider_alpha'] = Slider(ax_alpha, 'α', 0.1, 3.0, valinit=self.alpha, valfmt='%.1f')
        self.widgets['slider_beta'] = Slider(ax_beta, 'β', 0.1, 5.0, valinit=self.beta, valfmt='%.1f')
        self.widgets['slider_rho'] = Slider(ax_rho, 'ρ', 0.01, 0.3, valinit=self.rho, valfmt='%.2f')
        self.widgets['slider_vel'] = Slider(ax_vel, 'Vel', 50, 500, valinit=self.velocidad, valfmt='%d')
        
        # Botones
        y_btn = 0.6
        ax_play = plt.axes([x_positions[0], y_btn, 0.08, 0.05])
        ax_pause = plt.axes([x_positions[1], y_btn, 0.08, 0.05])
        ax_reset = plt.axes([x_positions[2], y_btn, 0.08, 0.05])
        ax_edit = plt.axes([x_positions[3], y_btn, 0.08, 0.05])
        
        self.widgets['btn_play'] = Button(ax_play, '▶ Play')
        self.widgets['btn_pause'] = Button(ax_pause, '⏸ Pause')
        self.widgets['btn_reset'] = Button(ax_reset, '🔄 Reset')
        self.widgets['btn_edit'] = Button(ax_edit, '✏️ Edit')
        
        # Conectar eventos
        self.widgets['slider_alpha'].on_changed(lambda val: setattr(self, 'alpha', val))
        self.widgets['slider_beta'].on_changed(lambda val: setattr(self, 'beta', val))
        self.widgets['slider_rho'].on_changed(lambda val: setattr(self, 'rho', val))
        self.widgets['slider_vel'].on_changed(self._actualizar_velocidad)
        
        self.widgets['btn_play'].on_clicked(self._iniciar_animacion)
        self.widgets['btn_pause'].on_clicked(self._pausar_animacion)
        self.widgets['btn_reset'].on_clicked(self._reiniciar_sistema)
        self.widgets['btn_edit'].on_clicked(self._toggle_modo_edicion)
    
    def _actualizar_velocidad(self, val):
        self.velocidad = int(val)
        if self.animation:
            self.animation.event_source.interval = self.velocidad
    
    def _iniciar_animacion(self, event):
        if not self.ejecutando:
            self.ejecutando = True
            self._crear_hormigas()
            self.animation = animation.FuncAnimation(
                self.fig, self._actualizar_frame,
                interval=self.velocidad, blit=False, repeat=True
            )
    
    def _pausar_animacion(self, event):
        self.pausado = not self.pausado
    
    def _reiniciar_sistema(self, event):
        self.ejecutando = False
        self.pausado = False
        if self.animation:
            self.animation.event_source.stop()
        
        # Reiniciar estado
        self.iteracion = 0
        self.mejor_camino = None
        self.mejor_distancia = float('inf')
        self.feromonas = np.ones((self.alto, self.ancho)) * 0.1
        self.historial_exito.clear()
        self.historial_distancia.clear()
        
        self._limpiar_visualizacion()
    
    def _toggle_modo_edicion(self, event):
        self.modo_edicion = not self.modo_edicion
        if self.modo_edicion:
            self.widgets['btn_edit'].label.set_text('💾 Save')
            print("Modo edición activado: Click para agregar/remover obstáculos")
        else:
            self.widgets['btn_edit'].label.set_text('✏️ Edit')
            print("Modo edición desactivado")
    
    def _on_mouse_click(self, event):
        """Maneja clicks del mouse para edición"""
        if not self.modo_edicion or event.inaxes != self.axes['grid']:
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
            self.grid_display.set_data(self.grid)
            self.fig.canvas.draw()
    
    def _actualizar_frame(self, frame):
        """Actualiza un frame de la animación"""
        if self.pausado:
            return []
        
        hormigas_activas = sum(1 for h in self.hormigas if h.activa)
        
        if hormigas_activas > 0:
            # Mover hormigas activas
            for hormiga in self.hormigas:
                if hormiga.activa:
                    self._mover_hormiga(hormiga)
        else:
            # Fin de iteración
            self._finalizar_iteracion()
        
        # Actualizar visualización
        self._actualizar_visualizacion()
        
        return []
    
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
        """Actualiza todos los elementos visuales"""
        self._actualizar_grid_principal()
        self._actualizar_mapa_feromonas()
        self._actualizar_graficos()
        self._actualizar_info_sistema()
    
    def _actualizar_grid_principal(self):
        """Actualiza la visualización del grid principal"""
        ax = self.axes['grid']
        
        # Limpiar elementos anteriores
        for elemento in self.elementos_grid['hormigas']:
            elemento.remove()
        for elemento in self.elementos_grid['caminos']:
            elemento.remove()
        
        self.elementos_grid['hormigas'] = []
        self.elementos_grid['caminos'] = []
        
        # Dibujar hormigas activas y sus caminos
        for hormiga in self.hormigas:
            if hormiga.activa:
                # Dibujar hormiga
                punto = ax.scatter(hormiga.posicion.x, hormiga.posicion.y, 
                                 c=[hormiga.color], s=30, zorder=10, alpha=0.8)
                self.elementos_grid['hormigas'].append(punto)
                
                # Dibujar camino parcial
                if len(hormiga.camino) > 1:
                    camino_x = [pos.x for pos in hormiga.camino]
                    camino_y = [pos.y for pos in hormiga.camino]
                    linea, = ax.plot(camino_x, camino_y, color=hormiga.color, 
                                   alpha=0.5, linewidth=1, linestyle=':')
                    self.elementos_grid['caminos'].append(linea)
        
        # Dibujar mejor camino
        if self.mejor_camino:
            if self.elementos_grid['mejor_camino']:
                self.elementos_grid['mejor_camino'].remove()
            
            camino_x = [pos.x for pos in self.mejor_camino]
            camino_y = [pos.y for pos in self.mejor_camino]
            
            self.elementos_grid['mejor_camino'], = ax.plot(
                camino_x, camino_y, 'red', linewidth=3, alpha=0.8,
                label=f'Mejor: {self.mejor_distancia:.1f}'
            )
        
        # Actualizar información
        hormigas_activas = sum(1 for h in self.hormigas if h.activa)
        exitosos = sum(1 for h in self.hormigas if h.exito)
        
        info_text = f"""Iteración: {self.iteracion}
Hormigas: {hormigas_activas}/{self.num_hormigas}
Exitosos: {exitosos}
Mejor distancia: {self.mejor_distancia:.2f}

Parámetros:
α={self.alpha:.2f} β={self.beta:.2f} ρ={self.rho:.3f}

{'MODO EDICIÓN' if self.modo_edicion else 'SIMULACIÓN'}"""
        
        self.elementos_grid['texto_info'].set_text(info_text)
    
    def _actualizar_mapa_feromonas(self):
        """Actualiza el mapa de feromonas"""
        self.mapa_feromonas.set_data(self.feromonas_display)
        if self.feromonas_display.max() > 0:
            self.mapa_feromonas.set_clim(vmin=0, vmax=self.feromonas_display.max())
    
    def _actualizar_graficos(self):
        """Actualiza los gráficos de seguimiento"""
        if len(self.historial_exito) > 1:
            x_data = list(range(len(self.historial_exito)))
            
            # Gráfico de éxito
            self.linea_exito.set_data(x_data, list(self.historial_exito))
            self.axes['exito'].relim()
            self.axes['exito'].autoscale_view()
            
            # Gráfico de distancia
            if len(self.historial_distancia) > 1:
                x_data_dist = list(range(len(self.historial_distancia)))
                self.linea_distancia.set_data(x_data_dist, list(self.historial_distancia))
                self.axes['distancia'].relim()
                self.axes['distancia'].autoscale_view()
    
    def _actualizar_info_sistema(self):
        """Actualiza la información del sistema"""
        exitosos = sum(1 for h in self.hormigas if h.exito)
        activos = sum(1 for h in self.hormigas if h.activa)
        
        promedio_dist = np.mean([h.distancia_recorrida for h in self.hormigas 
                               if h.exito]) if exitosos > 0 else 0
        
        tasa_exito_actual = (exitosos / self.num_hormigas) * 100 if self.num_hormigas > 0 else 0
        
        info_texto = f"""🐜 ESTADO ACTUAL:
Iteración: {self.iteracion}
Hormigas activas: {activos}
Éxitos esta iteración: {exitosos}
Tasa de éxito: {tasa_exito_actual:.1f}%

📊 ESTADÍSTICAS:
Mejor distancia global: {self.mejor_distancia:.2f}
Distancia promedio (exitosos): {promedio_dist:.2f}
Total obstáculos: {len(self.obstaculos)}

⚙️ PARÁMETROS ACO:
Alpha (feromonas): {self.alpha:.2f}
Beta (heurística): {self.beta:.2f}
Rho (evaporación): {self.rho:.3f}
Velocidad: {self.velocidad} ms

🎮 CONTROLES:
{'✏️ MODO EDICIÓN ACTIVO' if self.modo_edicion else '▶️ SIMULACIÓN ACTIVA'}
Click en el grid para editar obstáculos"""
        
        self.texto_info_sistema.set_text(info_texto)
    
    def _limpiar_visualizacion(self):
        """Limpia elementos visuales"""
        # Limpiar grid
        for elemento in self.elementos_grid['hormigas']:
            elemento.remove()
        for elemento in self.elementos_grid['caminos']:
            elemento.remove()
        if self.elementos_grid['mejor_camino']:
            self.elementos_grid['mejor_camino'].remove()
        
        self.elementos_grid['hormigas'] = []
        self.elementos_grid['caminos'] = []
        self.elementos_grid['mejor_camino'] = None
        
        # Limpiar gráficos
        self.linea_exito.set_data([], [])
        self.linea_distancia.set_data([], [])
        
        self._actualizar_visualizacion()
    
    def ejecutar_visualizacion(self):
        """Ejecuta la visualización completa"""
        print("🎬 Iniciando visualización de Pathfinding ACO...")
        print("🎮 Controles:")
        print("   ▶️ Play: Iniciar simulación")
        print("   ⏸️ Pause: Pausar/reanudar")
        print("   🔄 Reset: Reiniciar todo")
        print("   ✏️ Edit: Modo edición de obstáculos")
        print("   🎛️ Sliders: Ajustar parámetros")
        print("   🖱️ Click: Agregar/remover obstáculos (en modo edición)")
        
        self.configurar_visualizacion()
        plt.show()

def demo_pathfinding_visual():
    """Ejecuta la demostración de pathfinding visual"""
    print("🗺️" + "="*60 + "🗺️")
    print("🐜 PATHFINDING ACO - VISUALIZACIÓN INTERACTIVA")
    print("🗺️" + "="*60 + "🗺️")
    
    # Crear grid
    grid_visual = GridVisualInteractivo(ancho=25, alto=20)
    
    print(f"\n🏗️ Grid configurado: {grid_visual.ancho}x{grid_visual.alto}")
    print(f"📍 Inicio: ({grid_visual.inicio.x}, {grid_visual.inicio.y})")
    print(f"🎯 Destino: ({grid_visual.destino.x}, {grid_visual.destino.y})")
    print(f"🚧 Obstáculos: {len(grid_visual.obstaculos)}")
    
    print(f"\n🐜 Configuración inicial:")
    print(f"   Hormigas: {grid_visual.num_hormigas}")
    print(f"   α: {grid_visual.alpha}, β: {grid_visual.beta}, ρ: {grid_visual.rho}")
    
    print(f"\n🎨 Características:")
    print("   ✅ Visualización en tiempo real de hormigas")
    print("   ✅ Mapa dinámico de feromonas")
    print("   ✅ Edición interactiva de obstáculos")
    print("   ✅ Gráficos de convergencia y éxito")
    print("   ✅ Controles de parámetros en vivo")
    
    # Ejecutar
    grid_visual.ejecutar_visualizacion()

if __name__ == "__main__":
    demo_pathfinding_visual()
