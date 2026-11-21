import ast
import math
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_GRAFO = BASE_DIR / "Dataset" / "grafo_lima.graphml"

NS = "{http://graphml.graphdrawing.org/xmlns}"
RADIO_TIERRA = 6371000


def haversine(lat1, lon1, lat2, lon2):
    """Distancia en metros entre dos puntos (lat, lon en grados)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA * math.asin(min(1.0, math.sqrt(a)))


class Grafo:
    """
    Grafo dirigido con listas de adyacencia, sin librerías externas.

    nodos:       {id: {"y": lat, "x": lon}}
    adyacentes:  {u: {v: [arista, arista, ...]}}   (puede haber calles paralelas)
    entrantes:   {v: [u, u, ...]}                   (para buscar calles que llegan)
    arista:      {"length": m, "highway": ..., "name": ..., "geometry": [(lat, lon), ...]}
    """

    def __init__(self):
        self.nodos = {}
        self.adyacentes = {}
        self.entrantes = {}


    def agregar_nodo(self, nodo, lat, lon):
        self.nodos[nodo] = {"y": lat, "x": lon}
        self.adyacentes.setdefault(nodo, {})
        self.entrantes.setdefault(nodo, [])

    def agregar_arista(self, u, v, datos):
        self.adyacentes[u].setdefault(v, []).append(datos)
        if u not in self.entrantes[v]:
            self.entrantes[v].append(u)


    def sucesores(self, u):
        return self.adyacentes[u].keys()

    def aristas(self, u, v):
        return self.adyacentes[u][v]

    def aristas_de(self, nodo):
        """Todas las aristas que salen o llegan a un nodo."""
        salientes = [d for lista in self.adyacentes[nodo].values() for d in lista]
        entrantes = [d for u in self.entrantes[nodo] for d in self.adyacentes[u][nodo]]
        return salientes + entrantes

    def todas_las_aristas(self):
        for u in self.adyacentes:
            for lista in self.adyacentes[u].values():
                for datos in lista:
                    yield datos

    def num_nodos(self):
        return len(self.nodos)

    def num_aristas(self):
        return sum(len(l) for ady in self.adyacentes.values() for l in ady.values())

    def nodo_mas_cercano(self, lat, lon):
        """Devuelve (nodo, distancia_en_metros). Búsqueda lineal O(V)."""
        mejor, mejor_d = None, float("inf")
        for n, d in self.nodos.items():
            dist = haversine(lat, lon, d["y"], d["x"])
            if dist < mejor_d:
                mejor, mejor_d = n, dist
        return mejor, mejor_d


    def copia(self):
        """Copia con aristas independientes (para no modificar el original)."""
        G = Grafo()
        for n, d in self.nodos.items():
            G.agregar_nodo(n, d["y"], d["x"])
        for u, ady in self.adyacentes.items():
            for v, lista in ady.items():
                for datos in lista:
                    G.agregar_arista(u, v, dict(datos))
        return G

    def subgrafo(self, conjunto):
        """Grafo inducido por un conjunto de nodos."""
        G = Grafo()
        for n in conjunto:
            G.agregar_nodo(n, self.nodos[n]["y"], self.nodos[n]["x"])
        for u in conjunto:
            for v, lista in self.adyacentes[u].items():
                if v in conjunto:
                    for datos in lista:
                        G.agregar_arista(u, v, dict(datos))
        return G


    def componentes_fuertemente_conexas(self):
        indice, bajo = {}, {}
        en_pila, pila = set(), []
        componentes = []
        contador = 0

        for raiz in self.nodos:
            if raiz in indice:
                continue

            indice[raiz] = bajo[raiz] = contador
            contador += 1
            pila.append(raiz)
            en_pila.add(raiz)
            trabajo = [(raiz, iter(self.sucesores(raiz)))]

            while trabajo:
                u, vecinos = trabajo[-1]
                descendio = False

                for v in vecinos:
                    if v not in indice:
                        indice[v] = bajo[v] = contador
                        contador += 1
                        pila.append(v)
                        en_pila.add(v)
                        trabajo.append((v, iter(self.sucesores(v))))
                        descendio = True
                        break
                    elif v in en_pila:
                        bajo[u] = min(bajo[u], indice[v])

                if descendio:
                    continue

                trabajo.pop()
                if trabajo:
                    padre = trabajo[-1][0]
                    bajo[padre] = min(bajo[padre], bajo[u])

                if bajo[u] == indice[u]:
                    componente = set()
                    while True:
                        w = pila.pop()
                        en_pila.discard(w)
                        componente.add(w)
                        if w == u:
                            break
                    componentes.append(componente)

        return componentes


def _valor_lista(texto):
    """OSMnx guarda listas como texto: "['a', 'b']". Se convierten de vuelta."""
    if texto is not None and texto.startswith("["):
        try:
            return ast.literal_eval(texto)
        except (ValueError, SyntaxError):
            return texto
    return texto


def _leer_geometria(wkt):
    """'LINESTRING (lon lat, lon lat, ...)' -> [(lat, lon), ...]"""
    if not wkt or "(" not in wkt:
        return None
    cuerpo = wkt[wkt.index("(") + 1: wkt.rindex(")")]
    puntos = []
    for par in cuerpo.split(","):
        lon, lat = par.split()
        puntos.append((float(lat), float(lon)))
    return puntos


def cargar_grafo(ruta=RUTA_GRAFO):
    raiz = ET.parse(ruta).getroot()

    # key id -> (para qué sirve: node/edge, nombre del atributo)
    claves = {}
    for k in raiz.findall(f"{NS}key"):
        claves[k.get("id")] = (k.get("for"), k.get("attr.name"))

    def atributos(elemento):
        return {
            claves[d.get("key")][1]: d.text
            for d in elemento.findall(f"{NS}data")
            if d.get("key") in claves
        }

    grafo_xml = raiz.find(f"{NS}graph")
    G = Grafo()

    for nodo in grafo_xml.findall(f"{NS}node"):
        a = atributos(nodo)
        G.agregar_nodo(int(nodo.get("id")), float(a["y"]), float(a["x"]))

    for arista in grafo_xml.findall(f"{NS}edge"):
        a = atributos(arista)
        datos = {
            "length": float(a["length"]),
            "highway": _valor_lista(a.get("highway")),
            "name": _valor_lista(a.get("name")),
            "geometry": _leer_geometria(a.get("geometry")),
        }
        G.agregar_arista(int(arista.get("source")), int(arista.get("target")), datos)

    print("Grafo original cargado")
    print("Nodos:", G.num_nodos())
    print("Aristas:", G.num_aristas())

    return G


def obtener_componente_principal(G):
    principal = max(G.componentes_fuertemente_conexas(), key=len)
    G_principal = G.subgrafo(principal)

    print("\nComponente fuertemente conexa principal")
    print("Nodos:", G_principal.num_nodos())
    print("Aristas:", G_principal.num_aristas())

    return G_principal


if __name__ == "__main__":
    G = cargar_grafo()
    obtener_componente_principal(G)