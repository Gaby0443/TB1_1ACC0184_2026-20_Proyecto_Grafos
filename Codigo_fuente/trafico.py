
# trafico.py

FACTORES_TRAFICO = {
    "valle": {
        "motorway": 1.00,
        "trunk": 1.00,
        "primary": 1.00,
        "secondary": 1.00,
        "tertiary": 1.00,
        "residential": 1.00,
        "default": 1.00
    },

    "punta_manana": {
        "motorway": 1.30,
        "trunk": 1.30,
        "primary": 1.45,
        "secondary": 1.35,
        "tertiary": 1.25,
        "residential": 1.15,
        "default": 1.20
    },

    "punta_tarde": {
        "motorway": 1.35,
        "trunk": 1.35,
        "primary": 1.50,
        "secondary": 1.40,
        "tertiary": 1.30,
        "residential": 1.20,
        "default": 1.25
    }
}


def obtener_tipo_via(highway):
    """Normaliza el tipo de vía de OpenStreetMap."""

    if isinstance(highway, list):
        highway = highway[0] if highway else "default"

    if not highway:
        return "default"

    tipo = str(highway).replace("_link", "")

    if tipo not in FACTORES_TRAFICO["valle"]:
        return "default"

    return tipo


def aplicar_trafico(G, escenario):
    """
    Asigna a cada arista un costo de distancia ponderada.

    costo = longitud_metros * factor_trafico

    Devuelve una copia para no modificar el grafo original.
    """

    if escenario not in FACTORES_TRAFICO:
        raise ValueError(
            f"Escenario no válido: {escenario}"
        )

    G_ponderado = G.copy()
    factores = FACTORES_TRAFICO[escenario]

    for u, v, k, datos in G_ponderado.edges(
        keys=True,
        data=True
    ):

        longitud = float(datos["length"])

        tipo = obtener_tipo_via(
            datos.get("highway", "default")
        )

        factor = factores[tipo]

        datos["factor_trafico"] = factor
        datos["costo"] = longitud * factor

    return G_ponderado
