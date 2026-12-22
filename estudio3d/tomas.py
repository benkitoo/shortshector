"""Armado de tomas: trae personajes y escenarios de la biblioteca y mueve la cámara."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

from .escena import aligerar, camara, configurar_eevee, escena_vacia, poner_cielo

BIBLIOTECA = Path(__file__).resolve().parent.parent / "biblioteca"


class Toma:
    """Una toma del corto. Los cuadros van de 1 a `fin`, a 30 por segundo."""

    def __init__(self, segundos_inicio, segundos_fin):
        self.inicio = segundos_inicio
        self.fin = round(segundos_fin * 30) - round(segundos_inicio * 30)
        self.escena = escena_vacia()
        configurar_eevee(self.escena)
        self.escena.frame_start, self.escena.frame_end = 1, self.fin
        self.col = bpy.data.collections.new("Toma")
        self.escena.collection.children.link(self.col)

    def cuadro(self, segundo):
        """Cuadro de la toma que corresponde a un segundo del video final."""
        return round(segundo * 30) - round(self.inicio * 30) + 1

    def _traer(self, archivo, nombre):
        with bpy.data.libraries.load(str(BIBLIOTECA / archivo)) as (_, destino):
            destino.collections = [nombre]
        self.escena.collection.children.link(destino.collections[0])
        return destino.collections[0]

    def escenario(self, nombre):
        col = self._traer(f"escenarios/{nombre}.blend", nombre)
        c = list(col.get("cielo", (.010, .013, .017, 1)))
        poner_cielo(self.escena, *[c[i:i + 4] for i in range(0, len(c), 4)])
        return col

    def personaje(self, archivo, nombre, lugar=(0, 0, 0), giro=0, escala=1):
        """Devuelve (raíz, rig) del personaje ya ubicado."""
        col = self._traer(f"personajes/{archivo}_rig.blend", nombre)
        raiz = next(o for o in col.all_objects if o.name.startswith(f"{nombre}_Raiz"))
        rig = next(o for o in raiz.children if o.type == "ARMATURE")
        raiz.location, raiz.rotation_euler, raiz.scale = lugar, (0, 0, math.radians(giro)), (escala,) * 3
        aligerar(self.escena, raiz)
        bpy.context.view_layer.update()
        return raiz, rig

    def plano(self, desde, hasta, mira_desde, mira_hasta=None, lente=50, enfoque=None, a=1, b=None, pulso=1.0):
        """Plano con la cámara moviéndose de `desde` a `hasta` entre los cuadros a y b. El corte se hace en a."""
        b, mira_hasta = b or self.fin, mira_hasta or mira_desde
        c = camara(f"Camara {a}", desde, mira_desde, lente, self.col, enfoque)
        for cuadro, lugar, mira in ((a, desde, mira_desde), (b, hasta, mira_hasta)):
            v = Vector(mira) - Vector(lugar)
            c.location, c.rotation_euler = lugar, v.to_track_quat("-Z", "Y").to_euler()
            c.keyframe_insert("location", frame=cuadro)
            c.keyframe_insert("rotation_euler", frame=cuadro)
            if enfoque:
                c.data.dof.focus_distance = v.length - min(.09, v.length * .05)   # apenas adelante: la cara, no la nuca
                c.data.dof.keyframe_insert("focus_distance", frame=cuadro)
        for bloque in (c, c.data):
            for f in bloque.animation_data.action.fcurves if bloque.animation_data else ():
                for k in f.keyframe_points:
                    k.interpolation = "LINEAR"
                if pulso and f.data_path == "rotation_euler":      # pulso de cámara en mano, apenas perceptible
                    m = f.modifiers.new("NOISE")
                    m.scale, m.strength, m.phase = 48, .0055 * pulso, 11 + 7 * f.array_index + a
        self.escena.timeline_markers.new(f"plano {a}", frame=a).camera = c
        if a == 1:
            self.escena.camera = c
        return c


def animar(objeto, camino, *claves, indice=-1, interpolacion="BEZIER"):
    """Marca un valor en varios cuadros: animar(luz.data, "energy", (1, 95), (40, 0))."""
    for cuadro, valor in claves:
        if indice >= 0:
            getattr(objeto, camino)[indice] = valor
        else:
            setattr(objeto, camino, valor)
        objeto.keyframe_insert(camino, index=indice, frame=cuadro)
    bloque = objeto.id_data                       # un nodo guarda su animación en el árbol que lo contiene
    ruta = camino if bloque == objeto else objeto.path_from_id(camino)
    for f in bloque.animation_data.action.fcurves:
        if f.data_path == ruta and indice in (-1, f.array_index):
            for k in f.keyframe_points:
                k.interpolation = interpolacion
                k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
            f.update()
