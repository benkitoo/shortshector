"""Armado de tomas: trae personajes y escenarios de la biblioteca y mueve la cámara."""
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from .escena import aligerar, camara, configurar_eevee, escena_vacia, luz, poner_cielo
from .poses import colocar

BIBLIOTECA = Path(__file__).resolve().parent.parent / "biblioteca"

# archivo: (nombre dentro del archivo, escala con la que se usa)
PERSONAJES = {"joven": ("Joven", 1), "claudia": ("Claudia", .93), "claudia_adulta": ("ClaudiaAdulta", .95),
              "mayor": ("Mayor", 1), "hombre_base": ("HombreBase", 1),
              "alejandro": ("Alejandro", 1), "alejandro_rugby": ("AlejandroRugby", 1), "padre": ("Padre", .98), "madre": ("Madre", .94),
              "rugbier_uno": ("RugbierUno", 1), "rugbier_dos": ("RugbierDos", 1.02), "companero": ("Companero", 1.01), "cautiva": ("Cautiva", .93)}

# distancia a la cara, lente, cuánto se baja la mira desde la cara, apertura y ángulo hacia el costado
ENCUADRES = {"entero": (3.5, 48, .72, None, 14), "medio": (1.75, 52, .26, 4, 16), "corto": (1.15, 62, .07, 2.8, 14)}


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
        self.ficha = json.loads(col.get("ficha", '{"marcas": {}, "camaras": {}}'))
        self.encuadres = list(ENCUADRES)
        self.objetos_del_escenario, self.nombre_escenario = list(col.all_objects), nombre
        self.centro = tuple(next(iter(self.ficha["marcas"].values()))["lugar"]) if self.ficha["marcas"] else (0, 0, 0)
        return col

    def ubicar(self, archivo, marca=None, escala=None):
        """Trae un personaje y lo deja en pose sobre una marca del escenario. Devuelve (raíz, rig)."""
        marcas = self.ficha["marcas"]
        if not marcas:
            raise ValueError("Este escenario es para detalles y no tiene marcas para personajes.")
        marca = marca or next(iter(marcas))
        if marca not in marcas:
            raise ValueError(f"No existe la marca «{marca}». Opciones: {', '.join(marcas)}")
        nombre, propia = PERSONAJES[archivo]
        m = marcas[marca]
        self.centro, self.encuadres = tuple(m["lugar"]), m.get("camaras", list(ENCUADRES))
        raiz, rig = self.personaje(archivo, nombre, m["lugar"], m["giro"], escala or propia)
        colocar(raiz, rig, m)
        return raiz, rig

    def camara_lista(self, tipo="medio", rig=None, lado=1, a=1, b=None, pulso=.7):
        """Cámara ya resuelta: general o detalle (del escenario), entero, medio o corto (del personaje).

        `lado` corre la cámara a la izquierda (-1), al centro (0) o a la derecha (1) de la imagen.
        """
        fijas = self.ficha["camaras"]
        if tipo in fijas:
            c = fijas[tipo]
            return self._al_inicio(self.plano(c["desde"], c["hasta"], c["mira"], c.get("mira_hasta"), c["lente"], a=a, b=b, pulso=pulso), a)
        if tipo not in ENCUADRES:
            raise ValueError(f"No existe la cámara «{tipo}». Opciones: {', '.join([*fijas, *ENCUADRES])}")
        if rig is None:
            raise ValueError(f"La cámara «{tipo}» necesita un personaje.")
        if tipo not in self.encuadres:
            raise ValueError(f"Desde esa marca no se puede usar la cámara «{tipo}»: algo la tapa. Opciones: {', '.join([*fijas, *self.encuadres])}")
        distancia, lente, baja, foco, angulo = ENCUADRES[tipo]
        bpy.context.view_layer.update()
        cara = rig.matrix_world @ rig.pose.bones["cabeza"].matrix @ Vector((0, .10, 0))
        giro = rig.matrix_world.to_euler().z
        for grados, cerca in ((angulo * lado, 1), (0, 1), (-angulo * lado, 1), (angulo * lado, .8), (0, .8), (-angulo * lado, .8), (0, .62)):
            g = giro + math.radians(grados)
            hacia, d = Vector((math.sin(g), -math.cos(g), 0)), distancia * cerca
            mira = cara - Vector((0, 0, baja))
            desde = cara + hacia * d + Vector((0, 0, -baja * .55 + .02))
            if self._libre(desde, cara, hacia, tipo == "entero"):
                break
        return self._al_inicio(self.plano(desde, desde - hacia * d * .09, mira, mira, lente * cerca, foco, a, b, pulso), a)

    @staticmethod
    def _al_inicio(c, cuadro):
        """Deja la cámara donde empieza el plano: las luces y la lluvia se ubican a partir de ella."""
        curvas = c.animation_data.action.fcurves
        for camino in ("location", "rotation_euler"):
            setattr(c, camino, [curvas.find(camino, index=i).keyframe_points[0].co.y for i in range(3)])
        bpy.context.view_layer.update()
        return c

    def luz_de_cara(self, rig, fuerza=1.0):
        """Luz suave de relleno para que la cara se lea siempre, sobre todo de noche."""
        cara = rig.matrix_world @ rig.pose.bones["cabeza"].matrix @ Vector((0, .10, 0))
        v = self.escena.camera.matrix_world.translation - cara
        v.z = 0
        hacia = Matrix.Rotation(math.radians(-38), 3, "Z") @ v.normalized()
        oscuro = not self.nombre_escenario.endswith(("_dia", "_atardecer"))
        tono, potencia = ((.80, .87, 1), 9.0) if oscuro else ((1, .95, .88), 3.0)
        return luz("Luz de cara", cara + hacia * 1.25 + Vector((0, 0, .38)), cara, potencia * fuerza, .55, tono, self.col)

    def _libre(self, desde, cara, hacia, cuerpo=False):
        """Comprueba que nada del escenario tape la cara ni quede pegado a la cámara."""
        grafo, propios = bpy.context.evaluated_depsgraph_get(), {o.name for o in self.objetos_del_escenario}
        costado = Vector((-hacia.y, hacia.x, 0))
        for corrido in (0, -.13, .13):
            for alto in (.05, -.22, -.60, -.95) if cuerpo else (.05, -.22):
                hasta = cara + costado * corrido + Vector((0, 0, alto)) + hacia * .16
                v = hasta - desde
                toca, _, _, _, objeto, _ = self.escena.ray_cast(grafo, desde, v.normalized(), distance=v.length)
                if toca and objeto.name in propios:
                    return False
        return not self.escena.ray_cast(grafo, desde, hacia, distance=.18)[0]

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
