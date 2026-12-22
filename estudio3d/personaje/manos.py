"""Manos relajadas, con los dedos fundidos a la palma."""
import numpy as np

from ..geometria import espejo, fundir, malla_de_rejilla, redondear_extremo, tubo

MUNECA = np.array([.283, -.022, .905])
# dedo: posición sobre la palma (adelante), largo, grosor, curvatura inicial en grados
DEDOS = {"Indice": (.030, .074, .0088, 9), "Medio": (.0095, .082, .0092, 13),
         "Anular": (-.0110, .076, .0088, 17), "Menique": (-.0300, .060, .0077, 22)}


def _local(adelante, abajo, dorso):
    """Ejes de la mano izquierda: pulgar hacia -Y, dorso hacia afuera (+X)."""
    return MUNECA + np.array([dorso + abajo * .06, -adelante - abajo * .10, -abajo])


def _dedo(base, abajo, largo, radio, curva, adelante=0.0):
    puntos, pos, ang = [], np.array([base, abajo, 0.0]), np.radians(curva)
    tramos = (0, .46, .29, .25)
    for i, tramo in enumerate(tramos):
        pos = pos + largo * tramo * np.array([adelante, np.cos(ang), -np.sin(ang)])
        if i:
            ang += np.radians(curva * 1.1 + 5)
        puntos.append((*_local(*pos), radio * (1.08 - .085 * i), radio * (1.0 - .07 * i), 2.9))
    return puntos, pos, ang


def crear_manos(mats, col, robustez=1.0):
    """`robustez` ensancha palma y dedos sin alargarlos."""
    k = robustez
    piezas = []
    palma = [(*_local(a, d, t), ra * (1 + (k - 1) * .75), rb * k, 2.9) for a, d, t, ra, rb in (
        (0, -.030, 0, .0285, .0215), (0, .000, 0, .0290, .0200), (.001, .030, .001, .0370, .0180),
        (.001, .065, .002, .0420, .0160), (0, .092, .000, .0400, .0125))]
    piezas.append(redondear_extremo(redondear_extremo(tubo(palma, 28, 20), .008), .004, final=False))
    unas = []
    for adelante, largo, radio, curva in DEDOS.values():
        adelante, radio = adelante * (1 + (k - 1) * .9), radio * k
        abajo = .088 - abs(adelante - .008) * .22
        puntos, punta, ang = _dedo(adelante, abajo, largo, radio, curva)
        piezas.append(redondear_extremo(redondear_extremo(tubo(puntos, 16, 18), radio * .8), radio * .5, final=False))
        eje = np.array([0, np.cos(ang - .3), -np.sin(ang - .3)])
        dorso = np.array([0, np.sin(ang - .3), np.cos(ang - .3)])
        unas.append((punta - eje * .001 + dorso * radio * .72, eje, np.array([1, 0, 0]), dorso, radio))
    pulgar = [(*_local(a, d, t), ra * k, rb * k, 2.7) for a, d, t, ra, rb in (
        (.016, .016, -.006, .0150, .0150), (.036, .038, -.012, .0135, .0135),
        (.0480, .066, -.017, .0108, .0105), (.0515, .092, -.021, .0092, .0085))]
    piezas.append(redondear_extremo(redondear_extremo(tubo(pulgar, 16, 18), .008), .006, final=False))

    objetos = []
    for lado, reflejar in (("L", lambda g: g), ("R", espejo)):
        temporales = [malla_de_rejilla("t", reflejar(p), mats["piel"], col, tapas=(True, True)) for p in piezas]
        objetos.append(fundir(f"Mano.{lado}", temporales, mats["piel"], col, .0022, 5, .45))
        for i, (c, eje, ancho, dorso, radio) in enumerate(unas):
            u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7))
            p = (c + eje * (v * .0058)[..., None] + ancho * (u * radio * .66)[..., None]
                 + dorso * (radio * (.30 - .30 * u ** 2 - .10 * v ** 4))[..., None])
            g = np.array([[_local(*q) for q in fila] for fila in p])
            objetos.append(malla_de_rejilla(f"Una{i + 1}.{lado}", reflejar(g), mats["una"], col, False, subdivision=1))
    return objetos
