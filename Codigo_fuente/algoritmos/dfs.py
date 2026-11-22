def dfs(G, origen, destino):

    pila = [(origen, None)]

    visitados = set()
    padres = {}

    nodos_explorados = 0

    while pila:

        actual, padre = pila.pop()

        if actual in visitados:
            continue

        visitados.add(actual)
        padres[actual] = padre
        nodos_explorados += 1

        if actual == destino:
            break

        for vecino in G.sucesores(actual):

            if vecino not in visitados:
                pila.append((vecino, actual))

    if destino not in visitados:
        return None, nodos_explorados

    ruta = []
    actual = destino

    while actual is not None:
        ruta.append(actual)
        actual = padres[actual]

    ruta.reverse()

    return ruta, nodos_explorados
