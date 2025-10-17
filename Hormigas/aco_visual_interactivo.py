"""
VERSIÓN VISUAL INTERACTIVA: Algoritmo de Colonia de Hormigas

Esta implementación proporciona una visualización completa e interactiva del algoritmo ACO:
- Animación en tiempo real de las hormigas
- Mapa de feromonas dinámico
- Controles interactivos para parámetros
- Múltiples vistas simultáneas
- Estadísticas en vivo
"""

import numpy as np
import matplotlib
# Si el backend actual es 'agg' (sin GUI), intentar usar TkAgg para que los
# widgets (Button, Slider) se muestren en entornos de escritorio Windows/Mac/Linux
try:
    if 'agg' in matplotlib.get_backend().lower():
        matplotlib.use('TkAgg')
except Exception:
    # Si no se puede cambiar el backend, continuar y matplotlib elegirá el mejor
    pass
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider, Button, CheckButtons
import random
import time
from dataclasses import dataclass
from typing import List, Tuple, Optional
import threading
from collections import deque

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
class HormigaVisual:
    """Representa una hormiga con información visual"""
    id: int
    posicion_actual: int
    ruta_actual: List[int]
    distancia_actual: float
    color: str
    activa: bool = True
    ciudades_visitadas: set = None
    
    def __post_init__(self):
        if self.ciudades_visitadas is None:
            self.ciudades_visitadas = set()

class ACOVisualInteractivo:
    def __init__(self, ciudades: List[Ciudad]):
        """Inicializa el sistema ACO visual e interactivo"""
        self.ciudades = ciudades
        self.num_ciudades = len(ciudades)
        
        # Parámetros del algoritmo (valores iniciales)
        self.num_hormigas = 15
        self.alpha = 1.0
        self.beta = 2.0
        self.rho = 0.1
        self.q = 100.0
        
        # Estado del algoritmo
        self.iteracion_actual = 0
        self.ejecutando = False
        self.pausado = False
        self.velocidad_animacion = 100  # ms entre frames
        
        # Matrices del algoritmo
        self.distancias = self._calcular_matriz_distancias()
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades)) * 0.1
        self.heuristica = 1.0 / (self.distancias + np.eye(self.num_ciudades))
        
        # Mejor solución
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        
        # Historial para gráficos
        self.historial_distancias = deque(maxlen=100)
        self.historial_diversidad = deque(maxlen=100)
        
        # Hormigas visuales
        self.hormigas = []
        self._crear_hormigas()
        
        # Configuración de la visualización
        self.fig = None
        self.axes = {}
        self.widgets = {}
        self.animation = None
        
        # Datos para animación
        self.frame_actual = 0
        self.rutas_completas = []
        
    def _calcular_matriz_distancias(self) -> np.ndarray:
        """Calcula la matriz de distancias entre ciudades"""
        matriz = np.zeros((self.num_ciudades, self.num_ciudades))
        for i in range(self.num_ciudades):
            for j in range(self.num_ciudades):
                if i != j:
                    matriz[i][j] = self.ciudades[i].distancia_a(self.ciudades[j])
        return matriz
    
    def _crear_hormigas(self):
        """Crea las hormigas visuales con colores únicos"""
        self.hormigas = []
        colores = plt.cm.Set3(np.linspace(0, 1, self.num_hormigas))
        
        for i in range(self.num_hormigas):
            ciudad_inicial = random.randint(0, self.num_ciudades - 1)
            hormiga = HormigaVisual(
                id=i,
                posicion_actual=ciudad_inicial,
                ruta_actual=[ciudad_inicial],
                distancia_actual=0.0,
                color=colores[i],
                ciudades_visitadas={ciudad_inicial}
            )
            self.hormigas.append(hormiga)
    
    def _seleccionar_siguiente_ciudad(self, hormiga: HormigaVisual) -> Optional[int]:
        """Selecciona la siguiente ciudad para una hormiga"""
        ciudad_actual = hormiga.posicion_actual
        ciudades_disponibles = set(range(self.num_ciudades)) - hormiga.ciudades_visitadas
        
        if not ciudades_disponibles:
            return None  # Todas las ciudades visitadas
        
        probabilidades = []
        ciudades_lista = list(ciudades_disponibles)
        
        for ciudad in ciudades_lista:
            feromona = self.feromonas[ciudad_actual][ciudad] ** self.alpha
            heuristica_valor = self.heuristica[ciudad_actual][ciudad] ** self.beta
            probabilidad = feromona * heuristica_valor
            probabilidades.append(probabilidad)
        
        # Normalizar probabilidades
        suma_total = sum(probabilidades)
        if suma_total == 0:
            return random.choice(ciudades_lista)
        
        probabilidades = [p / suma_total for p in probabilidades]
        
        # Selección por ruleta
        r = random.random()
        acumulado = 0
        
        for i, prob in enumerate(probabilidades):
            acumulado += prob
            if r <= acumulado:
                return ciudades_lista[i]
        
        return ciudades_lista[-1]
    
    def _mover_hormiga(self, hormiga: HormigaVisual) -> bool:
        """Mueve una hormiga a la siguiente ciudad. Retorna True si completó el tour"""
        siguiente_ciudad = self._seleccionar_siguiente_ciudad(hormiga)
        
        if siguiente_ciudad is None:
            # Tour completo, regresar al inicio
            ciudad_inicio = hormiga.ruta_actual[0]
            distancia_regreso = self.distancias[hormiga.posicion_actual][ciudad_inicio]
            hormiga.distancia_actual += distancia_regreso
            hormiga.ruta_actual.append(ciudad_inicio)
            hormiga.activa = False
            return True
        
        # Mover a la siguiente ciudad
        distancia_movimiento = self.distancias[hormiga.posicion_actual][siguiente_ciudad]
        hormiga.distancia_actual += distancia_movimiento
        hormiga.posicion_actual = siguiente_ciudad
        hormiga.ruta_actual.append(siguiente_ciudad)
        hormiga.ciudades_visitadas.add(siguiente_ciudad)
        
        return False
    
    def _actualizar_feromonas(self):
        """Actualiza las feromonas basándose en las rutas completadas"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Depósito de feromonas por rutas completadas
        for hormiga in self.hormigas:
            if not hormiga.activa and len(hormiga.ruta_actual) == self.num_ciudades + 1:
                cantidad = self.q / hormiga.distancia_actual
                
                for i in range(len(hormiga.ruta_actual) - 1):
                    ciudad_origen = hormiga.ruta_actual[i]
                    ciudad_destino = hormiga.ruta_actual[i + 1]
                    
                    self.feromonas[ciudad_origen][ciudad_destino] += cantidad
                    self.feromonas[ciudad_destino][ciudad_origen] += cantidad
                
                # Actualizar mejor solución
                if hormiga.distancia_actual < self.mejor_distancia:
                    self.mejor_distancia = hormiga.distancia_actual
                    self.mejor_ruta = hormiga.ruta_actual[:-1].copy()  # Sin el regreso al inicio
    
    def _reiniciar_hormigas(self):
        """Reinicia todas las hormigas para una nueva iteración"""
        for hormiga in self.hormigas:
            ciudad_inicial = random.randint(0, self.num_ciudades - 1)
            hormiga.posicion_actual = ciudad_inicial
            hormiga.ruta_actual = [ciudad_inicial]
            hormiga.distancia_actual = 0.0
            hormiga.activa = True
            hormiga.ciudades_visitadas = {ciudad_inicial}
    
    def _calcular_diversidad(self) -> float:
        """Calcula la diversidad de las rutas actuales"""
        if not self.hormigas:
            return 0.0
        
        rutas_activas = [tuple(h.ruta_actual) for h in self.hormigas if h.activa]
        if len(rutas_activas) <= 1:
            return 0.0
        
        rutas_unicas = len(set(rutas_activas))
        return rutas_unicas / len(rutas_activas)
    
    def configurar_visualizacion(self):
        """Configura la interfaz visual completa"""
        # Crear figura con subplots - tamaño más pequeño y mejor distribución
        self.fig = plt.figure(figsize=(16, 10))
        
        # Definir el grid de subplots con más espacio
        gs = self.fig.add_gridspec(3, 3, height_ratios=[3, 1.5, 0.8], width_ratios=[2, 1, 1],
                                  hspace=0.4, wspace=0.3)
        
        # Axes principales
        self.axes['main'] = self.fig.add_subplot(gs[0, :2])  # Mapa principal grande
        self.axes['feromonas'] = self.fig.add_subplot(gs[0, 2])  # Mapa de feromonas
        self.axes['convergencia'] = self.fig.add_subplot(gs[1, 0])  # Gráfico de convergencia
        self.axes['diversidad'] = self.fig.add_subplot(gs[1, 1])  # Gráfico de diversidad
        self.axes['estadisticas'] = self.fig.add_subplot(gs[1, 2])  # Panel de estadísticas
        
        # Configurar cada componente
        self._configurar_mapa_principal()
        self._configurar_mapa_feromonas()
        self._configurar_graficos_seguimiento()
        self._configurar_panel_estadisticas()
        
        # Configurar controles interactivos en la parte inferior
        self._configurar_controles_mejorados()
        
        # Ajustar layout con más espaciado
        plt.subplots_adjust(bottom=0.15, top=0.95, left=0.08, right=0.95)
    
    def _configurar_mapa_principal(self):
        """Configura el mapa principal con ciudades y hormigas"""
        ax = self.axes['main']
        ax.set_title('🐜 Algoritmo de Colonia de Hormigas - Visualización en Tiempo Real', 
                    fontsize=14, fontweight='bold', pad=20)
        
        # Dibujar ciudades
        x_coords = [ciudad.x for ciudad in self.ciudades]
        y_coords = [ciudad.y for ciudad in self.ciudades]
        
        ax.scatter(x_coords, y_coords, c='red', s=150, zorder=5, 
                  marker='s', edgecolors='black', linewidth=2, label='Ciudades')
        
        # Etiquetar ciudades
        for i, ciudad in enumerate(self.ciudades):
            ax.annotate(f'{i}', (ciudad.x, ciudad.y), 
                       xytext=(0, 0), textcoords='offset points', 
                       ha='center', va='center', fontweight='bold', 
                       color='white', fontsize=10)
        
        # Configurar límites y estilo
        margin = 5
        ax.set_xlim(min(x_coords) - margin, max(x_coords) + margin)
        ax.set_ylim(min(y_coords) - margin, max(y_coords) + margin)
        ax.set_xlabel('Coordenada X', fontsize=12)
        ax.set_ylabel('Coordenada Y', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper right')
        
        # Preparar elementos para animación
        self.elementos_animacion = {
            'hormigas_puntos': [],
            'rutas_lineas': [],
            'mejor_ruta_linea': None,
            'texto_info': ax.text(0.02, 0.98, '', transform=ax.transAxes, 
                                verticalalignment='top', fontsize=10,
                                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        }
    
    def _configurar_mapa_feromonas(self):
        """Configura la visualización del mapa de feromonas"""
        ax = self.axes['feromonas']
        ax.set_title('🧪 Mapa de Feromonas', fontsize=12, fontweight='bold')
        
        # Crear mapa de calor inicial
        self.mapa_feromonas = ax.imshow(self.feromonas, cmap='Reds', 
                                       interpolation='bilinear', alpha=0.8)
        
        # Agregar barra de color
        cbar = plt.colorbar(self.mapa_feromonas, ax=ax, shrink=0.8)
        cbar.set_label('Concentración de Feromonas', fontsize=10)
        
        # Configurar ejes
        ax.set_xlabel('Ciudad Destino')
        ax.set_ylabel('Ciudad Origen')
        
        # Agregar etiquetas de ciudades
        ax.set_xticks(range(self.num_ciudades))
        ax.set_yticks(range(self.num_ciudades))
        ax.set_xticklabels(range(self.num_ciudades))
        ax.set_yticklabels(range(self.num_ciudades))
    
    def _configurar_graficos_seguimiento(self):
        """Configura los gráficos de convergencia y diversidad"""
        # Gráfico de convergencia
        ax_conv = self.axes['convergencia']
        ax_conv.set_title('📈 Convergencia', fontsize=12, fontweight='bold')
        ax_conv.set_xlabel('Iteración')
        ax_conv.set_ylabel('Mejor Distancia')
        ax_conv.grid(True, alpha=0.3)
        
        self.linea_convergencia, = ax_conv.plot([], [], 'b-', linewidth=2)
        
        # Gráfico de diversidad
        ax_div = self.axes['diversidad']
        ax_div.set_title('🌈 Diversidad de Rutas', fontsize=12, fontweight='bold')
        ax_div.set_xlabel('Iteración')
        ax_div.set_ylabel('Diversidad')
        ax_div.grid(True, alpha=0.3)
        ax_div.set_ylim(0, 1)
        
        self.linea_diversidad, = ax_div.plot([], [], 'g-', linewidth=2)
    
    def _configurar_panel_estadisticas(self):
        """Configura el panel de estadísticas en tiempo real"""
        ax = self.axes['estadisticas']
        ax.set_title('📊 Estadísticas', fontsize=10, fontweight='bold')
        ax.axis('off')
        
        # Texto de estadísticas que se actualizará - más compacto
        self.texto_estadisticas = ax.text(0.05, 0.95, '', transform=ax.transAxes,
                                        verticalalignment='top', fontsize=9,
                                        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
    
    def _configurar_controles_mejorados(self):
        """Configura los controles interactivos con mejor layout"""
        # Posiciones para los controles en la parte inferior
        slider_height = 0.02
        button_height = 0.03
        y_slider = 0.08
        y_button = 0.03
        
        # Sliders para parámetros - más pequeños y mejor distribuidos
        slider_width = 0.12
        x_positions = [0.1, 0.25, 0.4, 0.55, 0.7]
        
        # Crear axes para sliders
        ax_alpha = plt.axes([x_positions[0], y_slider, slider_width, slider_height])
        ax_beta = plt.axes([x_positions[1], y_slider, slider_width, slider_height])
        ax_rho = plt.axes([x_positions[2], y_slider, slider_width, slider_height])
        ax_velocidad = plt.axes([x_positions[3], y_slider, slider_width, slider_height])
        
        # Crear sliders
        self.widgets['slider_alpha'] = Slider(ax_alpha, 'α', 0.1, 3.0, valinit=self.alpha, valfmt='%.1f')
        self.widgets['slider_beta'] = Slider(ax_beta, 'β', 0.1, 5.0, valinit=self.beta, valfmt='%.1f')
        self.widgets['slider_rho'] = Slider(ax_rho, 'ρ', 0.01, 0.5, valinit=self.rho, valfmt='%.2f')
        self.widgets['slider_velocidad'] = Slider(ax_velocidad, 'Vel(ms)', 50, 300, valinit=self.velocidad_animacion, valfmt='%d')
        
        # Botones de control - más pequeños
        button_width = 0.08
        x_buttons = [0.1, 0.2, 0.3, 0.4, 0.5]
        
        ax_play = plt.axes([x_buttons[0], y_button, button_width, button_height])
        ax_pause = plt.axes([x_buttons[1], y_button, button_width, button_height])
        ax_reset = plt.axes([x_buttons[2], y_button, button_width, button_height])
        ax_step = plt.axes([x_buttons[3], y_button, button_width, button_height])
        
        self.widgets['btn_play'] = Button(ax_play, '▶ Play')
        self.widgets['btn_pause'] = Button(ax_pause, '⏸ Pause')
        self.widgets['btn_reset'] = Button(ax_reset, '🔄 Reset')
        self.widgets['btn_step'] = Button(ax_step, '👣 Step')
        
        # Conectar eventos
        self.widgets['slider_alpha'].on_changed(self._actualizar_alpha)
        self.widgets['slider_beta'].on_changed(self._actualizar_beta)
        self.widgets['slider_rho'].on_changed(self._actualizar_rho)
        self.widgets['slider_velocidad'].on_changed(self._actualizar_velocidad)
        
        self.widgets['btn_play'].on_clicked(self._iniciar_animacion)
        self.widgets['btn_pause'].on_clicked(self._pausar_animacion)
        self.widgets['btn_reset'].on_clicked(self._reiniciar_todo)
        self.widgets['btn_step'].on_clicked(self._paso_manual)
    
    def _actualizar_alpha(self, val):
        self.alpha = val
    
    def _actualizar_beta(self, val):
        self.beta = val
    
    def _actualizar_rho(self, val):
        self.rho = val
    
    def _actualizar_velocidad(self, val):
        self.velocidad_animacion = int(val)
        if self.animation:
            self.animation.event_source.interval = self.velocidad_animacion
    
    def _iniciar_animacion(self, event):
        if not self.ejecutando:
            self.ejecutando = True
            self.pausado = False
            self.animation = animation.FuncAnimation(
                self.fig, self._actualizar_frame, 
                interval=self.velocidad_animacion, 
                blit=False, repeat=True
            )
    
    def _pausar_animacion(self, event):
        self.pausado = not self.pausado
    
    def _reiniciar_todo(self, event):
        self.ejecutando = False
        self.pausado = False
        if self.animation:
            self.animation.event_source.stop()
        
        # Reiniciar estado
        self.iteracion_actual = 0
        self.frame_actual = 0
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades)) * 0.1
        self.historial_distancias.clear()
        self.historial_diversidad.clear()
        
        self._reiniciar_hormigas()
        self._limpiar_visualizacion()
    
    def _paso_manual(self, event):
        if not self.ejecutando:
            self._actualizar_frame(0)
    
    def _actualizar_frame(self, frame):
        """Actualiza un frame de la animación"""
        if self.pausado:
            return []
        
        # Lógica del algoritmo ACO
        hormigas_activas = sum(1 for h in self.hormigas if h.activa)
        
        if hormigas_activas > 0:
            # Mover hormigas activas
            for hormiga in self.hormigas:
                if hormiga.activa:
                    self._mover_hormiga(hormiga)
        else:
            # Todas las hormigas completaron sus rutas
            self._actualizar_feromonas()
            
            # Guardar estadísticas
            self.historial_distancias.append(self.mejor_distancia)
            self.historial_diversidad.append(self._calcular_diversidad())
            
            # Nueva iteración
            self.iteracion_actual += 1
            self._reiniciar_hormigas()
        
        # Actualizar visualización
        self._actualizar_visualizacion()
        
        self.frame_actual += 1
        return []
    
    def _actualizar_visualizacion(self):
        """Actualiza todos los elementos visuales"""
        self._actualizar_mapa_principal()
        self._actualizar_mapa_feromonas()
        self._actualizar_graficos_seguimiento()
        self._actualizar_estadisticas()
    
    def _actualizar_mapa_principal(self):
        """Actualiza el mapa principal con posiciones de hormigas y rutas"""
        ax = self.axes['main']
        
        # Limpiar elementos anteriores
        for elemento in self.elementos_animacion['hormigas_puntos']:
            elemento.remove()
        for elemento in self.elementos_animacion['rutas_lineas']:
            elemento.remove()
        
        self.elementos_animacion['hormigas_puntos'] = []
        self.elementos_animacion['rutas_lineas'] = []
        
        # Dibujar hormigas activas
        for hormiga in self.hormigas:
            if hormiga.activa and len(hormiga.ruta_actual) > 0:
                ciudad_actual = hormiga.ruta_actual[-1]
                x, y = self.ciudades[ciudad_actual].x, self.ciudades[ciudad_actual].y
                
                punto = ax.scatter(x, y, c=[hormiga.color], s=50, zorder=10, 
                                 marker='o', alpha=0.8, edgecolors='black', linewidth=1)
                self.elementos_animacion['hormigas_puntos'].append(punto)
                
                # Dibujar ruta parcial de la hormiga
                if len(hormiga.ruta_actual) > 1:
                    ruta_x = [self.ciudades[i].x for i in hormiga.ruta_actual]
                    ruta_y = [self.ciudades[i].y for i in hormiga.ruta_actual]
                    linea, = ax.plot(ruta_x, ruta_y, color=hormiga.color, 
                                   alpha=0.6, linewidth=1, linestyle=':')
                    self.elementos_animacion['rutas_lineas'].append(linea)
        
        # Dibujar mejor ruta si existe
        if self.mejor_ruta and len(self.mejor_ruta) > 1:
            if self.elementos_animacion['mejor_ruta_linea']:
                self.elementos_animacion['mejor_ruta_linea'].remove()
            
            ruta_x = [self.ciudades[i].x for i in self.mejor_ruta] + [self.ciudades[self.mejor_ruta[0]].x]
            ruta_y = [self.ciudades[i].y for i in self.mejor_ruta] + [self.ciudades[self.mejor_ruta[0]].y]
            
            self.elementos_animacion['mejor_ruta_linea'], = ax.plot(
                ruta_x, ruta_y, 'red', linewidth=3, alpha=0.8, 
                label=f'Mejor Ruta (Dist: {self.mejor_distancia:.2f})'
            )
        
        # Actualizar información
        hormigas_activas = sum(1 for h in self.hormigas if h.activa)
        info_text = f"""Iteración: {self.iteracion_actual}
Hormigas Activas: {hormigas_activas}/{self.num_hormigas}
Mejor Distancia: {self.mejor_distancia:.2f}
Frame: {self.frame_actual}

Parámetros:
α: {self.alpha:.2f}  β: {self.beta:.2f}  ρ: {self.rho:.3f}"""
        
        self.elementos_animacion['texto_info'].set_text(info_text)
    
    def _actualizar_mapa_feromonas(self):
        """Actualiza el mapa de calor de feromonas"""
        self.mapa_feromonas.set_data(self.feromonas)
        self.mapa_feromonas.set_clim(vmin=self.feromonas.min(), vmax=self.feromonas.max())
    
    def _actualizar_graficos_seguimiento(self):
        """Actualiza los gráficos de convergencia y diversidad"""
        if len(self.historial_distancias) > 1:
            x_data = list(range(len(self.historial_distancias)))
            
            # Actualizar convergencia
            self.linea_convergencia.set_data(x_data, list(self.historial_distancias))
            self.axes['convergencia'].relim()
            self.axes['convergencia'].autoscale_view()
            
            # Actualizar diversidad
            if len(self.historial_diversidad) > 1:
                self.linea_diversidad.set_data(x_data, list(self.historial_diversidad))
                self.axes['diversidad'].relim()
                self.axes['diversidad'].autoscale_view()
    
    def _actualizar_estadisticas(self):
        """Actualiza el panel de estadísticas"""
        hormigas_activas = sum(1 for h in self.hormigas if h.activa)
        rutas_completas = sum(1 for h in self.hormigas if not h.activa)
        
        # Calcular estadísticas de distancias
        distancias_actuales = [h.distancia_actual for h in self.hormigas if not h.activa]
        dist_promedio = np.mean(distancias_actuales) if distancias_actuales else 0
        
        # Texto más compacto para evitar sobreposición
        stats_text = f"""🐜 Estado:
Iter: {self.iteracion_actual}
Activas: {hormigas_activas}
Completas: {rutas_completas}

📊 Estadísticas:
Mejor: {self.mejor_distancia:.2f}
Promedio: {dist_promedio:.2f}

⚙️ Parámetros:
α: {self.alpha:.2f}
β: {self.beta:.2f}
ρ: {self.rho:.3f}"""
        
        self.texto_estadisticas.set_text(stats_text)
    
    def _limpiar_visualizacion(self):
        """Limpia todos los elementos visuales"""
        # Limpiar mapa principal
        for elemento in self.elementos_animacion['hormigas_puntos']:
            elemento.remove()
        for elemento in self.elementos_animacion['rutas_lineas']:
            elemento.remove()
        if self.elementos_animacion['mejor_ruta_linea']:
            self.elementos_animacion['mejor_ruta_linea'].remove()
        
        self.elementos_animacion['hormigas_puntos'] = []
        self.elementos_animacion['rutas_lineas'] = []
        self.elementos_animacion['mejor_ruta_linea'] = None
        
        # Limpiar gráficos
        self.linea_convergencia.set_data([], [])
        self.linea_diversidad.set_data([], [])
        
        # Actualizar visualización
        self._actualizar_visualizacion()
    
    def ejecutar_visualizacion(self):
        """Inicia la visualización interactiva completa"""
        print("🎬 Iniciando visualización interactiva del algoritmo ACO...")
        print("🎮 Controles disponibles:")
        print("   ▶ Play: Inicia la animación automática")
        print("   ⏸ Pause: Pausa/reanuda la animación")
        print("   🔄 Reset: Reinicia todo el algoritmo")
        print("   👣 Step: Ejecuta un paso manual")
        print("   🎛️ Sliders: Ajusta parámetros en tiempo real")
        
        self.configurar_visualizacion()
        plt.show()

def crear_ciudades_visuales() -> List[Ciudad]:
    """Crea un conjunto de ciudades para la visualización"""
    ciudades = [
        Ciudad(0, 20, 80),
        Ciudad(1, 80, 80),
        Ciudad(2, 90, 60),
        Ciudad(3, 85, 20),
        Ciudad(4, 50, 10),
        Ciudad(5, 15, 30),
        Ciudad(6, 10, 60),
        Ciudad(7, 45, 50),
        Ciudad(8, 60, 70),
        Ciudad(9, 70, 40)
    ]
    return ciudades

def demo_visual_interactivo():
    """Ejecuta la demostración visual interactiva"""
    print("🎨" + "="*60 + "🎨")
    print("🐜 ALGORITMO ACO - VISUALIZACIÓN INTERACTIVA COMPLETA")
    print("🎨" + "="*60 + "🎨")
    
    # Crear ciudades para la visualización
    ciudades = crear_ciudades_visuales()
    
    print(f"\n🏙️ Ciudades creadas: {len(ciudades)}")
    for i, ciudad in enumerate(ciudades):
        print(f"   Ciudad {i}: ({ciudad.x}, {ciudad.y})")
    
    # Crear sistema ACO visual
    aco_visual = ACOVisualInteractivo(ciudades)
    
    print(f"\n🐜 Sistema ACO configurado:")
    print(f"   Hormigas: {aco_visual.num_hormigas}")
    print(f"   Parámetros iniciales: α={aco_visual.alpha}, β={aco_visual.beta}, ρ={aco_visual.rho}")
    
    print(f"\n🎬 Iniciando visualización...")
    print(f"   💡 Tip: Usa los controles para experimentar con diferentes parámetros")
    print(f"   💡 Tip: Observa cómo cambian las feromonas y la convergencia")
    
    # Ejecutar visualización
    aco_visual.ejecutar_visualizacion()

if __name__ == "__main__":
    demo_visual_interactivo()
