import sys

import os
import time
from functools import lru_cache
from pathlib import Path

import osmnx as ox
from nicegui import ui

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from grafo import cargar_grafo, obtener_componente_principal
from trafico import aplicar_trafico

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs
from algoritmos.dijkstra import dijkstra
from algoritmos.astar import astar


ALGORITMOS = {
    "Dijkstra": dijkstra,
    "A*": astar,
    "BFS": bfs,
    "DFS": dfs,
}

ESCENARIOS = {
    "Valle": "valle",
    "Punta mañana": "punta_manana",
    "Punta tarde": "punta_tarde",
}

RUTA_ESTILOS = Path(__file__).resolve().parent / "styles" / "estilos.css"


@lru_cache(maxsize=1)
def obtener_grafo():
    return obtener_componente_principal(cargar_grafo())


@lru_cache(maxsize=3)
def obtener_grafo_trafico(escenario):
    return aplicar_trafico(obtener_grafo(), escenario)


G = obtener_grafo()


def normalizar_nombre(nombre):
    if isinstance(nombre, list):
        nombres = [str(n).strip() for n in nombre if n]
        return " / ".join(dict.fromkeys(nombres))

    if nombre is None:
        return ""

    return str(nombre).strip()


def obtener_nombre_calle(G, nodo):
    conexiones = list(G.out_edges(nodo, keys=True, data=True))
    conexiones += list(G.in_edges(nodo, keys=True, data=True))

    candidatos = []

    for _, _, _, datos in conexiones:
        nombre = normalizar_nombre(datos.get("name"))
        if nombre:
            candidatos.append((float(datos.get("length", 0)), nombre))

    if not candidatos:
        return "Calle sin nombre"

    candidatos.sort(key=lambda c: c[0])

    nombres = []
    for _, nombre in candidatos:
        if nombre not in nombres:
            nombres.append(nombre)
        if len(nombres) == 2:
            break

    return " / ".join(nombres)


def obtener_arista(G, u, v):
    return min(
        G.get_edge_data(u, v).values(),
        key=lambda datos: datos["costo"],
    )


def medir_ruta(G, ruta):
    distancia = 0.0
    costo = 0.0

    for u, v in zip(ruta[:-1], ruta[1:]):
        datos = obtener_arista(G, u, v)
        distancia += float(datos["length"])
        costo += float(datos["costo"])

    return distancia / 1000, costo


def coordenadas_ruta(G, ruta):
    puntos_totales = []

    for u, v in zip(ruta[:-1], ruta[1:]):
        datos = obtener_arista(G, u, v)
        geometria = datos.get("geometry")

        if geometria is not None:
            puntos = [(float(lat), float(lon)) for lon, lat in geometria.coords]

            inicio = (float(G.nodes[u]["y"]), float(G.nodes[u]["x"]))

            d_primero = (
                (puntos[0][0] - inicio[0]) ** 2
                + (puntos[0][1] - inicio[1]) ** 2
            )
            d_ultimo = (
                (puntos[-1][0] - inicio[0]) ** 2
                + (puntos[-1][1] - inicio[1]) ** 2
            )

            if d_ultimo < d_primero:
                puntos.reverse()
        else:
            puntos = [
                (float(G.nodes[u]["y"]), float(G.nodes[u]["x"])),
                (float(G.nodes[v]["y"]), float(G.nodes[v]["x"])),
            ]

        puntos_totales.extend(puntos)

    return puntos_totales


def ejecutar_algoritmo(G, nombre, origen, destino):
    inicio = time.perf_counter()
    ruta, explorados = ALGORITMOS[nombre](G, origen, destino)
    tiempo_ms = (time.perf_counter() - inicio) * 1000

    if ruta is None:
        return None

    distancia, costo = medir_ruta(G, ruta)

    return {
        "ruta": ruta,
        "distancia": distancia,
        "costo": costo,
        "explorados": explorados,
        "tiempo_ms": tiempo_ms,
    }


@ui.page("/")
async def pagina_principal():
    ui.page_title("Rutas · Lima")
    ui.colors(primary="#7c1d32")
    ui.add_head_html(
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">'
    )
    ui.add_css(RUTA_ESTILOS.read_text(encoding="utf-8"))
    ui.query(".nicegui-content").classes("p-0 gap-0")

    estado = {
        "origen": None,
        "destino": None,
        "marcador_origen": None,
        "marcador_destino": None,
        "capa_ruta": None,
        "posicion_contexto": None,
    }

    latitudes = [float(d["y"]) for _, d in G.nodes(data=True)]
    longitudes = [float(d["x"]) for _, d in G.nodes(data=True)]

    sur, norte = min(latitudes), max(latitudes)
    oeste, este = min(longitudes), max(longitudes)

    limites = [
        [sur - 0.002, oeste - 0.002],
        [norte + 0.002, este + 0.002],
    ]
    centro = ((sur + norte) / 2, (oeste + este) / 2)

    # ---------------- Encabezado ----------------

    with ui.row().classes("encabezado w-full items-center gap-3"):
        ui.element("div").classes("encabezado-acento")
        with ui.column().classes("gap-0"):
            ui.label("Rutas Lima").classes("encabezado-titulo")
            ui.label("Miraflores · San Isidro · Surquillo").classes(
                "encabezado-sub"
            )

    # ---------------- Contenido ----------------

    with ui.row().classes("w-full items-stretch gap-4 flex-nowrap contenido"):

        with ui.column().classes("panel w-80 shrink-0 gap-5"):

            with ui.column().classes("w-full gap-3"):
                ui.label("Parámetros").classes("seccion")

                seleccion_algoritmo = ui.select(
                    options=list(ALGORITMOS.keys()),
                    value="Dijkstra",
                    label="Algoritmo",
                ).props("outlined dense").classes("w-full")

                seleccion_trafico = ui.select(
                    options=list(ESCENARIOS.keys()),
                    value="Valle",
                    label="Tráfico",
                ).props("outlined dense").classes("w-full")

            with ui.column().classes("w-full gap-3"):
                ui.label("Recorrido").classes("seccion")

                with ui.row().classes("punto w-full items-center gap-3 no-wrap"):
                    ui.element("div").classes("punto-marca punto-origen")
                    with ui.column().classes("gap-0 min-w-0"):
                        ui.label("Origen").classes("punto-rol")
                        etiqueta_origen = ui.label("Sin seleccionar").classes(
                            "calle vacio"
                        )

                with ui.row().classes("punto w-full items-center gap-3 no-wrap"):
                    ui.element("div").classes("punto-marca punto-destino")
                    with ui.column().classes("gap-0 min-w-0"):
                        ui.label("Destino").classes("punto-rol")
                        etiqueta_destino = ui.label("Sin seleccionar").classes(
                            "calle vacio"
                        )

                ui.label("Clic derecho en el mapa para elegir puntos.").classes(
                    "ayuda"
                )

            with ui.column().classes("w-full gap-2"):
                boton_calcular = ui.button("Calcular ruta").classes("w-full")
                boton_calcular.disable()

                boton_limpiar = ui.button(
                    "Limpiar", icon="delete_outline"
                ).props("flat").classes("w-full boton-secundario")

            with ui.column().classes("w-full gap-3"):
                ui.label("Resultados").classes("seccion")

                with ui.element("div").classes("grid grid-cols-2 gap-2 w-full"):
                    valores = {}
                    for clave, titulo in (
                        ("distancia", "Distancia"),
                        ("costo", "Costo"),
                        ("explorados", "Explorados"),
                        ("tiempo", "Tiempo"),
                    ):
                        with ui.element("div").classes("tile"):
                            ui.label(titulo).classes("tile-titulo")
                            valores[clave] = ui.label("—").classes("tile-valor")

        with ui.element("div").classes("mapa flex-1 min-w-0"):
            mapa = ui.leaflet(
                center=centro,
                zoom=13,
                options={
                    "minZoom": 12,
                    "maxZoom": 19,
                    "maxBounds": limites,
                    "maxBoundsViscosity": 1.0,
                },
            ).classes("w-full h-full")

            with ui.context_menu():
                ui.menu_item(
                    "Agregar origen",
                    on_click=lambda: seleccionar_punto("origen"),
                )
                ui.menu_item(
                    "Agregar destino",
                    on_click=lambda: seleccionar_punto("destino"),
                )

    # ---------------- Lógica ----------------

    def actualizar_boton():
        listo = estado["origen"] is not None and estado["destino"] is not None
        boton_calcular.set_enabled(listo)

    def reiniciar_resultados():
        for valor in valores.values():
            valor.set_text("—")

    def limpiar_ruta():
        if estado["capa_ruta"] is not None:
            mapa.remove_layer(estado["capa_ruta"])
            estado["capa_ruta"] = None
        reiniciar_resultados()

    def crear_marcador(tipo, posicion):
        marcador = mapa.marker(latlng=posicion)
        marcador.run_method(
            ":setIcon",
            "L.divIcon({"
            f"className: 'pin pin-{tipo}', "
            "iconSize: [26, 26], iconAnchor: [13, 13]"
            "})",
        )
        return marcador

    def seleccionar_punto(tipo):
        posicion = estado["posicion_contexto"]

        if posicion is None:
            ui.notify("Haz clic derecho sobre el mapa.", type="warning")
            return

        lat, lon = posicion

        nodo, distancia = ox.distance.nearest_nodes(
            G, X=lon, Y=lat, return_dist=True
        )

        if distancia > 200:
            ui.notify("El punto está lejos de la red vial.", type="warning")
            return

        otro = "destino" if tipo == "origen" else "origen"

        if estado[otro] == nodo:
            ui.notify("Origen y destino deben ser distintos.", type="warning")
            return

        estado[tipo] = nodo

        posicion_nodo = (
            float(G.nodes[nodo]["y"]),
            float(G.nodes[nodo]["x"]),
        )

        marcador = estado[f"marcador_{tipo}"]

        if marcador is not None:
            marcador.move(*posicion_nodo)
        else:
            estado[f"marcador_{tipo}"] = crear_marcador(tipo, posicion_nodo)

        etiqueta = etiqueta_origen if tipo == "origen" else etiqueta_destino
        etiqueta.set_text(obtener_nombre_calle(G, nodo))
        etiqueta.classes(remove="vacio")

        limpiar_ruta()
        actualizar_boton()

    def guardar_posicion(e):
        if not isinstance(e.args, dict):
            return

        latlng = e.args.get("latlng")

        if not latlng:
            return

        estado["posicion_contexto"] = (
            float(latlng["lat"]),
            float(latlng["lng"]),
        )

    mapa.on("map-contextmenu", guardar_posicion, args=["latlng"])

    def calcular_ruta():
        origen = estado["origen"]
        destino = estado["destino"]

        if origen is None or destino is None:
            return

        G_t = obtener_grafo_trafico(ESCENARIOS[seleccion_trafico.value])

        resultado = ejecutar_algoritmo(
            G_t, seleccion_algoritmo.value, origen, destino
        )

        if resultado is None:
            ui.notify("No se encontró una ruta.", type="negative")
            return

        limpiar_ruta()

        puntos = coordenadas_ruta(G_t, resultado["ruta"])

        if len(puntos) >= 2:
            estado["capa_ruta"] = mapa.generic_layer(
                name="polyline",
                args=[
                    puntos,
                    {"color": "#7c1d32", "weight": 6, "opacity": 0.9},
                ],
            )

            lats = [p[0] for p in puntos]
            lons = [p[1] for p in puntos]

            mapa.run_map_method(
                "fitBounds",
                [[min(lats), min(lons)], [max(lats), max(lons)]],
                {"padding": [60, 60]},
            )

        valores["distancia"].set_text(f"{resultado['distancia']:.2f} km")
        valores["costo"].set_text(f"{resultado['costo']:.1f}")
        valores["explorados"].set_text(f"{resultado['explorados']:,}")
        valores["tiempo"].set_text(f"{resultado['tiempo_ms']:.2f} ms")

    def limpiar_seleccion():
        estado["origen"] = None
        estado["destino"] = None
        estado["posicion_contexto"] = None

        for tipo in ("origen", "destino"):
            marcador = estado[f"marcador_{tipo}"]
            if marcador is not None:
                mapa.remove_layer(marcador)
                estado[f"marcador_{tipo}"] = None

        for etiqueta in (etiqueta_origen, etiqueta_destino):
            etiqueta.set_text("Sin seleccionar")
            etiqueta.classes("vacio")

        limpiar_ruta()
        actualizar_boton()

    boton_calcular.on_click(calcular_ruta)
    boton_limpiar.on_click(limpiar_seleccion)

    await mapa.initialized()
    mapa.run_map_method("fitBounds", limites)


if __name__ == "__main__":
    ui.run(
        title="Optimizador de rutas - Lima",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080)),
        reload=False
    )