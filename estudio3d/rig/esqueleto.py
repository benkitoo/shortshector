"""Esqueleto: posición de las articulaciones, huesos, IK y formas de los controles.

Los nombres terminan en .L y .R, como espera Blender para copiar poses en espejo.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

from ..personaje.cabeza import centro_ojo
from ..personaje.constructor import matriz_cabeza
from ..personaje.manos import DEDOS, _dedo, _local

CENTRO = {                       # hueso: (inicio, fin, padre)
    "maestro": ((0, 0, 0), (0, .30, 0), None),
    "pelvis": ((0, .012, .930), (0, .012, 1.030), "maestro"),
    "columna1": ((0, .012, 1.030), (0, .010, 1.150), "pelvis"),
    "columna2": ((0, .010, 1.150), (0, .014, 1.280), "columna1"),
    "pecho": ((0, .014, 1.280), (0, .030, 1.460), "columna2"),
    "cuello": ((0, .030, 1.460), (0, .022, 1.555), "pecho"),
    "cabeza": ((0, .022, 1.555), (0, .012, 1.840), "cuello")}
LADO = {                         # lado izquierdo; el derecho se obtiene en espejo
    "clavicula": ((.025, .012, 1.430), (.168, .018, 1.395), "pecho"),
    "brazo": ((.168, .018, 1.395), (.246, .021, 1.165), "clavicula"),
    "antebrazo": ((.246, .021, 1.165), (.2825, -.021, .908), "brazo"),
    "mano": ((.2825, -.021, .908), tuple(_local(0, .090, 0)), "antebrazo"),
    "muslo": ((.092, .012, .885), (.107, -.003, .500), "pelvis"),
    "pantorrilla": ((.107, -.003, .500), (.116, .022, .105), "muslo"),
    "pie": ((.116, .022, .105), (.117, -.110, .032), "pantorrilla"),
    "puntera": ((.117, -.110, .032), (.117, -.195, .026), "pie")}
# extremidad: (hueso alto, hueso bajo, punta, control, polo, encendido por defecto)
IK = {"pierna": ("muslo", "pantorrilla", "pie", "pie_ik", "rodilla_polo", 1.0),
      "brazo": ("brazo", "antebrazo", "mano", "mano_ik", "codo_polo", 0.0)}


def huesos_dedos(robustez):
    """Tres falanges por dedo, calculadas con las mismas curvas que la malla."""
    huesos = {}
    for nombre, (adelante, largo, radio, curva) in DEDOS.items():
        adelante = adelante * (1 + (robustez - 1) * .9)
        puntos, _, _ = _dedo(adelante, .088 - abs(adelante - .008) * .22, largo, radio * robustez, curva)
        puntos = [p[:3] for p in puntos]
        for i in range(3):
            padre = "mano" if i == 0 else f"{nombre.lower()}{i}"
            huesos[f"{nombre.lower()}{i + 1}"] = (puntos[i], puntos[i + 1], padre)
    pulgar = [tuple(_local(*p)) for p in ((.016, .016, -.006), (.036, .038, -.012), (.0480, .066, -.017), (.0520, .096, -.022))]
    for i in range(3):
        huesos[f"pulgar{i + 1}"] = (pulgar[i], pulgar[i + 1], "mano" if i == 0 else f"pulgar{i}")
    return huesos


def articulaciones(config):
    """Todos los huesos que deforman, con el lado derecho incluido."""
    lado = LADO | huesos_dedos(config.get("robustez_manos", 1.0))
    todo = {n: (Vector(a), Vector(b), p) for n, (a, b, p) in CENTRO.items()}
    for sufijo, s in ((".L", 1), (".R", -1)):
        for n, (a, b, p) in lado.items():
            todo[n + sufijo] = (Vector((a[0] * s, *a[1:])), Vector((b[0] * s, *b[1:])), p if p in CENTRO else p + sufijo)
    return todo


def _angulo_polo(alto, bajo, polo):
    normal = (bajo.tail - alto.head).cross(polo - alto.head)
    plano = normal.cross(alto.tail - alto.head)
    angulo = alto.x_axis.angle(plano)
    return -angulo if alto.x_axis.cross(plano).angle(alto.tail - alto.head) < 1 else angulo


def _formas():
    """Dibujos livianos para reconocer cada control en la vista 3D."""
    col = bpy.data.collections.new("Rig_formas")
    t = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    circulo = np.stack([np.cos(t), t * 0, np.sin(t)], 1)
    rombo = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)])
    caja = np.array([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)])
    formas = {}
    for nombre, p in (("circulo", circulo), ("rombo", rombo), ("caja", caja)):
        m = bpy.data.meshes.new(f"Forma_{nombre}")
        m.from_pydata(p.tolist(), [(i, (i + 1) % len(p)) for i in range(len(p))], [])
        formas[nombre] = bpy.data.objects.new(f"Forma_{nombre}", m)
        col.objects.link(formas[nombre])
    return formas


def _manejar(destino, propiedad, raiz, clave):
    d = destino.driver_add(propiedad).driver
    d.type = "SUM"
    v = d.variables.new()
    v.targets[0].id, v.targets[0].data_path = raiz, f'["{clave}"]'


def crear_esqueleto(config, craneo, raiz, coleccion, controles_cara):
    """Crea la armadura. `controles_cara` es {nombre: posición} de los controles faciales."""
    datos = bpy.data.armatures.new(f"{config['nombre']}_Rig")
    rig = bpy.data.objects.new(datos.name, datos)
    coleccion.objects.link(rig)
    rig.parent = raiz
    rig.show_in_front, datos.display_type = True, "WIRE"
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = datos.edit_bones

    def hueso(nombre, a, b, padre, deforma, frente=(0, -1, 0)):
        h = eb.new(nombre)
        h.head, h.tail, h.use_deform = a, b, deforma
        h.parent = eb[padre] if padre else None
        h.align_roll(Vector(frente))
        return h

    dedos = tuple(n.lower() for n in DEDOS) + ("pulgar",)
    todo = articulaciones(config)
    for n, (a, b, padre) in todo.items():
        frente = (0, 0, 1) if n == "maestro" or n.startswith(("pie", "puntera")) else (0, -1, 0)
        if n.startswith(dedos):      # eje X = eje de flexión del dedo
            frente = (1 if n.endswith("L") else -1, 0, 0)
        h = hueso(n, a, b, padre, n != "maestro", frente)
        h.use_connect = bool(padre) and (todo[padre][1] - a).length < 1e-6 and n != "pelvis"

    polos = {}
    for alto, bajo, punta, control, polo, _ in IK.values():
        for s in (".L", ".R"):
            c = hueso(control + s, eb[punta + s].head, eb[punta + s].tail, "maestro", False)
            c.roll = eb[punta + s].roll
            a, m, f = eb[alto + s].head, eb[bajo + s].head, eb[bajo + s].tail
            linea = (f - a).normalized()
            p = m + ((m - a) - linea * (m - a).dot(linea)).normalized() * .40
            hueso(polo + s, p, p + Vector((0, 0, .06)), "maestro", False)
            polos[bajo + s] = _angulo_polo(eb[alto + s], eb[bajo + s], p)

    m = matriz_cabeza(config.get("escala_cabeza", 1.0))
    ojo = m @ Vector(centro_ojo(craneo))
    adelante = Vector((0, -.60, 0))
    hueso("mirada", Vector((0, *ojo[1:])) + adelante, Vector((0, *ojo[1:])) + adelante + Vector((0, 0, .05)), "cabeza", False)
    for s, signo in ((".L", 1), (".R", -1)):
        c = Vector((ojo.x * signo, ojo.y, ojo.z))
        hueso("mirada" + s, c + adelante, c + adelante + Vector((0, 0, .03)), "mirada", False)
        hueso("ojo" + s, c, c + Vector((0, -.03, 0)), "cabeza", True, (0, 0, 1))
    for n, p in controles_cara.items():
        p = m @ Vector(p)
        h = hueso(n, p, p + Vector((0, 0, .012)), "cabeza", False)
        h.roll = 0
    bpy.ops.object.mode_set(mode="OBJECT")

    formas, pb = _formas(), rig.pose.bones
    grupos = {g: datos.collections.new(g) for g in ("Cuerpo", "IK", "Dedos", "Cara", "Interno")}
    for h in pb:
        h.rotation_mode = "XYZ"
        n = h.name.split(".")[0]
        if n in controles_cara or h.name in controles_cara or n == "mirada":
            g, forma, tam, color = "Cara", "circulo", .0045, "THEME09"
            if h.name == "mirada":
                tam = .05
            elif n == "mirada":
                tam = .018
        elif n.endswith(("_ik", "_polo")):
            g, forma, tam, color = "IK", ("caja", "rombo")[n.endswith("polo")], (.075, .03)[n.endswith("polo")], "THEME01"
        elif n.startswith(dedos):
            g, forma, tam, color = "Dedos", "circulo", .014, "THEME04"
        elif n == "ojo":
            g, forma, tam, color = "Interno", "circulo", .01, "DEFAULT"
        else:
            tam = {"maestro": .40, "pelvis": .24, "columna1": .20, "columna2": .22, "pecho": .24, "cuello": .10,
                   "cabeza": .16, "muslo": .12, "pantorrilla": .09, "brazo": .085, "antebrazo": .07}.get(n, .06)
            g, forma, color = "Cuerpo", "circulo", "THEME03"
        grupos[g].assign(h)
        h.custom_shape, h.use_custom_shape_bone_size = formas[forma], False
        h.custom_shape_scale_xyz = (tam,) * 3
        if g == "Cara":                       # de frente a la cámara
            h.custom_shape_rotation_euler.x = math.pi / 2
        elif n == "maestro":
            h.custom_shape_rotation_euler.x = math.pi / 2
        h.color.palette = color
        if n not in ("maestro", "pelvis") and g in ("Cuerpo", "Dedos"):
            h.lock_location = (True,) * 3
    grupos["Interno"].is_visible = False

    for tipo, (alto, bajo, punta, control, polo, valor) in IK.items():
        for s in (".L", ".R"):
            clave = f"ik_{tipo}{s.replace('.', '_')}"
            raiz[clave] = valor
            raiz.id_properties_ui(clave).update(min=0.0, max=1.0, description="0 = rotar huesos, 1 = mover el extremo")
            c = pb[bajo + s].constraints.new("IK")
            c.target, c.subtarget, c.pole_target, c.pole_subtarget = rig, control + s, rig, polo + s
            c.chain_count, c.pole_angle, c.use_stretch = 2, polos[bajo + s], False
            _manejar(c, "influence", raiz, clave)
            r = pb[punta + s].constraints.new("COPY_ROTATION")
            r.target, r.subtarget = rig, control + s
            _manejar(r, "influence", raiz, clave)
    for s in (".L", ".R"):
        c = pb["ojo" + s].constraints.new("DAMPED_TRACK")
        c.target, c.subtarget, c.track_axis = rig, "mirada" + s, "TRACK_Y"
    return rig
