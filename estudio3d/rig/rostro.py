"""Controles faciales independientes.

Cada control es un hueso que se mueve sobre la cara. Un driver sin Python
convierte ese movimiento en una shape key, separada por lado cuando corresponde.
"""
import numpy as np

from ..geometria import suave
from ..personaje.cabeza import BOCA, CEJA, MEDIA_BOCA, OJO, centro_ojo, vertices_del_rostro
from ..personaje.constructor import matriz_cabeza

CM = .01
# shape key: (gesto, control, eje, distancia para llegar a 1, mínimo). El eje X de .R se invierte.
GESTOS = {
    "ceja_int": (dict(ceja_int=.0090), "ceja_int*", "Y", CM, -1),
    "ceja_ext": (dict(ceja_ext=.0085), "ceja_ext*", "Y", CM, -1),
    "ceja_junta": (dict(ceja_junta=.0050, entrecejo=.8), "ceja_int*", "X", -.006, 0),
    "frente": (dict(frente=.8), "ceja_int*", "Y", CM, 0),
    "parpado_abre": (dict(parpado_sup=.70), "parpado_sup*", "Y", CM, 0),
    "parpado_cierra": (dict(parpado_sup=-1.86), "parpado_sup*", "Y", -CM, 0),
    "parpado_inf": (dict(parpado_inf=-.55), "parpado_inf*", "Y", CM, -.4),
    "comisura": (dict(comisura=.0065), "comisura*", "Y", CM, -1),
    "boca_ancho": (dict(boca_ancho=.0060), "comisura*", "X", CM, -1),
    "mandibula": (dict(mandibula=.0190), "mandibula", "Y", -.02, 0),
}
# recorrido permitido de cada control: (x mín, x máx, y mín, y máx) en el lado izquierdo
LIMITES = {"ceja_int": (-.006, 0, -CM, CM), "ceja_ext": (0, 0, -CM, CM), "parpado_sup": (0, 0, -CM, CM),
           "parpado_inf": (0, 0, -.004, CM), "comisura": (-CM, CM, -CM, CM), "mandibula": (0, 0, -.02, 0)}


def posiciones(craneo):
    """Lugar de cada control, unos milímetros delante de la piel."""
    ojo = centro_ojo(craneo)
    puntos = {"ceja_int": (.0150, CEJA + .011), "ceja_ext": (.0500, CEJA + .009),
              "parpado_sup": (ojo[0], OJO + .010), "parpado_inf": (ojo[0], OJO - .012),
              "comisura": (MEDIA_BOCA * craneo.r["ancho_boca"] + .005, BOCA)}
    lugar = {"mandibula": craneo.punto_frontal(0, BOCA - .026) - np.array([0, .012, 0])}
    for n, (x, h) in puntos.items():
        p = craneo.punto_frontal(x, h) - np.array([0, .012, 0])
        lugar[n + ".L"], lugar[n + ".R"] = p, p * np.array([-1, 1, 1])
    return lugar


def agregar_gestos(config, objetos):
    """Agrega las shape keys de cada gesto a las piezas del rostro."""
    m = np.array(matriz_cabeza(config.get("escala_cabeza", 1.0)))
    neutral = vertices_del_rostro(config["rostro"], {})
    for nombre, v in neutral.items():
        actual = np.empty(v.size)
        objetos[nombre].data.vertices.foreach_get("co", actual)
        if actual.size != v.size or np.abs(actual.reshape(-1, 3) - (v @ m[:3, :3].T + m[:3, 3])).max() > 1e-5:
            raise ValueError(f"{nombre} no coincide con la ficha: usá la ficha con la que se creó el .blend")
    for gesto, (valores, control, _, _, minimo) in GESTOS.items():
        for nombre, v in vertices_del_rostro(config["rostro"], valores).items():
            delta = (v - neutral[nombre]) @ m[:3, :3].T
            if np.abs(delta).max() < 1e-6:
                continue
            o, x = objetos[nombre], neutral[nombre][:, 0]
            if o.data.shape_keys is None:
                o.shape_key_add(name="Neutral", from_mix=False)
            base = np.empty(v.size, np.float32)
            o.data.vertices.foreach_get("co", base)
            izq = suave(-.010, .010, x)
            lados = ((".L", izq), (".R", 1 - izq)) if "*" in control else (("", np.ones(len(x))),)
            for s, peso in lados:
                d = delta * peso[:, None]
                if np.abs(d).max() < 1e-6:
                    continue
                k = o.shape_key_add(name=gesto + s, from_mix=False)
                k.slider_min, k.slider_max = minimo, 1
                k.data.foreach_set("co", (base + d.ravel()).astype(np.float32))


def conectar(rig, objetos):
    """Une cada control con sus shape keys y limita su recorrido."""
    for o in objetos.values():
        claves = o.data.shape_keys
        for k in claves.key_blocks if claves else ():
            gesto, _, s = k.name.partition(".")
            if gesto not in GESTOS:
                continue
            _, control, eje, distancia, _ = GESTOS[gesto]
            s = "." + s if s else ""
            curva = k.driver_add("value")
            curva.driver.type = "SUM"
            v = curva.driver.variables.new()
            v.type = "TRANSFORMS"
            t = v.targets[0]
            t.id, t.bone_target = rig, control.replace("*", s)
            t.transform_type, t.transform_space = f"LOC_{eje}", "LOCAL_SPACE"
            escala = 1 / distancia * (-1 if eje == "X" and s == ".R" else 1)
            for mod in list(curva.modifiers):
                curva.modifiers.remove(mod)
            g = curva.modifiers.new("GENERATOR")
            g.poly_order, g.coefficients = 1, (0, escala)
    for h in rig.pose.bones:
        n, _, s = h.name.partition(".")
        if n not in LIMITES:
            continue
        x0, x1, y0, y1 = LIMITES[n]
        if s == "R":
            x0, x1 = -x1, -x0
        c = h.constraints.new("LIMIT_LOCATION")
        c.owner_space, c.use_transform_limit = "LOCAL", True
        for eje, a, b in (("x", x0, x1), ("y", y0, y1), ("z", 0, 0)):
            for lado, valor in (("min", a), ("max", b)):
                setattr(c, f"use_{lado}_{eje}", True)
                setattr(c, f"{lado}_{eje}", valor)
        h.lock_rotation, h.lock_scale = (True,) * 3, (True,) * 3
        h.lock_location = (x0 == x1, False, True)


