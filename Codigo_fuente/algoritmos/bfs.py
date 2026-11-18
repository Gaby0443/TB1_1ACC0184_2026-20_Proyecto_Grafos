
from collections import deque


def bfs(G, origen, destino): #ruta con menor numero de aristas pero no necesariamente menor costo

    cola = deque([origen])

    visitados = {origen}
    padres = {origen: None}

    nodos_explorados = 0

    while cola:

        actual = cola.popleft()
        nodos_explorados += 1

        if actual == destino:
            break

        for vecino in G.successors(actual):

            if vecino not in visitados:

                visitados.add(vecino)
                padres[vecino] = actual
                cola.append(vecino)

    if destino not in padres:
        return None, nodos_explorados

    ruta = []
    actual = destino

    while actual is not None:
        ruta.append(actual)
        actual = padres[actual]

    ruta.reverse()

    return ruta, nodos_explorados
