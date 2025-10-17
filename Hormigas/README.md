# 🐜 Algoritmo de Optimización por Colonia de Hormigas (ACO)

Este repositorio contiene dos implementaciones completas del algoritmo de optimización por colonia de hormigas para diferentes problemas de optimización.

## 📋 Contenido

- **`ejemplo_basico_tsp.py`** - Implementación básica para el Problema del Vendedor Viajero (TSP)
- **`ejemplo_avanzado_pathfinding.py`** - Implementación avanzada para búsqueda de caminos con obstáculos
- **`requirements.txt`** - Dependencias necesarias

## 🧠 ¿Qué es el Algoritmo de Colonia de Hormigas?

El algoritmo de optimización por colonia de hormigas (ACO, por sus siglas en inglés) es una técnica de optimización inspirada en el comportamiento de las hormigas reales al buscar comida. 

### Conceptos Fundamentales:

1. **Feromonas (τ)**: Sustancias químicas que las hormigas depositan en su camino
2. **Heurística (η)**: Información adicional sobre la calidad de una decisión
3. **Evaporación (ρ)**: Las feromonas se evaporan con el tiempo
4. **Refuerzo**: Las mejores soluciones reciben más feromonas

### Fórmula Principal:

La probabilidad de que una hormiga vaya del nodo i al nodo j está dada por:

```
P_ij = (τ_ij^α × η_ij^β) / Σ(τ_ik^α × η_ik^β)
```

Donde:
- **α (alpha)**: Influencia de las feromonas
- **β (beta)**: Influencia de la información heurística
- **τ_ij**: Nivel de feromonas en el arco (i,j)
- **η_ij**: Información heurística del arco (i,j)

## 📖 Ejemplo Básico: Problema del Vendedor Viajero (TSP)

### Descripción
El TSP es un problema clásico donde un vendedor debe visitar todas las ciudades exactamente una vez y regresar al punto de partida, minimizando la distancia total.

### Características de la Implementación:
- **Grid de ciudades**: Ciudades distribuidas aleatoriamente
- **Matriz de distancias**: Distancias euclidianas entre ciudades
- **Visualización**: Gráfico de la mejor ruta y convergencia del algoritmo
- **Configuración flexible**: Parámetros ajustables

### Cómo Ejecutar:
```bash
python ejemplo_basico_tsp.py
```

### Parámetros Importantes:
```python
ColoniaDeHormigas(
    ciudades=ciudades,
    num_hormigas=15,     # Número de hormigas en la colonia
    alpha=1.0,           # Influencia de feromonas (α)
    beta=2.0,            # Influencia de distancia (β)
    rho=0.1,             # Factor de evaporación (ρ)
    q=100.0,             # Constante de depósito
    max_iteraciones=50   # Número de iteraciones
)
```

### Salida Esperada:
- Visualización de las ciudades y la mejor ruta encontrada
- Gráfico de convergencia del algoritmo
- Estadísticas de rendimiento

## 🗺️ Ejemplo Avanzado: Búsqueda de Caminos con Obstáculos

### Descripción
Este ejemplo resuelve el problema de encontrar el camino más corto entre dos puntos en un grid con obstáculos, útil para robótica, videojuegos y navegación.

### Características de la Implementación:
- **Grid discreto**: Mundo 2D con obstáculos
- **8-conectividad**: Las hormigas pueden moverse en 8 direcciones
- **Laberinto configurable**: Obstáculos personalizables
- **Visualización avanzada**: Múltiples gráficos y mapas de feromonas
- **Comparación de configuraciones**: Análisis de diferentes parámetros

### Cómo Ejecutar:
```bash
python ejemplo_avanzado_pathfinding.py
```

### Características Avanzadas:
- **Mapa de feromonas**: Visualización de la concentración de feromonas
- **Análisis de convergencia**: Seguimiento del progreso del algoritmo
- **Estadísticas del camino**: Métricas detalladas del mejor camino
- **Comparación automática**: Evaluación de diferentes configuraciones

### Configuraciones de Ejemplo:
```python
configuraciones = [
    {"nombre": "Conservador", "alpha": 0.5, "beta": 2.0, "rho": 0.05},
    {"nombre": "Balanceado", "alpha": 1.0, "beta": 3.0, "rho": 0.1},
    {"nombre": "Explorativo", "alpha": 2.0, "beta": 1.0, "rho": 0.15},
    {"nombre": "Heurístico", "alpha": 0.5, "beta": 5.0, "rho": 0.08}
]
```

## ⚙️ Instalación y Configuración

### Requisitos del Sistema:
- Python 3.7 o superior
- Bibliotecas especificadas en `requirements.txt`

### Instalación:
```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar ejemplos
python ejemplo_basico_tsp.py
python ejemplo_avanzado_pathfinding.py
```

## 🎛️ Guía de Parámetros

### Parámetros Principales:

| Parámetro | Símbolo | Rango Típico | Descripción |
|-----------|---------|--------------|-------------|
| **Alpha (α)** | α | 0.5 - 2.0 | Influencia de las feromonas. Mayor valor = más explotación |
| **Beta (β)** | β | 1.0 - 5.0 | Influencia de la heurística. Mayor valor = más información local |
| **Rho (ρ)** | ρ | 0.01 - 0.3 | Factor de evaporación. Mayor valor = menos memoria |
| **Q** | Q | 1 - 1000 | Constante de depósito de feromonas |

### Efectos de los Parámetros:

- **α alto**: Las hormigas siguen más los rastros de feromonas (explotación)
- **β alto**: Las hormigas prefieren información heurística local (greedy)
- **ρ alto**: Las feromonas se evaporan más rápido (menos memoria)
- **Más hormigas**: Mayor exploración pero más tiempo de cómputo

## 📊 Interpretación de Resultados

### Indicadores de Éxito:
1. **Convergencia**: El algoritmo encuentra soluciones consistentemente mejores
2. **Diversidad**: Las hormigas exploran diferentes rutas
3. **Estabilidad**: La mejor solución no cambia drásticamente entre iteraciones

### Visualizaciones:
1. **Mapa de rutas**: Muestra la mejor solución encontrada
2. **Gráfico de convergencia**: Evolución de la mejor solución
3. **Mapa de feromonas**: Concentración de rastros químicos
4. **Estadísticas**: Métricas de rendimiento y calidad

## 🔧 Personalización y Extensiones

### Modificar el Ejemplo Básico:
```python
# Cambiar el número de ciudades
ciudades = crear_ciudades_personalizadas(num_ciudades=12)

# Ajustar parámetros
colonia = ColoniaDeHormigas(
    ciudades=ciudades,
    num_hormigas=25,    # Más hormigas para problemas grandes
    alpha=1.5,          # Mayor influencia de feromonas
    beta=1.0,           # Menor influencia heurística
    rho=0.05            # Evaporación más lenta
)
```

### Modificar el Ejemplo Avanzado:
```python
# Crear un grid más grande
mundo = GridMundo(ancho=50, alto=30)

# Agregar obstáculos personalizados
for x in range(10, 40):
    mundo.agregar_obstaculo(x, 15)

# Configurar ACO para problemas complejos
aco = ACOBuscadorCaminos(
    mundo=mundo,
    num_hormigas=40,    # Más hormigas para grids grandes
    alpha=0.8,
    beta=4.0,           # Mayor peso a la heurística
    rho=0.03            # Evaporación muy lenta
)
```

## 🚀 Casos de Uso Prácticos

### 1. **Robótica Móvil**
- Navegación de robots en entornos con obstáculos
- Planificación de rutas para vehículos autónomos
- Optimización de trayectorias para drones

### 2. **Logística y Transporte**
- Optimización de rutas de entrega
- Planificación de rutas de transporte público
- Distribución de recursos

### 3. **Telecomunicaciones**
- Enrutamiento en redes de comunicación
- Optimización de topologías de red
- Balanceo de carga en servidores

### 4. **Videojuegos**
- Pathfinding para NPCs
- Navegación de personajes en mundos 3D
- Optimización de rutas en juegos de estrategia

## 📚 Referencias y Lecturas Adicionales

1. **Dorigo, M., & Stützle, T.** (2004). *Ant Colony Optimization*. MIT Press.
2. **Dorigo, M., Maniezzo, V., & Colorni, A.** (1996). *Ant system: optimization by a colony of cooperating agents*. IEEE Transactions on Systems, Man, and Cybernetics.
3. **Stützle, T., & Hoos, H. H.** (2000). *MAX–MIN ant system*. Future Generation Computer Systems.

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Puedes:
- Reportar bugs o problemas
- Sugerir mejoras o nuevas características
- Agregar nuevos ejemplos o casos de uso
- Mejorar la documentación

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo `LICENSE` para más detalles.

---

**¿Preguntas?** Abre un issue en el repositorio o revisa la documentación en línea.

**¡Que disfrutes explorando el fascinante mundo de la optimización por colonia de hormigas! 🐜✨**
