"""Peinados. Cada estilo es una función registrada en ESTILOS."""
import numpy as np

from ..geometria import campana, malla_de_rejilla, ruido, suave
from .cabeza import Z_MENTON


def corto_lateral(craneo, volumen, mats, col, flequillo=0.0):
    """Corto a los costados y peinado hacia un lado arriba.

    `flequillo` son los metros que baja el pelo sobre la frente.
    """
    g, n = craneo.rejilla, craneo.normal
    h = g[..., 2] - Z_MENTON
    ang = np.degrees(np.minimum(craneo.theta, 2 * np.pi - craneo.theta))[None, :]
    linea = np.interp(ang, [0, 30, 48, 58, 68, 75, 81, 88, 98, 112, 130, 180],
                      [.206, .207, .203, .192, .165, .118, .114, .140, .134, .104, .066, .052])
    puntas = 1 + .30 * np.sin(ang * .52 + 1) + .18 * np.sin(ang * 1.13)
    linea = linea - flequillo * puntas * (1 - suave(30, 62, ang))
    linea = linea + .006 * ruido(np.stack(np.broadcast_arrays(ang * .11, h * 0, h * 0), axis=-1))
    dentro = suave(-.004, .016, h - linea)
    x, y = g[..., 0], g[..., 1]
    arriba = suave(.172, .238, h)
    frente = suave(.02, -.07, y)
    alto = .0055 + suave(.002, .040, h - linea) * arriba * (.012 + .013 * frente + .005 * suave(-.05, .05, x))
    raya = campana(x, -.043 + y * .08, .0045) * arriba * suave(.08, .02, y)
    # mechones: surcos alargados en la dirección del peinado
    peinado = np.stack([(y * .92 + x * .38) * 120, (x * .92 - y * .38) * 16, h * 22], axis=-1)
    costado = np.stack([(y + h * .35) * 170, h * 30, x * 8], axis=-1)
    surcos = arriba * .0052 * ruido(peinado) + (1 - arriba) * .0010 * ruido(costado, semilla=3)
    surcos = surcos + arriba * .0040 * ruido(peinado * .38, semilla=5)
    offset = dentro * (alto * volumen + surcos - .006 * raya) - (1 - dentro) * .005
    malla = g + n * offset[..., None]
    hebra = y * .95 + arriba * x * .38 + (1 - arriba) * h * .35
    largo = arriba * (x * .92 - y * .38) + (1 - arriba) * h
    return [malla_de_rejilla("Cabello", malla, mats["cabello"], col, tapas=(False, True),
                             quitar=dentro <= 0, subdivision=1,
                             atributos={"hebra": hebra, "largo": largo})]


def flequillo(craneo, volumen, mats, col):
    """Como corto_lateral, con mechones caídos sobre la frente: rejuvenece."""
    return corto_lateral(craneo, volumen, mats, col, flequillo=.022)


ESTILOS = {"corto_lateral": corto_lateral, "flequillo": flequillo}


def crear_cabello(craneo, config, mats, col):
    return ESTILOS[config["estilo"]](craneo, config.get("volumen", 1.0), mats, col)
