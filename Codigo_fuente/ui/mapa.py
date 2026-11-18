
import folium

from branca.element import MacroElement, Template


def obtener_limites(G):
    """Límites geográficos de la red vial."""

    latitudes = [
        datos["y"]
        for _, datos in G.nodes(data=True)
    ]

    longitudes = [
        datos["x"]
        for _, datos in G.nodes(data=True)
    ]

    return (
        min(latitudes),
        min(longitudes),
        max(latitudes),
        max(longitudes)
    )


def coordenadas_ruta(G, ruta):
    """
    Construye la trayectoria siguiendo las geometrías
    de las calles de OpenStreetMap.
    """

    coordenadas = []

    for u, v in zip(ruta[:-1], ruta[1:]):

        aristas = G.get_edge_data(u, v)

        datos = min(
            aristas.values(),
            key=lambda d: d["costo"]
        )

        geometria = datos.get("geometry")

        if geometria is not None:
            # Shapely guarda coordenadas como (lon, lat).
            puntos = [
                (lat, lon)
                for lon, lat in geometria.coords
            ]

            # Asegurar dirección u -> v.
            inicio = (
                G.nodes[u]["y"],
                G.nodes[u]["x"]
            )

            if (
                (puntos[-1][0] - inicio[0]) ** 2
                + (puntos[-1][1] - inicio[1]) ** 2
                <
                (puntos[0][0] - inicio[0]) ** 2
                + (puntos[0][1] - inicio[1]) ** 2
            ):
                puntos.reverse()

        else:
            puntos = [
                (G.nodes[u]["y"], G.nodes[u]["x"]),
                (G.nodes[v]["y"], G.nodes[v]["x"])
            ]

        coordenadas.extend(puntos)

    return coordenadas


class MenuContextual(MacroElement):
    """
    Menú de clic derecho sobre el mapa Leaflet.
    Comunica la opción elegida mediante dos capas
    auxiliares de Folium.
    """

    def __init__(self, marcador_origen, marcador_destino):
        super().__init__()

        self._name = "MenuContextual"
        self.marcador_origen = marcador_origen.get_name()
        self.marcador_destino = marcador_destino.get_name()

        self._template = Template("""
        {% macro script(this, kwargs) %}

        (function() {

            var mapa = {{ this._parent.get_name() }};
            var origenAux = {{ this.marcador_origen }};
            var destinoAux = {{ this.marcador_destino }};

            mapa.on("contextmenu", function(e) {

                var posicion = e.latlng;

                var contenedor = L.DomUtil.create(
                    "div", "menu-rutas"
                );

                contenedor.style.cssText =
                    "min-width:175px;" +
                    "font-family:Arial,sans-serif;";

                function agregarOpcion(texto, color, marcador) {

                    var boton = L.DomUtil.create(
                        "button", "", contenedor
                    );

                    boton.textContent = texto;

                    boton.style.cssText =
                        "display:block;" +
                        "width:100%;" +
                        "padding:11px;" +
                        "border:0;" +
                        "background:white;" +
                        "color:" + color + ";" +
                        "text-align:left;" +
                        "cursor:pointer;" +
                        "font-size:14px;";

                    L.DomEvent.disableClickPropagation(boton);

                    L.DomEvent.on(boton, "click", function(ev) {

                        L.DomEvent.stop(ev);

                        // Emitir un evento de selección
                        // que streamlit-folium puede recibir.
                        marcador.fire("click", {
                            latlng: posicion,
                            sourceTarget: marcador
                        });

                        mapa.closePopup();
                    });
                }

                agregarOpcion(
                    "Agregar origen",
                    "#15803d",
                    origenAux
                );

                agregarOpcion(
                    "Agregar destino",
                    "#dc2626",
                    destinoAux
                );

                L.popup({
                    closeButton: false,
                    autoClose: true,
                    className: "popup-rutas"
                })
                .setLatLng(posicion)
                .setContent(contenedor)
                .openOn(mapa);

            });

        })();

        {% endmacro %}
        """)

def crear_mapa(G, ruta=None, origen=None, destino=None):

    lat_min, lon_min, lat_max, lon_max = obtener_limites(G)

    margen = 0.002

    limites = [
        [lat_min - margen, lon_min - margen],
        [lat_max + margen, lon_max + margen]
    ]

    mapa = folium.Map(
        location=[
            (lat_min + lat_max) / 2,
            (lon_min + lon_max) / 2
        ],
        tiles="OpenStreetMap",
        zoom_start=13,
        min_zoom=12,
        max_zoom=19,
        min_lat=limites[0][0],
        max_lat=limites[1][0],
        min_lon=limites[0][1],
        max_lon=limites[1][1],
        max_bounds=True,
        control_scale=True
    )

    mapa.fit_bounds(limites)

    # Ruta sobre las calles reales
    if ruta and len(ruta) > 1:

        puntos = coordenadas_ruta(G, ruta)

        folium.PolyLine(
            puntos,
            color="#2563EB",
            weight=6,
            opacity=0.9,
            tooltip="Ruta calculada"
        ).add_to(mapa)

    # Origen
    if origen is not None:

        folium.Marker(
            [
                G.nodes[origen]["y"],
                G.nodes[origen]["x"]
            ],
            tooltip="Origen",
            icon=folium.Icon(
                color="green",
                icon="play"
            )
        ).add_to(mapa)

    # Destino
    if destino is not None:

        folium.Marker(
            [
                G.nodes[destino]["y"],
                G.nodes[destino]["x"]
            ],
            tooltip="Destino",
            icon=folium.Icon(
                color="red",
                icon="flag"
            )
        ).add_to(mapa)

    # Capas auxiliares invisibles para comunicar
    # la opción del menú a streamlit-folium.

    centro = [
        (lat_min + lat_max) / 2,
        (lon_min + lon_max) / 2
    ]

    marcador_aux_origen = folium.CircleMarker(
        location=centro,
        radius=0,
        opacity=0,
        fill_opacity=0,
        tooltip="ORIGEN"
    ).add_to(mapa)

    marcador_aux_destino = folium.CircleMarker(
        location=centro,
        radius=0,
        opacity=0,
        fill_opacity=0,
        tooltip="DESTINO"
    ).add_to(mapa)

    # Habilitar clic derecho
    menu = MenuContextual(
        marcador_aux_origen,
        marcador_aux_destino
    )

    mapa.add_child(menu)

    return mapa