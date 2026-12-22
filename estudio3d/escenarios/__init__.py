from .casa import almanaque, casa_frente, cocina
from .celda import celda
from .expediente import expediente
from .heladeria import heladeria
from .interrogatorio import sala_interrogatorio

# nombre: función(coleccion). Para sumar un escenario, agregalo acá.
ESCENARIOS = {"sala_interrogatorio": sala_interrogatorio, "heladeria": heladeria,
              "heladeria_noche": lambda col: heladeria(col, noche=True), "celda": celda,
              "casa_frente": casa_frente, "cocina": cocina, "almanaque": almanaque,
              "expediente": expediente}

__all__ = ["ESCENARIOS"]
