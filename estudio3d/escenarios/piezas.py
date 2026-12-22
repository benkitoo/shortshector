"""Piezas simples para armar escenarios: cajas, caños y formas torneadas."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from ..geometria import crear_malla
from ..materiales import imagen_impresa, ruidoso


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


def hojear(nombre, copas, cantidad, color, coleccion, hoja=.075):
    """Follaje hecho de hojas sueltas. `copas` son esferas (x, y, z, radio)."""
    rng = np.random.default_rng(len(nombre) + cantidad)
    c = np.array(copas)[rng.integers(0, len(copas), cantidad)]
    d = rng.normal(size=(cantidad, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    centro = c[:, :3] + d * c[:, 3:] * rng.uniform(.55, 1.08, (cantidad, 1))
    u = rng.normal(size=(cantidad, 3))
    u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(u, d + .4 * rng.normal(size=(cantidad, 3)))
    v /= np.linalg.norm(v, axis=1)[:, None]
    u, v = u * hoja, v * hoja * .45
    puntos = np.stack([centro - u, centro - v, centro + u, centro + v], axis=1).reshape(-1, 3)
    return crear_malla(nombre, puntos.tolist(), np.arange(cantidad * 4).reshape(-1, 4).tolist(),
                       ruidoso(f"Hojas {nombre}", color, .7, 3, .55, 0), coleccion)


def texto(nombre, contenido, posicion, alto, material, coleccion, grosor=.002, acostado=False, giro=0.0):
    """Texto como malla. Parado mira hacia -Y; acostado, hacia arriba."""
    curva = bpy.data.curves.new(nombre, "FONT")
    curva.body, curva.size, curva.extrude = contenido, alto, grosor
    curva.align_x, curva.align_y, curva.resolution_u = "CENTER", "CENTER", 3
    temporal = bpy.data.objects.new("temporal", curva)
    coleccion.objects.link(temporal)
    malla = bpy.data.meshes.new_from_object(temporal.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(temporal)
    bpy.data.curves.remove(curva)
    malla.name = nombre
    malla.materials.clear()
    malla.materials.append(material)
    o = bpy.data.objects.new(nombre, malla)
    o.location = posicion
    o.rotation_euler = (0 if acostado else math.pi / 2, 0, math.radians(giro))
    coleccion.objects.link(o)
    return o


def foto(nombre, ruta, posicion, ancho, alto, coleccion, giro=0.0):
    """Foto impresa, acostada sobre una mesa."""
    malla = bpy.data.meshes.new(nombre)
    a, b = ancho / 2, alto / 2
    malla.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [], [(0, 1, 2, 3)])
    malla.uv_layers.new(name="UVMap").data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1))
    malla.materials.append(imagen_impresa(nombre, ruta))
    o = bpy.data.objects.new(nombre, malla)
    o.location, o.rotation_euler = posicion, (0, 0, math.radians(giro))
    coleccion.objects.link(o)
    return o
