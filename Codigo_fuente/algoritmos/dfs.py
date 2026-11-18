
def dfs(G, origen, destino): #entruca una ruta si existe, pero no garantiza el menor numero de aristas ni el menor costo

    pila = [origen]

    visitados = {origen}
    padres = {origen: None}

    nodos_explorados = 0

    while pila:

        actual = pila.pop()
        nodos_explorados += 1

        if actual == destino:
            break

        for vecino in G.successors(actual):

            if vecino not in visitados:

                visitados.add(vecino)
                padres[vecino] = actual
                pila.append(vecino)

    if destino not in padres:
        return None, nodos_explorados

    ruta = []
    actual = destino

    while actual is not None:
        ruta.append(actual)
        actual = padres[actual]

    ruta.reverse()

    return ruta, nodos_explorados
