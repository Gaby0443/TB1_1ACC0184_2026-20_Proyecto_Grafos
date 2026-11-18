
from pathlib import Path
import osmnx as ox
import networkx as nx

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_GRAFO = BASE_DIR / "Dataset" / "grafo_lima.graphml"


def cargar_grafo():
    G = ox.load_graphml(RUTA_GRAFO)

    print("Grafo original cargado")
    print("Nodos:", G.number_of_nodes())
    print("Aristas:", G.number_of_edges())

    return G


def obtener_componente_principal(G):
    componentes = list(nx.strongly_connected_components(G))

    principal = max(componentes, key=len)
    G_principal = G.subgraph(principal).copy()

    print("\nComponente fuertemente conexa principal")
    print("Nodos:", G_principal.number_of_nodes())
    print("Aristas:", G_principal.number_of_edges())

    return G_principal


if __name__ == "__main__":
    G = cargar_grafo()
    G_principal = obtener_componente_principal(G)
