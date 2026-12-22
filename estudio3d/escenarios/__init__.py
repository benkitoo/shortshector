from functools import partial

from .casa import almanaque, casa_frente, cocina
from .casa_y_club import CASA_Y_CLUB
from .casos_previos import con_ficha
from .celda import celda
from .expediente import expediente
from .exteriores import EXTERIORES
from .heladeria import heladeria
from .interiores import INTERIORES, pizarra_investigacion
from .interrogatorio import sala_interrogatorio

# Escenarios con una sola luz. nombre: función(coleccion)
ESCENARIOS = {"sala_interrogatorio": sala_interrogatorio, "heladeria": heladeria,
              "heladeria_noche": partial(heladeria, noche=True), "celda": celda,
              "casa_frente": casa_frente, "cocina": cocina, "almanaque": almanaque, "expediente": expediente}
ESCENARIOS = {nombre: con_ficha(nombre, funcion) for nombre, funcion in ESCENARIOS.items()}
ESCENARIOS["pizarra_investigacion"] = partial(pizarra_investigacion, momento="noche")

# Escenarios con varias luces. Cada función recibe (coleccion, momento) y se guarda como NOMBRE_MOMENTO.
CON_ATARDECER = ("calle_barrio", "ruta", "bosque", "cementerio", "chalet", "cancha_rugby")
for _nombre, _funcion in {**EXTERIORES, **INTERIORES, **CASA_Y_CLUB}.items():
    for _momento in ("dia", "noche") + (("atardecer",) if _nombre in CON_ATARDECER else ()):
        ESCENARIOS[f"{_nombre}_{_momento}"] = partial(_funcion, momento=_momento)

__all__ = ["ESCENARIOS"]
