
import time

from grafo import cargar_grafo, obtener_componente_principal
from trafico import aplicar_trafico

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs
from algoritmos.dijkstra import dijkstra
from algoritmos.astar import astar


def calcular_metricas(G, ruta):

    if ruta is None:
        return None, None

    distancia = 0.0
    costo = 0.0

    for u, v in zip(ruta[:-1], ruta[1:]):

        aristas = G.get_edge_data(u, v)

        datos = min(
            aristas.values(),
            key=lambda x: x["costo"]
        )

        distancia += datos["length"]
        costo += datos["costo"]

    return distancia, costo


# Cargar red vial
G = cargar_grafo()
G = obtener_componente_principal(G)

# Escenario de tráfico
G = aplicar_trafico(G, "punta_manana")

# Mantener los mismos nodos de las pruebas anteriores
origen = 108009619
destino = 14015639177

print("\n=== NODOS SELECCIONADOS ===")
print("Origen:", origen)
print("Destino:", destino)

algoritmos = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra": dijkstra,
    "A*": astar
}

resultados = {}

for nombre, algoritmo in algoritmos.items():

    inicio = time.perf_counter()

    ruta, explorados = algoritmo(
        G,
        origen,
        destino
    )

    tiempo = time.perf_counter() - inicio

    distancia, costo = calcular_metricas(G, ruta)

    resultados[nombre] = {
        "ruta": ruta,
        "explorados": explorados,
        "tiempo": tiempo,
        "distancia": distancia,
        "costo": costo
    }

    print(f"\n=== {nombre} ===")
    print("Ruta encontrada:", ruta is not None)
    print("Tiempo:", round(tiempo, 6), "segundos")
    print("Nodos explorados:", explorados)

    if ruta is not None:
        print("Nodos en la ruta:", len(ruta))
        print("Distancia:", round(distancia, 2), "metros")
        print("Costo:", round(costo, 2))


# Validar que Dijkstra y A* obtienen el mismo costo óptimo
costo_dijkstra = resultados["Dijkstra"]["costo"]
costo_astar = resultados["A*"]["costo"]

if costo_dijkstra is not None and costo_astar is not None:

    diferencia = abs(costo_dijkstra - costo_astar)

    print("\n=== VALIDACIÓN DE OPTIMALIDAD ===")
    print("Diferencia de costos:", round(diferencia, 8))

    assert diferencia < 1e-6, (
        "Dijkstra y A* obtuvieron costos diferentes"
    )

    print("PASS: Dijkstra y A* coinciden en costo.")
