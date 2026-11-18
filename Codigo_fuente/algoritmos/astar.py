import heapq
import math

RADIO_TIERRA = 6371000

def haversine(lat1, lon1, lat2, lon2):
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * RADIO_TIERRA * math.asin(
        min(1.0, math.sqrt(a))
    )


def heuristica(G, actual, destino):
    """Distancia geográfica directa en metros."""

    nodo_actual = G.nodes[actual]
    nodo_destino = G.nodes[destino]

    return haversine(
        nodo_actual["y"],
        nodo_actual["x"],
        nodo_destino["y"],
        nodo_destino["x"]
    )


def astar(G, origen, destino):

    cola = [
        (heuristica(G, origen, destino), 0.0, origen)
    ]

    distancias = {origen: 0.0}
    padres = {origen: None}
    cerrados = set()

    nodos_explorados = 0

    while cola:

        _, costo_actual, actual = heapq.heappop(
            cola
        )

        if costo_actual > distancias.get(
            actual, float("inf")
        ):
            continue

        if actual in cerrados:
            continue

        cerrados.add(actual)
        nodos_explorados += 1

        if actual == destino:
            break

        for vecino in G.successors(actual):

            aristas = G.get_edge_data(
                actual, vecino
            )

            peso = min(
                datos["costo"]
                for datos in aristas.values()
            )

            nuevo_costo = costo_actual + peso

            if nuevo_costo < distancias.get(
                vecino, float("inf")
            ):

                distancias[vecino] = nuevo_costo
                padres[vecino] = actual

                cerrados.discard(vecino)

                f_vecino = (
                    nuevo_costo
                    + heuristica(G, vecino, destino)
                )

                heapq.heappush(
                    cola,
                    (f_vecino, nuevo_costo, vecino)
                )

    if destino not in cerrados:
        return None, nodos_explorados

    ruta = []
    actual = destino

    while actual is not None:
        ruta.append(actual)
        actual = padres[actual]

    ruta.reverse()

    return ruta, nodos_explorados
