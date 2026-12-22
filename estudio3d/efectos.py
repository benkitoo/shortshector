"""Efectos listos para sumar a cualquier toma. Livianos: mallas simples y luces animadas, sin simulaciones."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from .escena import luz
from .escenarios.comunes import auto, foco
from .escenarios.medianera import HUECO
from .escenarios.piezas import Pieza, texto
from .geometria import crear_malla
from .materiales import liso, luminoso
from .tomas import animar

LUCES = ("Luz tubo", "Luz foco", "Luz farol", "Luz velador", "Luz TV")
BRILLOS = ("Tubo", "Foco", "Farol", "Velador pantalla", "Pantalla")


def _exterior(t, efecto):
    if not t.ficha.get("exterior"):
        raise ValueError(f"El efecto «{efecto}» es para exteriores.")


def _encendidas(t):
    return [o for o in t.objetos_del_escenario if o.type == "LIGHT" and o.name.startswith(LUCES)]


def _emisiones(t):
    """Fuerza de brillo de tubos, focos y faroles. Copia el material para no tocar otros objetos."""
    salida = []
    for o in t.objetos_del_escenario:
        if o.type != "MESH" or o.name.split(".")[0] not in BRILLOS or not o.data.materials:
            continue
        m = o.data.materials[0] = o.data.materials[0].copy()
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0:
                salida.append((n.inputs["Emission Strength"], n.inputs["Emission Strength"].default_value))
    return salida


def _en_escalones(t, pasos):
    """Aplica [(cuadro, factor 0 a 1), ...] a las luces artificiales del lugar."""
    luces, brillos = _encendidas(t), _emisiones(t)
    if not luces:
        raise ValueError("Este escenario no tiene lámparas prendidas. Probá con la versión de noche.")
    for o in luces:
        e = o.data.energy
        animar(o.data, "energy", *[(c, e * f) for c, f in pasos], interpolacion="CONSTANT")
    for entrada, e in brillos:
        animar(entrada, "default_value", *[(c, e * max(f, .015)) for c, f in pasos], interpolacion="CONSTANT")


def parpadeo(t):
    """La luz del lugar falla: baja un instante cada tanto. Nunca más de tres destellos por segundo."""
    azar, pasos, c = np.random.default_rng(4), [(1, 1)], 16
    while c < t.fin:
        pasos += [(c, .25), (c + 3, 1)]
        if azar.random() < .5:
            pasos += [(c + 14, .08), (c + 19, 1)]
        c += int(azar.integers(34, 62))
    _en_escalones(t, pasos)


def apagon(t):
    """Se corta la luz cerca del final."""
    corte = max(2, round(t.fin * .72))
    _en_escalones(t, [(1, 1), (corte - 9, .35), (corte - 6, 1), (corte, 0)])


def sirenas(t):
    """Reflejos rojos y azules que giran, como si hubiera un patrullero detrás de la cámara."""
    creadas = []
    for tono, x in (((.05, .14, 1), -3.0), ((1, .035, .02), 3.0)):
        frente = Vector(t.centro) + Vector((x, -3.6, 1.5))
        if t.ficha.get("exterior"):
            potencia = 260
        else:                                      # en interiores entra desde cerca de la cámara
            frente, potencia = Vector(t.centro) + Vector((x * .42, -2.3, 1.5)), 60
        creadas.append(luz("Reflejo sirena", frente, Vector(t.centro) + Vector((0, 0, 1.1)), potencia, .5, tono, t.col))
    _alternar(t, [creadas[0].data], [creadas[1].data])


def _alternar(t, azules, rojas, brillos=((), ())):
    """Alterna dos grupos, con un ciclo de 0,8 segundos."""
    for grupo, desfase in ((azules, 0), (rojas, 12)):
        for d in grupo:
            e = d.energy
            animar(d, "energy", *[(c + k, e * f) for c in range(1 - 24 + desfase, t.fin + 24, 24) for k, f in ((0, 0), (5, 1), (10, 0))])
    for grupo, desfase in ((brillos[0], 0), (brillos[1], 12)):
        for entrada in grupo:
            e = entrada.default_value
            animar(entrada, "default_value", *[(c + k, e * f) for c in range(1 - 24 + desfase, t.fin + 24, 24) for k, f in ((0, .05), (5, 1), (10, .05))])


def patrullero(t):
    """Suma un patrullero con las balizas prendidas en el lugar previsto del escenario."""
    if "patrullero" not in t.ficha:
        raise ValueError("Este escenario no tiene lugar para un patrullero.")
    x, y, giro = t.ficha["patrullero"]
    piso = -.14 if t.nombre_escenario.startswith(("calle", "parada")) else 0
    antes = set(t.col.objects)
    auto(t.col, "Patrullero", x, y, giro, (.030, .042, .075), luces=True, patrullero=True)
    nuevos = [o for o in t.col.objects if o not in antes]
    for o in nuevos:
        o.location.z += piso
    def entradas(nombre):
        return [n.inputs["Emission Strength"] for o in nuevos if o.name.startswith(nombre) for n in o.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
    _alternar(t, [o.data for o in nuevos if o.name.startswith("Luz sirena azul")], [o.data for o in nuevos if o.name.startswith("Luz sirena roja")],
              (entradas("Sirena azul"), entradas("Sirena roja")))


def lluvia(t):
    """Lluvia con el piso mojado. No cae debajo de los techos."""
    _exterior(t, "lluvia")
    azar, n, alto, (cx, cy, _) = np.random.default_rng(7), 2600, 6.0, t.centro
    x, y, z = azar.uniform(-4.5, 4.5, n) + cx, azar.uniform(-7, 7, n) + cy, azar.uniform(0, alto, n)
    libre = np.ones(n, bool)
    for x0, x1, y0, y1 in t.ficha.get("techos", ()):
        libre &= ~((x > x0) & (x < x1) & (y > y0) & (y < y1))
    c = t.escena.camera.matrix_world.translation      # ni pegadas al lente ni atravesando al personaje
    libre &= (np.hypot(x - c.x, y - c.y) > 1.45) & (np.hypot(x - cx, y - cy) > .42)
    x, y, z = x[libre], y[libre], z[libre]
    largo, medio = azar.uniform(.16, .34, len(x)), .0016
    v = []
    for piso in (0, alto):                          # dos tramos iguales: al bajar uno, el otro ocupa su lugar
        for px, py, pz, h in zip(x, y, z, largo):
            v += [(px - medio, py, pz + piso), (px + medio, py, pz + piso), (px + medio + .012, py, pz + piso + h), (px - medio + .012, py, pz + piso + h)]
    dia = t.nombre_escenario.endswith("_dia")
    gotas = crear_malla("Lluvia", np.array(v), np.arange(len(v)).reshape(-1, 4).tolist(), luminoso("Gotas", (.62, .72, .85), .55 if dia else .20), t.col)
    gotas.visible_shadow = False
    vuelta = 21                                     # cuadros por tramo: unos 8,5 m/s
    animar(gotas, "location", *[(c, 0 if k % 2 == 0 else -alto) for k, c in enumerate((1, 1 + vuelta))], indice=2, interpolacion="LINEAR")
    f = next(f for f in gotas.animation_data.action.fcurves if f.array_index == 2)
    f.modifiers.new("CYCLES")
    for o in t.objetos_del_escenario:               # cielo cubierto: casi sin sol y con menos color
        if o.type == "LIGHT" and o.name.startswith("Sol"):
            o.data.energy *= .12
    for nodo in t.escena.world.node_tree.nodes:
        if nodo.type == "VALTORGB" and not t.nombre_escenario.endswith("_noche"):
            for e in nodo.color_ramp.elements:
                gris = sum(e.color[:3]) / 3
                e.color = [.25 * v + .75 * gris for v in e.color[:3]] + [1]
    for o in t.objetos_del_escenario:               # piso mojado
        if o.type == "MESH" and o.name.split(".")[0] in ("Calle", "Vereda", "Ruta", "Playa", "Cordon", "Piso", "Sendero") and o.data.materials:
            m = o.data.materials[0] = o.data.materials[0].copy()
            for nodo in m.node_tree.nodes:
                if nodo.type == "BSDF_PRINCIPLED":
                    for enlace in list(nodo.inputs["Roughness"].links):
                        m.node_tree.links.remove(enlace)
                    nodo.inputs["Roughness"].default_value = .24


def _niebla(t, color, desde, hasta, tope):
    e = t.escena
    if e.world is None:
        e.world = bpy.data.worlds.new("Mundo")
    e.world.mist_settings.start, e.world.mist_settings.depth, e.world.mist_settings.falloff = desde, hasta - desde, "LINEAR"
    e.view_layers[0].use_pass_mist = True
    e.use_nodes = True
    nodos, unir = e.node_tree.nodes, e.node_tree.links.new
    nodos.clear()
    capas, mezcla, salida = nodos.new("CompositorNodeRLayers"), nodos.new("CompositorNodeMixRGB"), nodos.new("CompositorNodeComposite")
    fuerza = nodos.new("CompositorNodeMath")
    fuerza.operation, fuerza.inputs[1].default_value = "MULTIPLY", tope
    unir(capas.outputs["Mist"], fuerza.inputs[0])
    unir(fuerza.outputs[0], mezcla.inputs[0])
    unir(capas.outputs["Image"], mezcla.inputs[1])
    mezcla.inputs[2].default_value = (*color, 1)
    unir(mezcla.outputs[0], salida.inputs[0])


def niebla(t):
    """Niebla que tapa de a poco lo que está lejos."""
    _exterior(t, "niebla")
    momento = t.nombre_escenario.rsplit("_", 1)[-1]
    color = {"noche": (.040, .052, .080), "atardecer": (.40, .27, .20)}.get(momento, (.40, .42, .43))
    _niebla(t, color, 2.5, 24 if momento == "noche" else 17, .72 if momento == "noche" else .88)


def polvo(t):
    """Partículas que flotan en el aire, para interiores con una luz marcada."""
    azar, n, (cx, cy, _) = np.random.default_rng(12), 170, t.centro
    p = np.stack([azar.uniform(-1.5, 1.5, n) + cx, azar.uniform(-2.0, 1.0, n) + cy, azar.uniform(.4, 2.3, n)], 1)
    r = azar.uniform(.0014, .0032, n)
    v, c = [], []
    for (x, y, z), s in zip(p, r):
        b = len(v)
        v += [(x + s, y, z), (x - s, y, z), (x, y + s, z), (x, y - s, z), (x, y, z + s), (x, y, z - s)]
        c += [(b + i, b + j, b + k) for i, j, k in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    o = crear_malla("Polvo", np.array(v), c, luminoso("Polvo", (1, .90, .75), .35), t.col)
    o.visible_shadow = False
    for eje, cuanto in ((0, .10), (1, .06), (2, -.09)):
        animar(o, "location", (1, 0), (max(t.fin, 2), cuanto * t.fin / 150), indice=eje, interpolacion="LINEAR")


def linterna(t):
    """Haz de linterna que barre el lugar desde la cámara, como si quien filma estuviera buscando."""
    c, rig = t.escena.camera, next((o for o in t.escena.objects if o.type == "ARMATURE"), None)
    desde = c.matrix_world.translation + Vector((.12, .05, -.16))
    destino = desde + c.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    if rig:
        destino = rig.matrix_world @ rig.pose.bones["cabeza"].matrix @ Vector((0, .02, 0))
    distancia = max(1.0, math.hypot(desde.x - t.centro[0], desde.y - t.centro[1]))
    # la potencia acompaña a la distancia, así no quema las caras de cerca ni se pierde de lejos
    o = foco("Linterna", desde, destino, (42 if rig else 150) * distancia ** 2, 26, (.90, .95, 1), t.col, .35, .015)
    base, barrido = o.rotation_euler.copy(), 4 if rig else 11
    pasos = max(2, round(t.fin / 48))
    azar = np.random.default_rng(3)
    for k in range(pasos + 1):
        cuadro, final = 1 + round(k * (t.fin - 1) / pasos), k == pasos
        sube, gira = (0, 0) if final else (azar.uniform(-2, 2), barrido if k % 2 else -barrido)
        o.rotation_euler = (base.x + math.radians(sube), base.y, base.z + math.radians(gira))
        o.keyframe_insert("rotation_euler", frame=cuadro)


def relampago(t):
    """Uno o dos relámpagos por toma. El cielo y el lugar se iluminan un instante."""
    _exterior(t, "relampago")
    x, y, z = t.centro
    d = luz("Relampago", (x - 5, y - 4, 9), (x, y, 1), 1, 4, (.72, .82, 1), t.col).data
    fondo = t.escena.world.node_tree.nodes["Background"].inputs[1]
    for objeto, camino, base, pico in ((d, "energy", 0, 4200), (fondo, "default_value", 1, 5)):
        claves = [(1, base)]
        for c in ([round(t.fin * .3)] if t.fin < 150 else [round(t.fin * .25), round(t.fin * .72)]):
            claves += [(c, base), (c + 1, pico), (c + 4, base + (pico - base) * .22), (c + 7, base + (pico - base) * .5), (c + 16, base)]
        animar(objeto, camino, *claves, interpolacion="LINEAR")


def cinta(t):
    """Cinta de «NO PASAR» delante del personaje, atada a dos postes."""
    x, y, z = t.centro
    y, z, medio, alto = y - .62, z + .93, 1.55, .075
    n = 24
    def punto(k):
        u = k / n * 2 - 1
        return Vector((x + u * medio, y, z - .07 * (1 - u * u)))
    v, c = [], []
    for k in range(n + 1):
        p = punto(k)
        v += [p - Vector((0, 0, alto / 2)), p + Vector((0, 0, alto / 2))]
    c = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)]
    crear_malla("Cinta", np.array([tuple(p) for p in v]), c, liso("Cinta amarilla", (.62, .42, .015), .45), t.col)
    negro = liso("Cinta letras", (.012, .012, .012), .5)
    for i, k in enumerate((3, 9, 15, 21)):
        p, q = punto(k - 1), punto(k + 1)
        o = texto(f"Cinta texto {i}", "NO PASAR", (p + q) / 2 + Vector((0, -.004, 0)), .050, negro, t.col, .0004)
        if o:
            o.rotation_euler = (Matrix.Rotation(-math.atan2(q.z - p.z, q.x - p.x), 3, "Y") @ o.rotation_euler.to_matrix()).to_euler()
    p = Pieza()
    for s in (-1, 1):
        p.cano((x + s * medio, y, t.centro[2]), (x + s * medio, y, z + .12), .018, 12).cano((x + s * medio, y, t.centro[2]), (x + s * medio, y, t.centro[2] + .03), .14, 20)
    p.crear("Cinta postes", liso("Poste cinta", (.42, .09, .03), .5), t.col)


EFECTOS = {f.__name__: f for f in (lluvia, niebla, relampago, sirenas, patrullero, parpadeo, apagon, linterna, polvo, cinta)}


def aplicar(t, *nombres):
    """Suma efectos por nombre. La cámara tiene que estar puesta."""
    for nombre in nombres:
        if nombre not in EFECTOS:
            raise ValueError(f"No existe el efecto «{nombre}». Opciones: {', '.join(EFECTOS)}")
        EFECTOS[nombre](t)


def desmoronar(t, inicio, dura=48):
    """Los terrones de `obra_medianera` ceden, caen y ruedan hasta quedar apilados. Primero el borde, después el resto."""
    azar = np.random.default_rng(21)
    terrones = sorted((o for o in t.objetos_del_escenario if o.name.startswith("Terron")), key=lambda o: o.location.y - .5 * o.location.z)
    apilados = []
    for i, o in enumerate(terrones):
        p0, giro, u = o.location.copy(), Vector(o.rotation_euler), i / len(terrones)
        radio = max(o.dimensions) / 2
        # unos pocos avisan antes; el grueso cae junto
        sale = inicio + (i * 5 if i < 4 else 24 + round((u ** 1.5) * dura * .55 + azar.uniform(0, 5)))
        mejor = None
        for _ in range(45):                                        # el lugar más bajo, sin alejarse de más
            x, y = HUECO[0] + azar.normal(0, .27), 1.70 - abs(azar.normal(0, .30))
            z = radio * .55
            for ox, oy, oz, r in apilados:
                d2, s = (x - ox) ** 2 + (y - oy) ** 2, (radio + r) * .70
                if d2 < s * s:
                    z = max(z, oz + math.sqrt(s * s - d2))
            costo = z + .22 * math.hypot(x - HUECO[0], y - 1.62)
            if mejor is None or costo < mejor[0]:
                mejor = (costo, x, y, z)
        _, x, y, z = mejor
        apilados.append((x, y, z, radio))
        cae = max(5, round(30 * math.sqrt(2 * max(p0.z - z, .03) / 9.8) * 1.25))
        rueda = int(azar.integers(5, 13))
        corto = Vector((p0.x + (x - p0.x) * .72, p0.y + (y - p0.y) * .72, z))
        vuelta = Vector(azar.uniform(-1, 1, 3)) * (1.6 + 1.5 * (1 - u)) + Vector((1.5, 0, 0))
        o.keyframe_insert("location", frame=sale)
        o.keyframe_insert("rotation_euler", frame=sale)
        for c in range(1, cae + rueda + 1):
            if c <= cae:
                s = c / cae
                lugar = Vector((p0.x + (corto.x - p0.x) * s, p0.y + (corto.y - p0.y) * s, p0.z + (z - p0.z) * s * s))
                g = .75 * s
            else:
                s = 1 - (1 - (c - cae) / rueda) ** 2
                lugar, g = corto.lerp(Vector((x, y, z)), s), .75 + .25 * s
            o.location, o.rotation_euler = lugar, giro + vuelta * g
            o.keyframe_insert("location", frame=sale + c)
            o.keyframe_insert("rotation_euler", frame=sale + c)
        for f in o.animation_data.action.fcurves:
            for k in f.keyframe_points:
                k.interpolation = "LINEAR"
