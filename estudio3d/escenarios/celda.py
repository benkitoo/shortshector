"""Celda chica: catre en el origen, reja al frente (-Y) y ventana alta con barrotes a la izquierda."""
import bpy
from mathutils import Vector

from ..escena import luz
from ..materiales import liso, metal_pintado, pared, ruidoso
from .piezas import Pieza


def celda(col):
    ancho, fondo, frente, alto = 1.25, .82, -1.75, 2.7
    muro = pared("Pared celda", (.13, .14, .135), (.33, .32, .28), 1.05)
    hierro = metal_pintado("Reja", (.050, .056, .055), .75)
    largo, medio = fondo - frente, (fondo + frente) / 2
    Pieza().caja((0, medio - .8, -.05), (2 * ancho + .2, largo + 1.6, .1)).crear("Piso", ruidoso("Cemento", (.14, .135, .125), .35, 7, .6), col)
    Pieza().caja((0, medio, alto + .05), (2 * ancho + .2, largo, .1)).crear("Techo", ruidoso("Techo", (.15, .145, .13), .2, 5), col)
    Pieza().caja((0, fondo + .05, alto / 2), (2 * ancho + .2, .1, alto)).crear("Pared fondo", muro, col)
    Pieza().caja((ancho + .05, medio, alto / 2), (.1, largo, alto)).crear("Pared derecha", muro, col)
    # pared izquierda con el hueco de la ventana
    v0, v1, h0, h1 = -.95, -.15, 1.75, 2.35
    p = Pieza().caja((-ancho - .05, medio, h0 / 2), (.1, largo, h0)).caja((-ancho - .05, medio, (alto + h1) / 2), (.1, largo, alto - h1))
    p.caja((-ancho - .05, (frente + v0) / 2, (h0 + h1) / 2), (.1, v0 - frente, h1 - h0))
    p.caja((-ancho - .05, (fondo + v1) / 2, (h0 + h1) / 2), (.1, fondo - v1, h1 - h0)).crear("Pared izquierda", muro, col)
    p = Pieza()
    for i in range(5):
        y = v0 + (i + .5) * (v1 - v0) / 5
        p.cano((-ancho - .05, y, h0), (-ancho - .05, y, h1), .014)
    p.crear("Barrotes ventana", hierro, col)
    # reja del frente
    p = Pieza()
    for i in range(19):
        x = -ancho + (i + .5) * 2 * ancho / 19
        p.cano((x, frente, 0), (x, frente, alto), .0125)
    for z in (.10, 1.05, 2.05):
        p.caja((0, frente, z), (2 * ancho, .012, .055))
    p.crear("Reja", hierro, col)
    # catre, colchón y manta
    p = Pieza()
    for x in (-.95, .95):
        for y in (-.12, .66):
            p.cano((x, y, 0), (x, y, .36), .018)
        p.cano((x, -.12, .34), (x, .66, .34), .015)
    p.cano((-.95, -.12, .34), (.95, -.12, .34), .015).cano((-.95, .66, .34), (.95, .66, .34), .015).crear("Catre", hierro, col)
    Pieza().caja((0, .27, .378), (1.92, .80, .070)).crear("Colchon", ruidoso("Colchon", (.27, .245, .20), .25, 9, .95), col, .025)
    Pieza().caja((.62, .27, .424), (.62, .81, .024)).crear("Manta", ruidoso("Manta", (.075, .070, .062), .3, 30, .98, .9), col, .010)
    # marcas de los días, rayadas en la pared
    p = Pieza()
    for g in range(9):
        x0, z0 = -.62 + (g % 5) * .165, 1.50 - (g // 5) * .13
        for i in range(4):
            p.caja((x0 + i * .024, fondo - .001, z0), (.0045, .003, .078))
        p.cano((x0 - .015, fondo - .001, z0 - .030), (x0 + .088, fondo - .001, z0 + .030), .0024, 6)
    p.crear("Marcas", liso("Rayas", (.42, .40, .35), .9), col)
    # el sol entra por la ventana y dibuja los barrotes
    d = bpy.data.lights.new("Sol ventana", "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 3000, (1, .84, .62), .42, .5, .045
    o = bpy.data.objects.new("Sol ventana", d)
    o.location = (-5.25, -2.27, 5.77)
    o.rotation_euler = (Vector((0, -.12, 1.12)) - o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(o)
    luz("Rebote", (.95, -.9, 1.9), (0, .3, .8), 22, .9, (.80, .82, .95), col)
    luz("Pasillo", (0, -3.2, 2.4), (0, 0, 1), 52, 1.2, (.60, .74, 1), col)
    return ((.018, .022, .030, 1),)
