"""
VERSIÓN VISUAL SIMPLIFICADA: Algoritmo de Colonia de Hormigas

Versión más estable y funcional con interfaz clara y sin sobreposiciones.
- Animación clara de hormigas
- Controles fáciles de usar
- Visualización limpia
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider, Button
import random
from dataclasses import dataclass
from typing import List, Tuple, Optional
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
class HormigaSimple:
    """Hormiga simplificada para visualización"""
    id: int
    posicion_actual: int
    ruta_actual: List[int]
    distancia_actual: float
    activa: bool = True
    ciudades_visitadas: set = None
    
    def __post_init__(self):
        if self.ciudades_visitadas is None:
            self.ciudades_visitadas = set()

class ACOVisualSimple:
    def __init__(self, ciudades: List[Ciudad]):
        """Inicializa el sistema ACO visual simplificado"""
        self.ciudades = ciudades
        self.num_ciudades = len(ciudades)
        
        # Parámetros del algoritmo
        self.num_hormigas = 12
        self.alpha = 1.0
        self.beta = 2.0
        self.rho = 0.1
        self.q = 100.0
        
        # Estado del algoritmo
        self.iteracion_actual = 0
        self.ejecutando = False
        self.pausado = False
        self.velocidad_animacion = 200  # ms entre frames
        
        # Matrices del algoritmo
        self.distancias = self._calcular_matriz_distancias()
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades)) * 0.1
        self.heuristica = 1.0 / (self.distancias + np.eye(self.num_ciudades))
        
        # Mejor solución
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.historial_distancias = deque(maxlen=50)
        
        # Hormigas
        self.hormigas = []
        self._crear_hormigas()
        
        # Configuración visual
        self.fig = None
        self.animation = None
    
    def _calcular_matriz_distancias(self) -> np.ndarray:
        """Calcula la matriz de distancias entre ciudades"""
        matriz = np.zeros((self.num_ciudades, self.num_ciudades))
        for i in range(self.num_ciudades):
            for j in range(self.num_ciudades):
                if i != j:
                    matriz[i][j] = self.ciudades[i].distancia_a(self.ciudades[j])
        return matriz
    
    def _crear_hormigas(self):
        """Crea las hormigas para una nueva iteración"""
        self.hormigas = []
        for i in range(self.num_hormigas):
            ciudad_inicial = random.randint(0, self.num_ciudades - 1)
            hormiga = HormigaSimple(
                id=i,
                posicion_actual=ciudad_inicial,
                ruta_actual=[ciudad_inicial],
                distancia_actual=0.0,
                ciudades_visitadas={ciudad_inicial}
            )
            self.hormigas.append(hormiga)
    
    def _seleccionar_siguiente_ciudad(self, hormiga: HormigaSimple) -> Optional[int]:
        """Selecciona la siguiente ciudad para una hormiga"""
        ciudad_actual = hormiga.posicion_actual
        ciudades_disponibles = set(range(self.num_ciudades)) - hormiga.ciudades_visitadas
        
        if not ciudades_disponibles:
            return None
        
        probabilidades = []
        ciudades_lista = list(ciudades_disponibles)
        
        for ciudad in ciudades_lista:
            feromona = self.feromonas[ciudad_actual][ciudad] ** self.alpha
            heuristica_valor = self.heuristica[ciudad_actual][ciudad] ** self.beta
            probabilidad = feromona * heuristica_valor
            probabilidades.append(probabilidad)
        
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
    
    def _mover_hormiga(self, hormiga: HormigaSimple) -> bool:
        """Mueve una hormiga. Retorna True si completó el tour"""
        siguiente_ciudad = self._seleccionar_siguiente_ciudad(hormiga)
        
        if siguiente_ciudad is None:
            # Tour completo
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
        """Actualiza las feromonas"""
        # Evaporación
        self.feromonas *= (1 - self.rho)
        
        # Depósito de feromonas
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
                    self.mejor_ruta = hormiga.ruta_actual[:-1].copy()
    
    def _reiniciar_hormigas(self):
        """Reinicia hormigas para nueva iteración"""
        for hormiga in self.hormigas:
            ciudad_inicial = random.randint(0, self.num_ciudades - 1)
            hormiga.posicion_actual = ciudad_inicial
            hormiga.ruta_actual = [ciudad_inicial]
            hormiga.distancia_actual = 0.0
            hormiga.activa = True
            hormiga.ciudades_visitadas = {ciudad_inicial}
    
    def configurar_visualizacion(self):
        """Configura la visualización simple y funcional"""
        # Crear figura con layout simple
        self.fig, ((self.ax_main, self.ax_feromonas), (self.ax_convergencia, self.ax_info)) = plt.subplots(
            2, 2, figsize=(14, 10)
        )
        
        # Ajustar espaciado
        plt.subplots_adjust(bottom=0.2, top=0.95, left=0.08, right=0.95, hspace=0.3, wspace=0.3)
        
        # Configurar axis principal
        self._configurar_mapa_principal()
        
        # Configurar mapa de feromonas
        self._configurar_mapa_feromonas()
        
        # Configurar gráfico de convergencia
        self._configurar_convergencia()
        
        # Configurar panel de información
        self._configurar_info()
        
        # Configurar controles
        self._configurar_controles()
    
    def _configurar_mapa_principal(self):
        """Configura el mapa principal"""
        ax = self.ax_main
        ax.set_title('🐜 Algoritmo de Colonia de Hormigas - TSP Visual', fontsize=12, fontweight='bold')
        
        # Dibujar ciudades
        x_coords = [ciudad.x for ciudad in self.ciudades]
        y_coords = [ciudad.y for ciudad in self.ciudades]
        
        ax.scatter(x_coords, y_coords, c='red', s=120, zorder=5, 
                  marker='s', edgecolors='black', linewidth=2, label='Ciudades')
        
        # Etiquetar ciudades
        for i, ciudad in enumerate(self.ciudades):
            ax.annotate(f'{i}', (ciudad.x, ciudad.y), 
                       ha='center', va='center', fontweight='bold', 
                       color='white', fontsize=9)
        
        # Configurar límites
        margin = 8
        ax.set_xlim(min(x_coords) - margin, max(x_coords) + margin)
        ax.set_ylim(min(y_coords) - margin, max(y_coords) + margin)
        ax.set_xlabel('Coordenada X')
        ax.set_ylabel('Coordenada Y')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Elementos para animación
        self.hormigas_scatter = None
        self.rutas_lines = []
        self.mejor_ruta_line = None
        
        # Texto de información
        self.texto_info = ax.text(0.02, 0.98, '', transform=ax.transAxes,
                                verticalalignment='top', fontsize=9,
                                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))
    
    def _configurar_mapa_feromonas(self):
        """Configura el mapa de feromonas"""
        ax = self.ax_feromonas
        ax.set_title('🧪 Feromonas', fontsize=12, fontweight='bold')
        
        self.mapa_feromonas = ax.imshow(self.feromonas, cmap='Reds', alpha=0.8)
        
        # Barra de color
        cbar = plt.colorbar(self.mapa_feromonas, ax=ax, shrink=0.6)
        cbar.set_label('Concentración', fontsize=9)
        
        ax.set_xlabel('Ciudad Destino')
        ax.set_ylabel('Ciudad Origen')
        ax.set_xticks(range(self.num_ciudades))
        ax.set_yticks(range(self.num_ciudades))
    
    def _configurar_convergencia(self):
        """Configura el gráfico de convergencia"""
        ax = self.ax_convergencia
        ax.set_title('📈 Convergencia', fontsize=12, fontweight='bold')
        ax.set_xlabel('Iteración')
        ax.set_ylabel('Mejor Distancia')
        ax.grid(True, alpha=0.3)
        
        self.linea_convergencia, = ax.plot([], [], 'b-', linewidth=2, label='Mejor Distancia')
        ax.legend()
    
    def _configurar_info(self):
        """Configura el panel de información"""
        ax = self.ax_info
        ax.set_title('📊 Información', fontsize=12, fontweight='bold')
        ax.axis('off')
        
        self.texto_estadisticas = ax.text(0.05, 0.95, '', transform=ax.transAxes,
                                        verticalalignment='top', fontsize=10,
                                        bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.8))
    
    def _configurar_controles(self):
        """Configura controles simplificados"""
        # Posiciones para controles
        y_slider = 0.12
        y_button = 0.05
        
        # Sliders
        ax_alpha = plt.axes([0.1, y_slider, 0.15, 0.02])
        ax_beta = plt.axes([0.3, y_slider, 0.15, 0.02])
        ax_rho = plt.axes([0.5, y_slider, 0.15, 0.02])
        ax_vel = plt.axes([0.7, y_slider, 0.15, 0.02])
        
        self.slider_alpha = Slider(ax_alpha, 'α', 0.1, 3.0, valinit=self.alpha, valfmt='%.1f')
        self.slider_beta = Slider(ax_beta, 'β', 0.1, 5.0, valinit=self.beta, valfmt='%.1f')
        self.slider_rho = Slider(ax_rho, 'ρ', 0.01, 0.3, valinit=self.rho, valfmt='%.2f')
        self.slider_vel = Slider(ax_vel, 'Vel', 100, 500, valinit=self.velocidad_animacion, valfmt='%d')
        
        # Botones
        ax_play = plt.axes([0.1, y_button, 0.08, 0.03])
        ax_pause = plt.axes([0.2, y_button, 0.08, 0.03])
        ax_reset = plt.axes([0.3, y_button, 0.08, 0.03])
        ax_step = plt.axes([0.4, y_button, 0.08, 0.03])
        
        self.btn_play = Button(ax_play, '▶ Play')
        self.btn_pause = Button(ax_pause, '⏸ Pause')
        self.btn_reset = Button(ax_reset, '🔄 Reset')
        self.btn_step = Button(ax_step, '👣 Step')
        
        # Conectar eventos
        self.slider_alpha.on_changed(lambda val: setattr(self, 'alpha', val))
        self.slider_beta.on_changed(lambda val: setattr(self, 'beta', val))
        self.slider_rho.on_changed(lambda val: setattr(self, 'rho', val))
        self.slider_vel.on_changed(self._cambiar_velocidad)
        
        self.btn_play.on_clicked(self._iniciar)
        self.btn_pause.on_clicked(self._pausar)
        self.btn_reset.on_clicked(self._reiniciar)
        self.btn_step.on_clicked(self._paso)
    
    def _cambiar_velocidad(self, val):
        self.velocidad_animacion = int(val)
        if self.animation:
            self.animation.event_source.interval = self.velocidad_animacion
    
    def _iniciar(self, event):
        if not self.ejecutando:
            self.ejecutando = True
            self.pausado = False
            self.animation = animation.FuncAnimation(
                self.fig, self._actualizar_frame, 
                interval=self.velocidad_animacion, 
                blit=False, repeat=True
            )
    
    def _pausar(self, event):
        self.pausado = not self.pausado
    
    def _reiniciar(self, event):
        self.ejecutando = False
        self.pausado = False
        if self.animation:
            self.animation.event_source.stop()
        
        # Reiniciar estado
        self.iteracion_actual = 0
        self.mejor_ruta = None
        self.mejor_distancia = float('inf')
        self.feromonas = np.ones((self.num_ciudades, self.num_ciudades)) * 0.1
        self.historial_distancias.clear()
        self._reiniciar_hormigas()
        self._limpiar_visual()
    
    def _paso(self, event):
        if not self.ejecutando:
            self._actualizar_frame(0)
    
    def _actualizar_frame(self, frame):
        """Actualiza un frame de la animación"""
        if self.pausado:
            return []
        
        hormigas_activas = sum(1 for h in self.hormigas if h.activa)
        
        if hormigas_activas > 0:
            # Mover hormigas
            for hormiga in self.hormigas:
                if hormiga.activa:
                    self._mover_hormiga(hormiga)
        else:
            # Nueva iteración
            self._actualizar_feromonas()
            self.historial_distancias.append(self.mejor_distancia)
            self.iteracion_actual += 1
            self._reiniciar_hormigas()
        
        # Actualizar visualización
        self._actualizar_visual()
        return []
    
    def _actualizar_visual(self):
        """Actualiza todos los elementos visuales"""
        # Limpiar elementos anteriores
        if self.hormigas_scatter:
            self.hormigas_scatter.remove()
        for line in self.rutas_lines:
            line.remove()
        self.rutas_lines = []
        
        # Dibujar hormigas activas
        hormigas_activas = [h for h in self.hormigas if h.activa]
        if hormigas_activas:
            x_hormigas = [self.ciudades[h.posicion_actual].x for h in hormigas_activas]
            y_hormigas = [self.ciudades[h.posicion_actual].y for h in hormigas_activas]
            
            self.hormigas_scatter = self.ax_main.scatter(
                x_hormigas, y_hormigas, c='blue', s=30, zorder=10, 
                marker='o', alpha=0.7, label='Hormigas'
            )
            
            # Dibujar rutas parciales
            for hormiga in hormigas_activas:
                if len(hormiga.ruta_actual) > 1:
                    ruta_x = [self.ciudades[i].x for i in hormiga.ruta_actual]
                    ruta_y = [self.ciudades[i].y for i in hormiga.ruta_actual]
                    line, = self.ax_main.plot(ruta_x, ruta_y, 'b-', alpha=0.3, linewidth=1)
                    self.rutas_lines.append(line)
        
        # Dibujar mejor ruta
        if self.mejor_ruta and len(self.mejor_ruta) > 1:
            if self.mejor_ruta_line:
                self.mejor_ruta_line.remove()
            
            ruta_x = [self.ciudades[i].x for i in self.mejor_ruta] + [self.ciudades[self.mejor_ruta[0]].x]
            ruta_y = [self.ciudades[i].y for i in self.mejor_ruta] + [self.ciudades[self.mejor_ruta[0]].y]
            
            self.mejor_ruta_line, = self.ax_main.plot(
                ruta_x, ruta_y, 'red', linewidth=3, alpha=0.8, 
                label=f'Mejor: {self.mejor_distancia:.1f}'
            )
        
        # Actualizar información
        hormigas_activas_num = sum(1 for h in self.hormigas if h.activa)
        info_text = f"""Iteración: {self.iteracion_actual}
Hormigas activas: {hormigas_activas_num}
Mejor distancia: {self.mejor_distancia:.2f}

Parámetros:
α: {self.alpha:.2f}  β: {self.beta:.2f}  ρ: {self.rho:.3f}"""
        
        self.texto_info.set_text(info_text)
        
        # Actualizar mapa de feromonas
        self.mapa_feromonas.set_data(self.feromonas)
        if self.feromonas.max() > 0:
            self.mapa_feromonas.set_clim(vmin=0, vmax=self.feromonas.max())
        
        # Actualizar gráfico de convergencia
        if len(self.historial_distancias) > 1:
            x_data = list(range(len(self.historial_distancias)))
            self.linea_convergencia.set_data(x_data, list(self.historial_distancias))
            self.ax_convergencia.relim()
            self.ax_convergencia.autoscale_view()
        
        # Actualizar estadísticas
        rutas_completas = sum(1 for h in self.hormigas if not h.activa)
        distancias_actuales = [h.distancia_actual for h in self.hormigas if not h.activa]
        dist_promedio = np.mean(distancias_actuales) if distancias_actuales else 0
        
        stats_text = f"""Estado del Sistema:
Iteración: {self.iteracion_actual}
Hormigas activas: {hormigas_activas_num}
Rutas completadas: {rutas_completas}

Estadísticas:
Mejor distancia: {self.mejor_distancia:.2f}
Distancia promedio: {dist_promedio:.2f}

Parámetros ACO:
Alpha (α): {self.alpha:.2f}
Beta (β): {self.beta:.2f}
Rho (ρ): {self.rho:.3f}
Velocidad: {self.velocidad_animacion} ms"""
        
        self.texto_estadisticas.set_text(stats_text)
    
    def _limpiar_visual(self):
        """Limpia elementos visuales"""
        if self.hormigas_scatter:
            self.hormigas_scatter.remove()
            self.hormigas_scatter = None
        
        for line in self.rutas_lines:
            line.remove()
        self.rutas_lines = []
        
        if self.mejor_ruta_line:
            self.mejor_ruta_line.remove()
            self.mejor_ruta_line = None
        
        self.linea_convergencia.set_data([], [])
        self._actualizar_visual()
    
    def ejecutar(self):
        """Ejecuta la visualización"""
        print("🎬 Iniciando visualización simplificada del algoritmo ACO...")
        print("🎮 Controles:")
        print("   ▶ Play: Iniciar animación")
        print("   ⏸ Pause: Pausar/reanudar")
        print("   🔄 Reset: Reiniciar algoritmo")
        print("   👣 Step: Paso manual")
        print("   Sliders: Ajustar parámetros α, β, ρ, velocidad")
        
        self.configurar_visualizacion()
        plt.show()

def crear_ciudades_demo() -> List[Ciudad]:
    """Crea ciudades para la demostración"""
    ciudades = [
        Ciudad(0, 20, 80),
        Ciudad(1, 80, 80),
        Ciudad(2, 90, 60),
        Ciudad(3, 85, 20),
        Ciudad(4, 50, 10),
        Ciudad(5, 15, 30),
        Ciudad(6, 10, 60),
        Ciudad(7, 45, 50),
        Ciudad(8, 60, 70)
    ]
    return ciudades

def demo_visual_simple():
    """Ejecuta la demostración visual simplificada"""
    print("🎨" + "="*50 + "🎨")
    print("🐜 ACO VISUAL - VERSIÓN SIMPLIFICADA")
    print("🎨" + "="*50 + "🎨")
    
    ciudades = crear_ciudades_demo()
    print(f"\n🏙️ Ciudades: {len(ciudades)}")
    
    aco = ACOVisualSimple(ciudades)
    print(f"🐜 Hormigas: {aco.num_hormigas}")
    print(f"⚙️ Parámetros: α={aco.alpha}, β={aco.beta}, ρ={aco.rho}")
    
    aco.ejecutar()

if __name__ == "__main__":
    demo_visual_simple()
