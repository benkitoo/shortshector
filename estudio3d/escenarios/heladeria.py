"""Vereda de una heladería de barrio, fines de los 80. Banco en el origen, de espaldas al local.

La cámara va del lado de la calle (-Y).
"""
import bpy
from mathutils import Vector

from ..escena import luz
from ..materiales import baldosas, franjas, liso, luminoso, madera, metal_pintado, pared, ruidoso, vidrio_calido
from .piezas import Pieza, hojear, texto

LOCAL = 2.0          # distancia del banco al frente del local


def _banco(col):
    tabla, hierro = madera("Madera banco", (.12, .065, .030)), metal_pintado("Hierro", (.022, .026, .024), .4)
    p = Pieza()
    for y in (-.17, -.03, .11):
        p.caja((0, .06 + y, .418), (1.75, .115, .026))
    for z, y in ((.60, .285), (.74, .315)):
        p.caja((0, y, z), (1.75, .024, .105), -11)
    p.crear("Banco tablas", tabla, col, .006)
    p = Pieza()
    for x in (-.74, .74):
        p.cano((x, -.14, 0), (x, -.12, .40), .017).cano((x, .27, 0), (x, .20, .40), .017)
        p.cano((x, .22, .40), (x, .345, .82), .015).cano((x, -.14, .395), (x, .24, .395), .015)
    p.crear("Banco patas", hierro, col)


def _arbol(x, y, col):
    corteza = ruidoso("Corteza", (.075, .052, .036), .5, 16, .95, .9)
    p = Pieza().cano((x, y, 0), (x + .05, y, 1.5), .115, 14).cano((x + .05, y, 1.45), (x - .10, y + .1, 3.0), .085, 12)
    p.cano((x + .03, y, 1.7), (x + .75, y + .2, 3.1), .055, 10).cano((x, y, 2.1), (x - .75, y - .1, 3.2), .05, 10)
    p.crear("Arbol tronco", corteza, col)
    hojear("Arbol copa", [(x + dx, y + dy, dz, r) for dx, dy, dz, r in
                          ((0, .1, 3.5, .85), (.8, .2, 3.3, .65), (-.8, 0, 3.4, .7), (.2, -.4, 4.0, .75))], 9000, (.045, .085, .022), col)


def heladeria(col, noche=False):
    y0 = LOCAL
    revoque = pared("Frente local", (.20, .115, .085), (.42, .36, .27), .75)
    vecino = pared("Frente vecino", (.12, .13, .12), (.27, .27, .23), .9)
    marco = metal_pintado("Marco local", (.30, .27, .20), .5)
    negro = liso("Oscuro", (.012, .012, .014), .5)

    # suelo: vereda, cordón y calle
    Pieza().caja((0, .55, -.05), (16, 3.4, .10)).crear("Vereda", baldosas("Vainilla", (.27, .22, .14), (.20, .16, .10), .20), col)
    Pieza().caja((0, -1.24, -.07), (16, .20, .14)).crear("Cordon", ruidoso("Granito", (.17, .17, .165), .3, 40), col, .02)
    Pieza().caja((0, -5.3, -.22), (16, 8, .20)).crear("Calle", ruidoso("Asfalto", (.050, .050, .053), .3, 25, .7), col)

    # frente: pared con vidriera y puerta
    p = Pieza().caja((-2.05, y0 + .1, 1.7), (.7, .2, 3.4)).caja((2.25, y0 + .1, 1.7), (.9, .2, 3.4)).caja((.05, y0 + .1, 2.95), (3.6, .2, .90)).caja((.54, y0 + .1, 1.25), (.13, .2, 2.5))
    p.caja((-.62, y0 + .1, .30), (2.2, .2, .60)).crear("Frente", revoque, col)
    Pieza().caja((0, y0 + .06, 3.46), (5.5, .34, .13)).crear("Cornisa", revoque, col, .01)
    for lado in (-1, 1):
        Pieza().caja((lado * 5.25, y0 + .12, 1.5), (5.1, .2, 3.0)).crear(f"Vecino {lado}", vecino, col)
    # persiana del vecino
    p = Pieza()
    for i in range(24):
        p.caja((4.1, y0 + .005, .10 + i * .095), (1.7, .022, .082), 12)
    p.crear("Persiana vecino", metal_pintado("Chapa persiana", (.13, .15, .15), .8), col)
    p = Pieza()
    for x in (-1.70, -.62, .46):
        p.caja((x, y0 + .02, 1.55), (.055, .08, 1.92))
    for z in (.62, 2.49):
        p.caja((-.62, y0 + .02, z), (2.2, .08, .055))
    for x in (.62, 1.76):
        p.caja((x, y0 + .02, 1.25), (.06, .08, 2.5))
    p.caja((1.19, y0 + .02, 2.48), (1.2, .08, .06)).caja((1.19, y0 + .02, .92), (1.08, .05, .05)).crear("Carpinteria", marco, col, .004)

    if noche:
        vidrio = liso("Vidriera apagada", (.008, .010, .013), .07)
    else:
        vidrio = vidrio_calido("Vidriera", (1.0, .50, .20), .75)
    Pieza().caja((-.62, y0 + .07, 1.55), (2.16, .012, 1.88)).caja((1.19, y0 + .07, 1.25), (1.1, .012, 2.46)).crear("Vidrios", vidrio, col)
    if not noche:                                   # siluetas del mostrador y los pomos
        p = Pieza().caja((-.62, y0 + .055, .88), (1.9, .01, .48))
        for i in range(6):
            p.torno((-1.35 + i * .29, y0 + .055, 1.12), [(.0, .0), (.075, .02), (.085, .16), (.05, .19), (0, .20)], 16)
        p.caja((-.62, y0 + .055, 2.05), (1.5, .008, .025)).crear("Mostrador", negro, col)

    # toldo y cartel
    p = Pieza().caja((-.05, y0 - .38, 2.63), (3.7, .95, .02), 24).caja((-.05, y0 - .82, 2.36), (3.7, .012, .16))
    p.crear("Toldo", franjas("Lona a rayas", (.36, .055, .040), (.50, .45, .35), .36), col)
    for s in (-1, 1):
        Pieza().cano((-.05 + s * 1.8, y0, 2.35), (-.05 + s * 1.8, y0 - .80, 2.42), .012).crear(f"Brazo toldo {s}", marco, col)
    Pieza().caja((-.05, y0 - .03, 3.13), (2.6, .07, .42)).crear("Cartel", liso("Cartel", (.030, .055, .075), .5), col, .01)
    letras = liso("Neon apagado", (.20, .17, .15), .4) if noche else luminoso("Neon", (1, .10, .045), 2.6)
    texto("Cartel letras", "HELADOS", (-.05, y0 - .075, 3.13), .34, letras, col, .008)

    # farol y árbol
    fx, fy = -2.05, -.85
    hierro = metal_pintado("Hierro farol", (.020, .026, .024), .4)
    Pieza().cano((fx, fy, 0), (fx, fy, 3.25), .038).torno((fx, fy, 0), [(.10, 0), (.10, .12), (.06, .20), (.05, .55), (.038, .60)], 16)\
        .torno((fx, fy, 3.25), [(.03, 0), (.12, .05), (.14, .10)], 16).torno((fx, fy, 3.55), [(.15, 0), (.10, .08), (.02, .14)], 16).crear("Farol", hierro, col)
    Pieza().torno((fx, fy, 3.33), [(.10, 0), (.135, .06), (.14, .16), (.12, .22)], 20).crear("Farol globo", luminoso("Globo farol", (1, .70, .38), 9 if noche else 3), col).visible_shadow = False
    _arbol(2.55, -.55, col)
    _banco(col)

    d = bpy.data.lights.new("Luz farol", "POINT")
    d.energy, d.color, d.shadow_soft_size = (260 if noche else 45), (1, .66, .34), .12
    o = bpy.data.objects.new("Luz farol", d)
    o.location = (fx, fy, 3.42)
    col.objects.link(o)
    if noche:
        d.energy = 60
        d = bpy.data.lights.new("Farol sobre el banco", "SPOT")
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 620, (1, .62, .30), 1.0, .8, .10
        o = bpy.data.objects.new("Farol sobre el banco", d)
        o.location = (-1.75, -1.15, 3.35)
        o.rotation_euler = (Vector((.15, .15, .3)) - o.location).to_track_quat("-Z", "Y").to_euler()
        col.objects.link(o)
        luz("Luna", (4, -5, 7), (0, .5, 0), 210, 3.5, (.42, .58, 1), col)
        cielo = ((.012, .016, .030, 1), (.004, .006, .014, 1))
    else:
        luz("Sol bajo", (-7, -5.5, 3.4), (0, .6, .9), 1500, 1.3, (1, .60, .32), col)
        luz("Cielo", (1.5, -4.5, 5.5), (0, .3, .8), 190, 5, (.62, .70, 1), col)
        luz("Vidriera luz", (-.5, y0 - .12, 1.7), (-.3, 0, .8), 38, 1.7, (1, .66, .36), col)
        cielo = ((.52, .27, .16, 1), (.10, .13, .24, 1))
    return cielo


def helado(nombre, color, col):
    """Cucurucho de unos 15 cm, con la punta en el origen y hacia +Z."""
    from ..materiales import ruidoso as r
    a = Pieza().torno((0, 0, 0), [(.002, 0), (.026, .105), (.029, .108), (.027, .112), (.0, .112)], 24)\
        .crear(f"{nombre} cucurucho", r("Barquillo", (.42, .235, .095), .25, 60, .8, .8), col)
    b = Pieza().torno((0, 0, .108), [(.0, .0), (.031, .004), (.036, .022), (.032, .042), (.018, .058), (0, .064)], 28)\
        .crear(f"{nombre} crema", r(f"Crema {nombre}", color, .08, 40, .42, .5), col)
    b.parent = a
    return a
