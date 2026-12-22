"""Arma una toma completa con una sola llamada: lugar, personaje, cámara y efectos."""
from .animacion import marcar_hueso, parpadear, transicion
from .efectos import aplicar
from .personaje.expresiones import EXPRESIONES
from .poses import pose, respirar

MIRADAS = {"camara": (0, 0), "izquierda": (0, -24), "derecha": (0, 24), "abajo": (16, 0)}


def actuar(t, raiz, rig, expresion="neutral", mirada="camara"):
    """Respiración, parpadeos, un giro de cabeza y una expresión que aparece de a poco."""
    if mirada not in MIRADAS:
        raise ValueError(f"No existe la mirada «{mirada}». Opciones: {', '.join(MIRADAS)}")
    baja, gira = MIRADAS[mirada]
    respirar(rig, t.fin, (2, 0, 0), 1.3, 98)
    a, b = max(4, round(t.fin * .22)), max(8, min(t.fin, round(t.fin * .22) + 26))
    inicio = (9, 0, 0) if mirada != "abajo" else (0, 0, 0)          # arranca de otro lado para que haya un movimiento
    pose(rig, "cuello", (1, tuple(v * .5 for v in inicio)), (a, tuple(v * .5 for v in inicio)), (b, (baja * .4, gira * .3, 0)))
    pose(rig, "cabeza", (1, inicio), (a + 2, inicio), (b + 3, (baja * .6, gira * .7, 0)), (max(b + 4, t.fin), (baja * .6 + 1, gira * .7 - 1, .8)))
    for c, x, z in ((1, 0, -.10 if inicio[0] else 0), (a - 3, 0, -.10 if inicio[0] else 0), (a + 5, -gira * .0012, -baja * .006)):
        marcar_hueso(rig, "mirada", c, mundo=(x, 0, z))
    if expresion != "neutral":
        transicion(raiz, expresion, a, b + 10, .5)
    for c in range(a + 2, t.fin - 6, 83):
        parpadear(rig, c)


def armar(t, escenario, personaje=None, marca=None, camara=None, efectos=(), expresion="neutral", mirada="camara", lado=1):
    """Ejemplo para `casos/NOMBRE/tomas.py`:

        def toma_02(t):
            armar(t, "calle_barrio_noche", "joven", "vereda", "medio", ("lluvia", "sirenas"), "miedo")

    Devuelve (raíz, rig), o (None, None) si no hay personaje, para seguir animando si hace falta.
    """
    if expresion != "neutral" and expresion not in EXPRESIONES:
        raise ValueError(f"No existe la expresión «{expresion}». Opciones: neutral, {', '.join(EXPRESIONES)}")
    t.escenario(escenario)
    t.escena.eevee.shadow_pool_size = "512"      # memoria para sombras: con menos, a 1080 x 1920 salen rayadas
    raiz = rig = None
    if personaje:
        raiz, rig = t.ubicar(personaje, marca)
    t.camara_lista(camara or ("medio" if personaje else "general"), rig, lado)
    if rig:
        t.luz_de_cara(rig)
        actuar(t, raiz, rig, expresion, mirada)
    aplicar(t, *efectos)
    return raiz, rig
