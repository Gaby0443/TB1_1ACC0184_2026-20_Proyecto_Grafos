
import heapq


def dijkstra(G, origen, destino): 

    cola = [(0.0, origen)]
    distancias = {origen: 0.0}
    padres = {origen: None}
    visitados = set()

    nodos_explorados = 0

    while cola:

        costo_actual, actual = heapq.heappop(cola)

        if actual in visitados:
            continue

        visitados.add(actual)
        nodos_explorados += 1

        if actual == destino:
            break

        for vecino in G.successors(actual):

            aristas = G.get_edge_data(actual, vecino)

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

                heapq.heappush(
                    cola,
                    (nuevo_costo, vecino)
                )

    if destino not in visitados:
        return None, nodos_explorados

    ruta = []
    actual = destino

    while actual is not None:
        ruta.append(actual)
        actual = padres[actual]

    ruta.reverse()

    return ruta, nodos_explorados
