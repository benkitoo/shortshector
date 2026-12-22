"""Peinados. Cada estilo es una función registrada en ESTILOS."""
import numpy as np

from ..geometria import campana, malla_de_rejilla, radio_superelipse, ruido, suave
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


def melena(craneo, volumen, mats, col, flequillo=0.0):
    """Pelo lacio con raya al medio. `volumen` regula el largo: 1 pasa los hombros, -0.3 llega al mentón."""
    g, n = craneo.rejilla, craneo.normal
    h = g[..., 2] - Z_MENTON
    ang = np.degrees(np.minimum(craneo.theta, 2 * np.pi - craneo.theta))[None, :]
    linea = np.interp(ang, [0, 14, 30, 46, 58, 66, 74, 180], [.224, .220, .206, .186, .150, .100, .060, .040])
    linea = linea - flequillo * (1 + .10 * np.sin(ang * .9) + .07 * np.sin(ang * 2.1)) * (1 - suave(26, 50, ang))
    dentro = suave(-.004, .014, h - linea)
    x, y = g[..., 0], g[..., 1]
    arriba = suave(.160, .235, h)
    raya = campana(x, 0, .0045) * arriba * suave(.09, .03, y)
    s = np.abs(x)
    surcos = .0022 * ruido(np.stack([y * 130, h * 14 + s * 10, np.sign(x) * 3], axis=-1)) * (1 - raya)
    alto = .010 + .007 * arriba * suave(0, .030, s)
    capa = g + n * (dentro * (alto + surcos - .006 * raya) - (1 - dentro) * .005)[..., None]
    casco = malla_de_rejilla("Cabello", capa, mats["cabello"], col, tapas=(False, True), quitar=dentro <= 0, subdivision=1,
                             atributos={"hebra": y * .95 + h * .1, "largo": s + h * .3})
    # cortina que cae por los costados y la nuca, separada del cuello
    fin = -.060 - .075 * volumen
    a = np.linspace(np.radians(60), np.radians(300), 110)[None, :]
    hh = np.linspace(.226, fin, 48)[:, None]
    pegado = suave(.222, .120, hh)                 # arriba nace por debajo del casco, sin escalón
    w, _, b = craneo._perfil(np.maximum(hh, .115))
    de_frente = np.cos(a) > 0
    r = radio_superelipse(a, np.where(de_frente, .086, b) - .002 + .014 * pegado, w - .002 + .015 * pegado, 2.7)
    caida = suave(.10, fin, hh)
    puntas = .010 * np.sin(a * 31) + .006 * np.sin(a * 53 + 1)
    borde = campana(np.minimum(a - a[0, 0], a[0, -1] - a), 0, .16)
    r = r * (1 + .030 * caida - .035 * campana(hh, fin, .025)) - .010 * borde * (1 - caida)
    r = r + .0032 * ruido(np.stack(np.broadcast_arrays(a * 13, hh * 5, a * 0), axis=-1)) + .0018 * np.sin(a * 47 + hh * 9)
    p = np.stack(np.broadcast_arrays(r * np.sin(a), -r * np.cos(a) + .010 * caida, hh + Z_MENTON + puntas * caida), axis=-1)
    cortina = malla_de_rejilla("CabelloCaida", p, mats["cabello"], col, False, grosor=.005, subdivision=1,
                               atributos={"hebra": np.broadcast_to(a * .09, r.shape), "largo": np.broadcast_to(hh, r.shape)})
    return [casco, cortina]


def melena_flequillo(craneo, volumen, mats, col):
    return melena(craneo, volumen, mats, col, flequillo=.040)


ESTILOS = {"melena": melena, "melena_flequillo": melena_flequillo, "corto_lateral": corto_lateral, "flequillo": flequillo}


def crear_cabello(craneo, config, mats, col):
    return ESTILOS[config["estilo"]](craneo, config.get("volumen", 1.0), mats, col)
