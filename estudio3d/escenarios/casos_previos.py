"""Marcas y cámaras de los escenarios del caso Madaf. Solo agrega datos: no cambia su aspecto."""
from .comunes import ficha

_BANCO = {"banco_izquierda": dict(lugar=(-.38, -.30, 0), giro=6, pose="sentado", asiento=.43),
          "banco_derecha": dict(lugar=(.40, -.27, 0), giro=-6, pose="sentado", asiento=.43)}
_HELADERIA = dict(marcas=_BANCO, general=dict(desde=(1.25, -5.75, 1.05), hasta=(.75, -5.15, 1.30), mira=(-.02, .8, 1.55), lente=36), exterior=True)
_MESA = dict(lugar=(0, 0, 0), giro=0, pose="mesa", asiento=.415, mesa=.74)

FICHAS = {
    "sala_interrogatorio": dict(marcas={"mesa": {**_MESA, "camaras": ["medio", "corto"]}}, general=dict(desde=(.95, -2.70, 1.72), hasta=(.80, -2.42, 1.66), mira=(.02, .10, 1.06), lente=33)),
    "heladeria": _HELADERIA, "heladeria_noche": _HELADERIA,
    "celda": dict(marcas={"cama": dict(lugar=(0, -.34, 0), giro=0, pose="sentado", asiento=.40, camaras=["medio", "corto"])},
                  general=dict(desde=(.55, -3.35, 1.42), hasta=(.34, -2.95, 1.36), mira=(0, -.05, .98), lente=33)),
    "casa_frente": dict(marcas={"puerta": dict(lugar=(.02, -.10, .07), giro=0, pose="parado")},
                        general=dict(desde=(.9, -5.6, 1.40), hasta=(.6, -4.8, 1.42), mira=(0, 0, 1.40), lente=32), exterior=True),
    "cocina": dict(marcas={"mesa": _MESA}, general=dict(desde=(.62, -1.95, 1.38), hasta=(.50, -1.68, 1.34), mira=(-.06, .15, 1.05), lente=42)),
    "almanaque": dict(marcas={}, general=dict(desde=(-.16, -1.20, .02), hasta=(-.04, -1.02, .06), mira=(0, 0, .05), lente=60)),
    "expediente": dict(marcas={}, general=dict(desde=(-.10, -.32, .52), hasta=(-.06, -.24, .47), mira=(-.02, .03, 0), lente=50)),
}


def con_ficha(nombre, funcion):
    """Devuelve la función del escenario, que además guarda su ficha."""
    def crear(col):
        cielo = funcion(col)
        ficha(col, **FICHAS[nombre])
        return cielo
    crear.__doc__ = getattr(funcion, "func", funcion).__doc__
    return crear
