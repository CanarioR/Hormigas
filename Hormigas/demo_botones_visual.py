"""
DEMOSTRACIÓN VISUAL DE BOTONES
Este script abre una ventana con botones visibles para confirmar que funcionan.
"""

import matplotlib
# Asegurar backend GUI
try:
    matplotlib.use('TkAgg')
except:
    pass

import matplotlib.pyplot as plt
from matplotlib.widgets import Button, Slider
import numpy as np

print("🎨" + "="*60 + "🎨")
print("🎮 DEMOSTRACIÓN DE BOTONES EN MATPLOTLIB")
print("🎨" + "="*60 + "🎨")
print()
print("Esta ventana muestra botones y sliders de Matplotlib.")
print("Si ves los botones, significa que las visualizaciones")
print("de ACO y Pathfinding también mostrarán sus controles.")
print()
print("🎮 CONTROLES:")
print("   ▶ Play - Inicia animación")
print("   ⏸ Pause - Pausa animación")
print("   🔄 Reset - Reinicia")
print("   ✏️ Edit - Modo edición")
print()
print("Cierra la ventana cuando termines de verificar.")
print("="*60)

# Crear figura
fig = plt.figure(figsize=(12, 8))
fig.suptitle('🎮 Prueba de Botones y Sliders - ACO/Pathfinding', 
            fontsize=14, fontweight='bold')

# Área principal
ax_main = plt.subplot2grid((3, 3), (0, 0), colspan=3, rowspan=2)
ax_main.set_title('Área de Visualización (aquí aparecerían las hormigas)')

# Dibujar algo simple
x = np.linspace(0, 10, 100)
y = np.sin(x)
line, = ax_main.plot(x, y, 'b-', linewidth=2, label='Ejemplo de animación')
ax_main.set_xlabel('X')
ax_main.set_ylabel('Y')
ax_main.grid(True, alpha=0.3)
ax_main.legend()

# Estado
estado = {
    'ejecutando': False,
    'pausado': False,
    'modo_edicion': False,
    'velocidad': 100,
    'alpha': 1.0,
    'beta': 2.0
}

# Texto de estado
texto_estado = ax_main.text(0.02, 0.98, '', transform=ax_main.transAxes,
                           verticalalignment='top', fontsize=10,
                           bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))

def actualizar_texto_estado():
    info = f"""Estado: {'▶️ EJECUTANDO' if estado['ejecutando'] else '⏸️ DETENIDO'}
{'⏸️ PAUSADO' if estado['pausado'] else ''}
{'✏️ MODO EDICIÓN' if estado['modo_edicion'] else ''}

Parámetros:
  Velocidad: {estado['velocidad']} ms
  Alpha: {estado['alpha']:.2f}
  Beta: {estado['beta']:.2f}"""
    texto_estado.set_text(info)
    fig.canvas.draw_idle()

# Callbacks de botones
def on_play(event):
    estado['ejecutando'] = True
    estado['pausado'] = False
    print("▶️ Play presionado - Iniciando simulación")
    actualizar_texto_estado()

def on_pause(event):
    estado['pausado'] = not estado['pausado']
    print(f"⏸️ Pause presionado - {'Pausado' if estado['pausado'] else 'Reanudado'}")
    actualizar_texto_estado()

def on_reset(event):
    estado['ejecutando'] = False
    estado['pausado'] = False
    estado['modo_edicion'] = False
    print("🔄 Reset presionado - Reiniciando")
    actualizar_texto_estado()

def on_edit(event):
    estado['modo_edicion'] = not estado['modo_edicion']
    print(f"✏️ Edit presionado - Modo edición: {'ON' if estado['modo_edicion'] else 'OFF'}")
    actualizar_texto_estado()

def on_velocidad(val):
    estado['velocidad'] = int(val)
    actualizar_texto_estado()

def on_alpha(val):
    estado['alpha'] = val
    actualizar_texto_estado()

def on_beta(val):
    estado['beta'] = val
    actualizar_texto_estado()

# Crear botones
print("\n🔧 Creando botones...")
ax_play = plt.axes([0.15, 0.05, 0.1, 0.04])
ax_pause = plt.axes([0.27, 0.05, 0.1, 0.04])
ax_reset = plt.axes([0.39, 0.05, 0.1, 0.04])
ax_edit = plt.axes([0.51, 0.05, 0.1, 0.04])

btn_play = Button(ax_play, '▶️ Play', color='lightgreen', hovercolor='green')
btn_pause = Button(ax_pause, '⏸️ Pause', color='lightyellow', hovercolor='yellow')
btn_reset = Button(ax_reset, '🔄 Reset', color='lightcoral', hovercolor='red')
btn_edit = Button(ax_edit, '✏️ Edit', color='lightblue', hovercolor='blue')

btn_play.on_clicked(on_play)
btn_pause.on_clicked(on_pause)
btn_reset.on_clicked(on_reset)
btn_edit.on_clicked(on_edit)

print("   ✅ 4 botones creados: Play, Pause, Reset, Edit")

# Crear sliders
print("🔧 Creando sliders...")
ax_vel = plt.axes([0.15, 0.15, 0.3, 0.02])
ax_alpha = plt.axes([0.15, 0.12, 0.3, 0.02])
ax_beta = plt.axes([0.15, 0.09, 0.3, 0.02])

slider_vel = Slider(ax_vel, 'Velocidad', 50, 500, valinit=estado['velocidad'], valstep=10)
slider_alpha = Slider(ax_alpha, 'Alpha (α)', 0.1, 3.0, valinit=estado['alpha'], valfmt='%.1f')
slider_beta = Slider(ax_beta, 'Beta (β)', 0.1, 5.0, valinit=estado['beta'], valfmt='%.1f')

slider_vel.on_changed(on_velocidad)
slider_alpha.on_changed(on_alpha)
slider_beta.on_changed(on_beta)

print("   ✅ 3 sliders creados: Velocidad, Alpha, Beta")

# Panel de instrucciones
ax_info = plt.subplot2grid((3, 3), (2, 1), colspan=2)
ax_info.axis('off')
info_text = """
✅ SI VES ESTOS BOTONES Y SLIDERS:
   Las visualizaciones ACO y Pathfinding
   también mostrarán sus controles.

🎮 PRUEBA LOS BOTONES:
   Haz click en Play, Pause, Reset, Edit
   Mueve los sliders
   Observa cómo cambia el estado arriba

🐜 ARCHIVOS CON BOTONES:
   • aco_visual_interactivo.py
   • aco_visual_mejorado.py  (botones Tk)
   • pathfinding_visual_interactivo.py
   • aco_visual_simple.py
"""
ax_info.text(0.1, 0.9, info_text, transform=ax_info.transAxes,
            verticalalignment='top', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.8))

actualizar_texto_estado()

print("\n✅ Ventana creada. Si ves los botones, ¡todo funciona!")
print("📊 Verifica que los botones y sliders aparezcan en la ventana.")
print("🔍 Haz click en ellos para probar la interactividad.")
print("\n💡 Cierra la ventana cuando termines.")
print("="*60)

plt.tight_layout()
plt.show()

print("\n✅ Ventana cerrada.")
print("Si viste los botones, las visualizaciones ACO funcionarán igual.")
