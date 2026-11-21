import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from grafo import cargar_grafo, obtener_componente_principal
from trafico import aplicar_trafico

G = cargar_grafo()
G = obtener_componente_principal(G)

print("\n=== COMPARACIÓN DE ESCENARIOS ===")

escenarios = [
    "valle",
    "punta_manana",
    "punta_tarde"
]

for escenario in escenarios:

    G_test = aplicar_trafico(G, escenario)

    costos = [
        datos["costo"]
        for datos in G_test.todas_las_aristas()
    ]

    factores = [
        datos["factor_trafico"]
        for datos in G_test.todas_las_aristas()
    ]

    print(f"\nEscenario: {escenario}")
    print(f"Aristas procesadas: {len(costos)}")
    print(f"Factor mínimo: {min(factores):.2f}")
    print(f"Factor máximo: {max(factores):.2f}")
    print(f"Costo total de aristas: {sum(costos):.2f}")