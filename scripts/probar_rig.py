"""Comprueba el rig: reposo intacto, pesos, articulaciones, IK, controles y expresiones.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python-exit-code 1 --python scripts/probar_rig.py

Termina con error si algo falla. No guarda cambios.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.animacion import transicion  # noqa: E402
from estudio3d.personaje.expresiones import EXPRESIONES, poner_expresion  # noqa: E402
from estudio3d.rig.rostro import GESTOS, LIMITES  # noqa: E402

CARPETA = PROYECTO / "biblioteca/personajes"
fallas = []


def informar(ok, texto):
    print(("BIEN  " if ok else "FALLA ") + texto)
    if not ok:
        fallas.append(texto)


def mallas():
    return {o.name: o for o in bpy.data.objects["HombreBase_Raiz"].children if o.type == "MESH"}


def coordenadas(objetos):
    """Posición final de los vértices, sin contar el suavizado."""
    for o in objetos.values():
        for m in o.modifiers:
            if m.type in ("SUBSURF", "SOLIDIFY"):
                m.show_viewport = False
    bpy.context.view_layer.update()
    dep = bpy.context.evaluated_depsgraph_get()
    r = {}
    for n, o in objetos.items():
        e = o.evaluated_get(dep)
        c = np.empty(len(e.data.vertices) * 3, np.float32)
        e.data.vertices.foreach_get("co", c)
        r[n] = c.reshape(-1, 3).astype(float)
    return r


def estiramiento(antes, despues, aristas):
    peor = 0
    for n, e in aristas.items():
        a = np.linalg.norm(antes[n][e[:, 0]] - antes[n][e[:, 1]], axis=1)
        b = np.linalg.norm(despues[n][e[:, 0]] - despues[n][e[:, 1]], axis=1)
        vale = a > .002
        if vale.any():
            peor = max(peor, np.percentile(b[vale] / a[vale], 99.5))
    return peor


def main():
    bpy.ops.wm.open_mainfile(filepath=str(CARPETA / "hombre_base.blend"))
    original = coordenadas(mallas())
    materiales = {n: [m.name for m in o.data.materials] for n, o in mallas().items()}

    bpy.ops.wm.open_mainfile(filepath=str(CARPETA / "hombre_base_rig.blend"))
    obj, raiz, rig = mallas(), bpy.data.objects["HombreBase_Raiz"], bpy.data.objects["HombreBase_Rig"]
    pb = rig.pose.bones
    reposo = coordenadas(obj)
    dif = max(np.abs(reposo[n] - original[n]).max() for n in original)
    informar(original.keys() == reposo.keys() and dif < 1e-4, f"El modelo en reposo es igual al original (diferencia máxima {dif * 1000:.3f} mm)")
    informar(materiales == {n: [m.name for m in o.data.materials] for n, o in obj.items()}, "Los materiales son los mismos")

    huesos = {b.name for b in rig.data.bones if b.use_deform}
    malos = [n for n, o in obj.items() if any(abs(sum(g.weight for g in v.groups) - 1) > 1e-3 for v in o.data.vertices)
             or not {g.name for g in o.vertex_groups} <= huesos]
    informar(not malos, f"Todos los vértices tienen pesos completos {malos or ''}")

    aristas = {}
    for n, o in obj.items():
        e = np.empty(len(o.data.edges) * 2, int)
        o.data.edges.foreach_get("vertices", e)
        aristas[n] = e.reshape(-1, 2)

    # articulaciones: (hueso, eje, mínimo y máximo naturales, pieza que debe moverse, pieza que debe quedar quieta)
    pruebas = [("cuello", 1, (-35, 35), "Cabeza", "JeanCadera"), ("cabeza", 1, (-50, 50), "Cabello", "CamperaCuello"),
               ("cabeza", 0, (-25, 25), "Cabeza", "CamperaCuello"), ("cabeza", 2, (-20, 20), "Cabeza", "CamperaCuello"),
               ("columna2", 0, (-15, 25), "CamperaCuerpo", "JeanPierna.L"), ("columna1", 1, (-20, 20), "CamperaCuerpo", "JeanPierna.L"),
               ("clavicula.*", 2, (-15, 15), "CamperaManga.*", "Cabeza"), ("brazo.*", 2, (-10, 80), "CamperaManga.*", "Cabeza"),
               ("brazo.*", 0, (-40, 90), "CamperaManga.*", "Cabeza"), ("antebrazo.*", 0, (0, 115), "CamperaPuno.*", "CamperaCuerpo"),
               ("mano.*", 0, (-50, 50), "Mano.*", "CamperaManga.*"), ("indice1.*", 0, (-70, 10), "Mano.*", "CamperaPuno.*"),
               ("pulgar1.*", 0, (-25, 25), "Mano.*", "CamperaPuno.*"),
               ("muslo.*", 0, (-30, 80), "JeanPierna.*", "CamperaCuello"), ("pantorrilla.*", 0, (-110, 0), "BotaEmpeine.*", "CamperaCuerpo"),
               ("pie.*", 0, (-30, 30), "BotaEmpeine.*", "CamperaCuerpo"), ("puntera.*", 0, (-30, 30), "BotaSuela.*", "JeanPierna.*")]
    for tipo in ("pierna", "brazo"):
        for s in "LR":
            raiz[f"ik_{tipo}_{s}"] = 0.0
    raiz.update_tag()
    for hueso, eje, rango, mueve, quieta in pruebas:
        for s in ("L", "R") if "*" in hueso else ("",):
            h, a, b = (t.replace("*", s) for t in (hueso, mueve, quieta))
            for grados in filter(None, rango):
                pb[h].rotation_euler[eje] = math.radians(grados * (-1 if eje == 2 and s == "R" else 1))
                pose = coordenadas(obj)
                mov, fijo = (np.linalg.norm(pose[n] - reposo[n], axis=1).max() * 100 for n in (a, b))
                est = estiramiento(reposo, pose, aristas)
                informar(mov > .8 and fijo < .05 and est < 2.6,
                         f"{h:14s} {'XYZ'[eje]} {grados:+4d} grados: {a} se mueve {mov:.1f} cm, {b} {fijo:.2f} cm, estiramiento {est:.2f}x")
            pb[h].rotation_euler[eje] = 0
    volver = coordenadas(obj)
    informar(max(np.abs(volver[n] - reposo[n]).max() for n in obj) < 1e-5, "Al soltar los huesos vuelve a la pose original")

    # IK: el extremo llega a donde se lo lleva
    for tipo, control, punta, mover in (("pierna", "pie_ik", "pie", (0, -.20, .22)), ("brazo", "mano_ik", "mano", (-.05, -.25, .25))):
        for s in "LR":
            raiz[f"ik_{tipo}_{s}"] = 1.0
            raiz.update_tag()
            quieto = coordenadas(obj)
            salto = max(np.abs(quieto[n] - reposo[n]).max() for n in obj)
            c, p = pb[f"{control}.{s}"], pb[f"{punta}.{s}"]
            m = c.matrix.copy()
            m.translation += m.translation.__class__((mover[0] * (1 if s == "L" else -1), *mover[1:]))
            c.matrix = m
            bpy.context.view_layer.update()
            error = (p.head - c.head).length
            informar(salto < 1e-3 and error < .004, f"IK {tipo} {s}: activarlo mueve {salto * 1000:.2f} mm, llega con {error * 1000:.2f} mm de error")
            c.matrix_basis.identity()
            raiz[f"ik_{tipo}_{s}"] = 0.0
            raiz.update_tag()

    # controles faciales: cada lado mueve solo su lado
    for gesto, (_, control, eje, distancia, _) in GESTOS.items():
        for s in ("L", "R") if "*" in control else ("",):
            h = pb[control.replace("*", f".{s}")]
            valor = distancia * (-1 if eje == "X" and s == "R" else 1)
            h.location["XYZ".index(eje)] = valor
            pose = coordenadas(obj)
            lados = {"L": 0.0, "R": 0.0}
            for n in obj:
                d = np.linalg.norm(pose[n] - reposo[n], axis=1)
                for lado, zona in (("L", reposo[n][:, 0] > .013), ("R", reposo[n][:, 0] < -.013)):
                    lados[lado] = max(lados[lado], d[zona].max(initial=0) * 1000)
            h.location["XYZ".index(eje)] = 0
            otro = lados["R" if s == "L" else "L"] if s else 0
            propio = lados[s] if s else min(lados.values())
            informar(propio > 1 and otro < .01, f"Control {h.name:14s} ({gesto}): mueve {propio:.1f} mm de su lado y {otro:.2f} mm del otro")
    pb["ceja_int.L"].location.y = 1.0
    pose = coordenadas(obj)
    tope = np.linalg.norm(pose["Ceja.L"] - reposo["Ceja.L"], axis=1).max() * 1000
    pb["ceja_int.L"].location.y = 0
    informar(tope < 20, f"Un control llevado muy lejos se detiene en su límite ({tope:.1f} mm)")
    informar(all(any(b.name.startswith(n) for b in pb) for n in LIMITES), "Todos los controles existen")

    # expresiones: el control da exactamente la forma aprobada y no salta al mezclar
    for e in EXPRESIONES:
        poner_expresion(raiz, e)
        pose = coordenadas(obj)
        error, ultimo, paso = 0, None, 0
        for n, o in obj.items():
            k = o.data.shape_keys
            if k and e in k.key_blocks:
                c = np.empty(len(o.data.vertices) * 3, np.float32)
                k.key_blocks[e].data.foreach_get("co", c)
                error = max(error, np.abs(pose[n] - c.reshape(-1, 3)).max())
        for i in range(11):
            poner_expresion(raiz, e, i / 10)
            c = coordenadas(obj)["Cabeza"]
            paso = max(paso, np.abs(c - ultimo).max()) if ultimo is not None else 0
            ultimo = c
        informar(error < 1e-4 and paso < .006, f"Expresión {e:13s}: error {error * 1000:.3f} mm, mayor salto en 10 pasos {paso * 1000:.1f} mm")
    poner_expresion(raiz)
    final = coordenadas(obj)
    informar(max(np.abs(final[n] - reposo[n]).max() for n in obj) < 1e-5, "Neutral: la cara vuelve exactamente a la original")

    # transiciones: de cada expresión a todas las demás, cuadro por cuadro
    peor, valores = 0, []
    orden = [e for a in EXPRESIONES for b in EXPRESIONES if a != b for e in (a, b)] + ["neutral"]
    for i, e in enumerate(orden):
        transicion(raiz, e, i * 12, i * 12 + 12)
    ultimo = None
    for c in range(len(orden) * 12 + 1):
        bpy.context.scene.frame_set(c)
        valores.append([raiz[e] for e in EXPRESIONES])
        cara = coordenadas({"Cabeza": obj["Cabeza"]})["Cabeza"]
        peor = max(peor, np.abs(cara - ultimo).max() * 1000) if ultimo is not None else 0
        ultimo = cara
    v = np.array(valores)
    informar(v.min() > -1e-4 and v.max() < 1.0001 and v.sum(axis=1).max() < 1.02 and peor < 5,
             f"{len(orden)} transiciones de 0,4 s: valores entre {v.min():.2f} y {v.max():.2f}, mayor avance por cuadro {peor:.1f} mm")

    print(f"RESULTADO: {len(fallas)} fallas")
    if fallas:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
