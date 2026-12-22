"""Expediente abierto sobre una mesa, visto desde arriba. Las fotos se agregan en cada caso."""
import bpy
import numpy as np

from ..escena import luz
from ..materiales import liso, madera, ruidoso
from .piezas import Pieza, texto


def expediente(col):
    papel, tinta = ruidoso("Papel viejo", (.52, .46, .34), .10, 9, .9, .08), liso("Tinta", (.045, .045, .055), .8)
    Pieza().caja((0, 0, -.02), (1.8, 1.8, .04)).crear("Mesa", madera("Mesa expediente", (.115, .060, .030)), col)
    carton = ruidoso("Cartulina", (.33, .205, .095), .15, 12, .9, .15)
    Pieza((-.005, 0, 0), 2).caja((0, 0, .003), (.46, .66, .006)).crear("Carpeta", carton, col, .0015)
    Pieza((-.465, .02, 0), 3).caja((0, 0, .002), (.44, .66, .004), 0).crear("Carpeta tapa", carton, col, .0015)
    for i, giro in enumerate((3.2, .8, 1.8)):
        Pieza((.004 * i, -.004 * i, .0065 + .0012 * i), giro).caja((0, 0, 0), (.40, .60, .001)).crear(f"Hoja suelta {i}", papel, col)
    # renglones de máquina, sin texto legible
    r, azar = Pieza((.008, -.008, .0098), 1.8), np.random.default_rng(4)
    for f in range(26):
        x, y = -.165, .205 - f * .0165
        while x < .15 and (f % 7 != 6 or x < -.05):
            largo = azar.uniform(.010, .045)
            r.caja((x + largo / 2, y, 0), (largo, .0030, .0004))
            x += largo + .007
    r.crear("Renglones", tinta, col)
    texto("Titulo expediente", "EXPEDIENTE", (.008, .245, .0099), .030, tinta, col, .0002, True, 1.8)
    texto("Sello", "RECONSTRUCCIÓN", (.085, -.235, .0112), .024, liso("Tinta roja", (.36, .035, .030), .8), col, .0002, True, 14)
    Pieza().cano((.30, -.20, .008), (.265, .10, .008), .0042, 8).crear("Lapicera", liso("Lapicera", (.02, .035, .09), .3), col)
    d = bpy.data.lights.new("Lampara de escritorio", "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 34, (1, .78, .52), .75, .9, .05
    o = bpy.data.objects.new("Lampara de escritorio", d)
    o.location, o.rotation_euler = (-.55, .55, 1.25), (-.40, -.40, 0)
    col.objects.link(o)
    luz("Luz fria", (1.0, -.8, .9), (0, 0, 0), 2.2, .8, (.55, .72, 1), col)
    return ((.010, .013, .017, 1),)
