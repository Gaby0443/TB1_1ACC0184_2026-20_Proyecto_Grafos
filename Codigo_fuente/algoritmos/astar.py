import heapq

from grafo import haversine


def heuristica(G, actual, destino):
    """Distancia geográfica directa en metros."""

    nodo_actual = G.nodos[actual]
    nodo_destino = G.nodos[destino]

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

        for vecino in G.sucesores(actual):

            peso = min(
                datos["costo"]
                for datos in G.aristas(actual, vecino)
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