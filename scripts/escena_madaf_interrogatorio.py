"""Caso Madaf, escena 1: el interrogatorio (6 segundos, tres planos).

Reconstrucción sobria: no muestra violencia. El personaje es ficticio y no busca parecerse a nadie.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/escena_madaf_interrogatorio.py -- --render --escala 50

Antes hay que tener joven_rig.blend y sala_interrogatorio.blend en la biblioteca.
Opciones: --personaje NOMBRE (por defecto, joven), --escala N (tamaño en porcentaje), --muestras N (calidad), --fps 15 o 30 (15 tarda la mitad), --cuadros A B (guarda solo esos cuadros, en PNG).
"""
import argparse
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.animacion import marcar_hueso, parpadear, transicion  # noqa: E402
from estudio3d.escena import aligerar, camara, configurar_eevee  # noqa: E402

DURACION = 180
CERO = (0, 0, 0)


def traer_escenario(escena, nombre):
    """Copia un escenario de la biblioteca en la escena abierta."""
    with bpy.data.libraries.load(str(PROYECTO / f"biblioteca/escenarios/{nombre}.blend")) as (_, destino):
        destino.collections = [nombre]
    escena.collection.children.link(destino.collections[0])


def quitar_estudio(escena):
    col = bpy.data.collections["Estudio"]
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(col)
    escena.world.node_tree.nodes["Background"].inputs[0].default_value = (.010, .013, .017, 1)


def apoyar_mano(rig, lado, cuadro, muneca, hacia, de_canto=.45):
    """Lleva la muñeca a un punto, con la palma hacia abajo y los dedos apuntando a `hacia`."""
    signo = 1 if lado == ".L" else -1
    h = rig.pose.bones["mano_ik" + lado]
    reposo = h.bone.matrix_local
    dedos = Vector(hacia).normalized()
    palma = (Vector((-signo * de_canto, 0, -1))).normalized()
    # en reposo los dedos apuntan al piso y la palma mira al cuerpo
    antes, antes_palma = (h.bone.tail_local - h.bone.head_local).normalized(), Vector((-signo, 0, 0))
    giro = _base(dedos, palma) @ _base(antes, antes_palma).transposed()
    h.matrix = Matrix.Translation(muneca) @ (giro @ reposo.to_3x3()).to_4x4()
    h.keyframe_insert("location", frame=cuadro)
    h.keyframe_insert("rotation_euler", frame=cuadro)


def _base(a, b):
    b = (b - a * a.dot(b)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def pose(rig, hueso, *claves):
    for cuadro, giro in claves:
        marcar_hueso(rig, hueso, cuadro, giro=giro)


def sentar(raiz, rig):
    """Pose base: sentado a la mesa, algo encorvado, con las manos apoyadas."""
    marcar_hueso(rig, "pelvis", 1, giro=(3, 0, 0), mundo=(0, .37, -.385))
    raiz["ik_brazo_L"] = raiz["ik_brazo_R"] = 1.0
    raiz.update_tag()
    for s, m in ((".L", 1), (".R", -1)):
        marcar_hueso(rig, "pie_ik" + s, 1, mundo=(.02 * m, -.02, 0))
        rig.pose.bones["antebrazo" + s].rotation_mode = "YXZ"
        marcar_hueso(rig, "antebrazo" + s, 1, giro=(0, 40 * m, 0))   # reparte el giro de la palma
        marcar_hueso(rig, "codo_polo" + s, 1, mundo=(.25 * m, .30, -.40))
        for i, dedo in enumerate(("indice", "medio", "anular", "menique")):
            for f, g in ((1, -5 - 2 * i), (2, -13), (3, -8)):
                marcar_hueso(rig, f"{dedo}{f}{s}", 1, giro=(g, 0, 0))
    bpy.context.view_layer.update()
    apoyar_mano(rig, ".L", 1, (.118, .055, .802), (-.75, -1, -.02))
    apoyar_mano(rig, ".R", 1, (-.112, .035, .807), (.62, -1, -.02))


def actuar(raiz, rig):
    sentar(raiz, rig)
    # general: cabizbajo y quieto, respira
    pose(rig, "columna1", (1, (5, 0, 0)))
    pose(rig, "columna2", (1, (6, 0, 0)), (28, (4.6, 0, 0)), (58, (6.2, 0, 0)), (88, (4.8, 0, 0)), (120, (6, 0, 0)), (150, (4.4, 0, 0)), (180, (5.6, 0, 0)))
    pose(rig, "pecho", (1, (5, 0, 0)), (124, (5, 0, 0)), (142, (3, 0, 0)))
    # medio: una pregunta fuera de cuadro lo hace levantar la vista de a poco
    pose(rig, "cuello", (1, (9, 0, 0)), (78, (9, 0, 0)), (104, (1, -4, 0)), (180, (0, -5, 0)))
    pose(rig, "cabeza", (1, (17, 3, 2)), (40, (18, 2, 2)), (76, (17, 3, 2)), (102, (-3, -9, 0)), (122, (-4, -10, 0)), (150, (-2, -8, -1)), (180, (1, -5, -2)))
    for c, x, z in ((1, 0, -.16), (68, 0, -.16), (80, -.05, .03), (100, -.07, .03), (134, -.07, .03), (139, -.02, .01), (158, -.02, .01), (166, 0, -.12)):
        marcar_hueso(rig, "mirada", c, mundo=(x, 0, z))
    # primer plano: miedo contenido que termina en tristeza
    transicion(raiz, "tristeza", 1, 2, .30)
    transicion(raiz, "miedo", 82, 108, .34)
    transicion(raiz, "tristeza", 140, 172, .48)
    for c in (22, 60, 84, 128, 162):
        parpadear(rig, c)
    # los dedos de una mano se cierran apenas
    for i, dedo in enumerate(("indice", "medio", "anular", "menique")):
        for f in (1, 2):
            base = -5 - 2 * i if f == 1 else -13
            pose(rig, f"{dedo}{f}.R", (86 + i * 2, (base, 0, 0)), (108 + i * 2, (base - 7, 0, 0)))


def camaras(escena):
    """Tres planos con un avance muy lento; los marcadores hacen los cortes."""
    col = bpy.data.collections.new("Camaras")
    escena.collection.children.link(col)
    planos = (("general", 1, 66, (.62, -2.75, 1.50), (.56, -2.50, 1.46), (.02, .10, 1.10), 34, None),
              ("medio", 67, 120, (-.52, -1.55, 1.36), (-.47, -1.42, 1.35), (0, .22, 1.10), 50, 4.0),
              ("primer_plano", 121, DURACION, (.24, -1.12, 1.26), (.20, -1.00, 1.26), (0, .20, 1.23), 66, 2.8))
    for nombre, a, b, desde, hasta, destino, lente, enfoque in planos:
        c = camara(f"Camara {nombre}", desde, destino, lente, col, enfoque)
        for cuadro, lugar in ((a, desde), (b, hasta)):
            c.location = lugar
            c.rotation_euler = (Vector(destino) - c.location).to_track_quat("-Z", "Y").to_euler()
            c.keyframe_insert("location", frame=cuadro)
            c.keyframe_insert("rotation_euler", frame=cuadro)
        for f in c.animation_data.action.fcurves:
            for k in f.keyframe_points:
                k.interpolation = "LINEAR"
        escena.timeline_markers.new(nombre, frame=a).camera = c
        if a == 1:
            escena.camera = c


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--personaje", default="joven")
    p.add_argument("--render", action="store_true")
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--muestras", type=int, default=16)
    p.add_argument("--fps", type=int, choices=(15, 30), default=15)
    p.add_argument("--cuadros", type=int, nargs=2)
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    bpy.ops.wm.open_mainfile(filepath=str(PROYECTO / f"biblioteca/personajes/{op.personaje}_rig.blend"))
    e = bpy.context.scene
    raiz = next(o for o in e.objects if o.name.endswith("_Raiz"))
    quitar_estudio(e)
    traer_escenario(e, "sala_interrogatorio")
    actuar(raiz, next(o for o in raiz.children if o.type == "ARMATURE"))
    camaras(e)

    configurar_eevee(e, muestras=op.muestras)
    aligerar(e, raiz, [(67, DURACION)])
    e.frame_start, e.frame_end = 1, DURACION
    e.render.fps, e.frame_step = op.fps, 30 // op.fps      # la animación está marcada a 30
    e.render.resolution_percentage = op.escala
    e.render.image_settings.file_format = "FFMPEG"
    e.render.ffmpeg.format, e.render.ffmpeg.codec = "MPEG4", "H264"
    e.render.ffmpeg.constant_rate_factor = "HIGH"
    e.render.filepath = "//../salida/videos/madaf_01_interrogatorio.mp4"
    e.frame_set(1)
    destino = PROYECTO / "animaciones/madaf_01_interrogatorio.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True)
    print(f"LISTO: {destino}")
    if op.cuadros:
        e.frame_start, e.frame_end = op.cuadros
        e.render.image_settings.file_format = "PNG"
        e.render.filepath = str(PROYECTO / "salida/videos/cuadros/madaf_01_")
    if op.render or op.cuadros:
        inicio = time.time()
        bpy.ops.render.render(animation=True)
        cuadros = len(range(e.frame_start, e.frame_end + 1, e.frame_step))
        total = time.time() - inicio
        print(f"TIEMPO: {cuadros} cuadros en {total / 60:.1f} minutos ({total / cuadros:.1f} segundos por cuadro)")


if __name__ == "__main__":
    main()
