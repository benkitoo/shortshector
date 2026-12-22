"""Piezas simples para armar escenarios: cajas, caños y formas torneadas."""
import math

import numpy as np
from mathutils import Matrix, Vector

from ..geometria import crear_malla


class Pieza:
    """Junta varias formas en un solo objeto, para que la escena quede liviana."""

    def __init__(self, posicion=(0, 0, 0), giro=0.0):
        self.matriz = Matrix.Translation(posicion) @ Matrix.Rotation(math.radians(giro), 4, "Z")
        self.vertices, self.caras = [], []

    def _sumar(self, vertices, caras):
        n = len(self.vertices)
        self.vertices += [self.matriz @ Vector(v) for v in vertices]
        self.caras += [tuple(i + n for i in c) for c in caras]
        return self

    def caja(self, centro, medidas, inclinacion=0.0):
        """`inclinacion` en grados, alrededor del eje X de la caja."""
        r = Matrix.Rotation(math.radians(inclinacion), 3, "X")
        v = [Vector(centro) + r @ Vector([s * m / 2 for s, m in zip(e, medidas)])
             for e in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        return self._sumar(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def cano(self, a, b, radio, lados=12):
        a, b = Vector(a), Vector(b)
        giro = (b - a).to_track_quat("Z", "Y")
        t = np.linspace(0, 2 * np.pi, lados, endpoint=False)
        aro = [giro @ Vector((radio * math.cos(x), radio * math.sin(x), 0)) for x in t]
        return self._sumar([a + p for p in aro] + [b + p for p in aro],
                           [(i, (i + 1) % lados, (i + 1) % lados + lados, i + lados) for i in range(lados)]
                           + [tuple(range(lados))[::-1], tuple(range(lados, 2 * lados))])

    def torno(self, centro, perfil, lados=32):
        """Gira un perfil [(radio, altura), ...] alrededor de un eje vertical."""
        c, n = Vector(centro), len(perfil)
        v = [c + Vector((r * math.cos(t), r * math.sin(t), z))
             for r, z in perfil for t in np.linspace(0, 2 * np.pi, lados, endpoint=False)]
        return self._sumar(v, [(i * lados + j, i * lados + (j + 1) % lados, (i + 1) * lados + (j + 1) % lados, (i + 1) * lados + j)
                               for i in range(n - 1) for j in range(lados)])

    def crear(self, nombre, material, coleccion, bisel=0.0):
        o = crear_malla(nombre, [v[:] for v in self.vertices], self.caras, material, coleccion)
        o.data.set_sharp_from_angle(angle=math.radians(35))
        if bisel:
            m = o.modifiers.new("Bisel", "BEVEL")
            m.width, m.segments, m.limit_method, m.harden_normals = bisel, 2, "ANGLE", True
        return o
