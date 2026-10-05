import osmnx as ox
import matplotlib.pyplot as plt
import os

# Aseguramos que la carpeta Dataset exista
os.makedirs("Dataset", exist_ok=True)

distritos = [
    "Miraflores, Lima, Peru",
    "San Isidro, Lima, Peru",
    "Surquillo, Lima, Peru",
]

print("Descargando datos de OpenStreetMap. Esto puede tomar unos minutos...")

# Grafo completo (sin nodos repetidos)
G = ox.graph_from_place(distritos, network_type="drive")
print("Nodos:", len(G.nodes), "| Aristas:", len(G.edges))

# Guardar para reutilizarlo en la carpeta Dataset
ox.save_graphml(G, "Dataset/grafo_lima.graphml")

# Figura del grafo completo
fig, ax = ox.plot_graph(G, node_size=6, node_color="red", edge_linewidth=0.6,
                        bgcolor="white", show=False, close=False)
fig.savefig("Dataset/grafo_completo.png", dpi=300, bbox_inches="tight")

# Subgrafos por distrito 
for d in distritos:
    Gd = ox.graph_from_place(d, network_type="drive")
    nombre = d.split(",")[0].replace(" ", "_").lower()
    fig, ax = ox.plot_graph(Gd, node_size=6, node_color="red", edge_linewidth=0.6,
                            bgcolor="white", show=False, close=False)
    fig.savefig(f"Dataset/grafo_{nombre}.png", dpi=300, bbox_inches="tight")
    print(d.split(",")[0], "->", len(Gd.nodes), "nodos,", len(Gd.edges), "aristas")

print("Ejecución finalizada. Archivos guardados en la carpeta 'Dataset'.")