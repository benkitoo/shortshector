"""Animaciones de prueba del rig.

sorpresa: mira al frente, gira la cabeza, se sorprende y vuelve a neutral.
cuerpo: saluda, se agacha y marca dos pasos en el lugar, de cuerpo entero.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/animacion_prueba.py -- --render --escala 50

Crea animaciones/prueba_NOMBRE.blend y, con --render, salida/videos/prueba_NOMBRE.mp4.
Opciones: --prueba sorpresa o cuerpo (por defecto, sorpresa), --escala N (tamaño en porcentaje), --muestras N (calidad), --cuadros A B (guarda solo esos cuadros, en PNG).
"""
import argparse
import sys
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.animacion import marcar_hueso, parpadear, transicion  # noqa: E402

FPS = 30


def sorpresa(raiz, rig):
    # la mirada se adelanta a la cabeza, y la cabeza al pecho
    for c, x in ((1, 0), (16, 0), (30, -.20), (58, -.04), (104, -.04), (118, .08), (142, 0)):
        marcar_hueso(rig, "mirada", c, lugar=(x, 0, 0))
    for hueso, desfase, grados in (("cabeza", 0, -27), ("cuello", 2, -13), ("pecho", 5, -4)):
        for c, g in ((1, 0), (20 + desfase, 0), (62 + desfase, grados), (102 + desfase, grados), (142 + desfase, 0)):
            marcar_hueso(rig, hueso, c, giro=(0, g, 0))
    # sobresalto: la cabeza retrocede y los hombros suben un poco
    marcar_hueso(rig, "cabeza", 68, giro=(0, -27, 0))
    marcar_hueso(rig, "cabeza", 78, giro=(-5, -27, 0))
    marcar_hueso(rig, "cabeza", 96, giro=(-3.5, -27, 0))
    marcar_hueso(rig, "cabeza", 142, giro=(0, 0, 0))
    for s, signo in ((".L", 1), (".R", -1)):
        for c, g in ((1, 0), (67, 0), (79, 4), (98, 3), (130, 0)):
            marcar_hueso(rig, "clavicula" + s, c, giro=(0, 0, g * signo))
    # respiración leve
    for c, g in ((1, 0), (28, -1.0), (56, 0), (80, -1.6), (112, .3), (150, 0)):
        marcar_hueso(rig, "columna2", c, giro=(g, 0, 0))

    transicion(raiz, "sorpresa", 66, 78)
    transicion(raiz, "sorpresa", 80, 96, .92)
    transicion(raiz, "neutral", 98, 134)
    for c in (10, 34, 116):
        parpadear(rig, c)


CERO = (0, 0, 0)


def _pose(rig, hueso, *claves):
    for cuadro, giro in claves:
        marcar_hueso(rig, hueso, cuadro, giro=giro)


def saludo(rig):
    """Saludo con la mano derecha.

    Cada parte arranca un poco después que la anterior (hombro, codo, muñeca,
    dedos) y cada vaivén es más chico que el anterior: eso evita el efecto robot.
    """
    for h in ("antebrazo.R", "mano.R"):
        rig.pose.bones[h].rotation_mode = "YXZ"       # primero gira sobre su eje y después se dobla
    _pose(rig, "clavicula.R", (1, CERO), (6, CERO), (19, (0, 0, -9)), (34, (0, 0, -6)), (58, (0, 0, -6)), (78, CERO))
    _pose(rig, "brazo.R", (1, CERO), (5, (-3, 0, 0)), (10, (2, 3, -5)), (14, (11, 16, -17)), (18, (14, 46, -36)), (24, (7, 80, -56)),
          (33, (8, 84, -51)), (46, (6, 82, -54)), (58, (8, 80, -49)), (66, (15, 46, -31)), (74, (10, 10, -11)), (86, CERO))
    _pose(rig, "antebrazo.R", (1, CERO), (4, CERO), (9, (16, 0, 0)), (14, (60, 0, 0)), (19, (98, 0, 0)), (26, (106, 0, 0)), (34, (79, 0, 0)), (42, (103, 0, 0)),
          (50, (83, 0, 0)), (57, (97, 0, 0)), (66, (98, 0, 0)), (75, (56, 0, 0)), (90, CERO))
    # la muñeca llega tarde a cada vaivén
    _pose(rig, "mano.R", (1, CERO), (9, CERO), (17, (-22, 25, 0)), (29, (15, 70, 0)), (37, (-15, 70, 0)), (45, (12, 70, 0)),
          (53, (-9, 70, 0)), (60, (6, 70, 0)), (75, (-16, 20, 0)), (94, CERO))
    for i, dedo in enumerate(("indice", "medio", "anular", "menique")):
        for f in (1, 2, 3):
            abre = (9, 12, 8)[f - 1] + i * 2
            _pose(rig, f"{dedo}{f}.R", (1, CERO), (10 + i, CERO), (18 + i, (-10, 0, 0)), (29 + i, (abre, 0, 0)),
                  (38 + i, (abre - 7, 0, 0)), (46 + i, (abre, 0, 0)), (58 + i, (abre - 5, 0, 0)), (76 + i, (-6, 0, 0)), (94 + i, CERO))
    # el cuerpo acompaña: carga el peso en la otra pierna y se inclina apenas
    for c, x, z in ((1, 0, 0), (5, -.004, 0), (24, .022, -.006), (56, .018, -.005), (84, 0, 0)):
        marcar_hueso(rig, "pelvis", c, mundo=(x, 0, z))
    _pose(rig, "columna2", (1, CERO), (5, CERO), (22, (-2, 3, 2)), (40, (-1, 4, 1.2)), (58, (-1, 3, 1.5)), (84, CERO))
    _pose(rig, "brazo.L", (1, CERO), (8, CERO), (26, (-5, 0, 3)), (58, (-3, 0, 2)), (84, CERO))
    _pose(rig, "antebrazo.L", (1, CERO), (10, CERO), (30, (9, 0, 0)), (60, (6, 0, 0)), (86, CERO))
    # primero mira, después gira la cabeza y saluda con un gesto leve
    for c, x in ((1, 0), (3, 0), (10, .16), (24, .05), (60, .05), (74, 0)):
        marcar_hueso(rig, "mirada", c, lugar=(x, 0, 0))
    _pose(rig, "cuello", (1, CERO), (6, CERO), (22, (0, 7, 0)), (60, (0, 7, 0)), (84, CERO))
    _pose(rig, "cabeza", (1, CERO), (4, CERO), (19, (-4, 17, 3)), (28, (5, 18, 4)), (38, (-1, 18, 3)), (60, (0, 17, 3)), (84, CERO))
    for s, m in ((".L", 1), (".R", -1)):
        for c, k in ((1, 0), (12, 0), (26, 1), (56, .8), (80, 0)):
            marcar_hueso(rig, "comisura" + s, c, lugar=(.0035 * k * m, .0070 * k, 0))
            marcar_hueso(rig, "parpado_inf" + s, c, lugar=(0, .0035 * k, 0))
        for c, y in ((1, 0), (10, 0), (18, .0055), (32, .002), (60, .001), (80, 0)):
            marcar_hueso(rig, "ceja_int" + s, c, lugar=(0, y, 0))
            marcar_hueso(rig, "ceja_ext" + s, c, lugar=(0, y, 0))


def cuerpo(raiz, rig):
    saludo(rig)
    i = 34                                            # el resto empieza cuando termina el saludo
    # agachada: baja la pelvis y los pies quedan apoyados
    for c, y, z in ((52, 0, 0), (72, .16, -.30), (80, .16, -.30), (98, 0, 0)):
        marcar_hueso(rig, "pelvis", c + i, mundo=(0, y, z))
    for hueso, g in (("pelvis", 14), ("columna1", 10), ("columna2", 8)):
        _pose(rig, hueso, (52 + i, CERO), (72 + i, (g, 0, 0)), (80 + i, (g, 0, 0)), (98 + i, CERO))
    _pose(rig, "cabeza", (58 + i, CERO), (72 + i, (-14, 0, 0)), (80 + i, (-14, 0, 0)), (98 + i, CERO))
    _pose(rig, "brazo.L", (52 + i, CERO), (72 + i, (42, 0, 6)), (80 + i, (42, 0, 6)), (98 + i, CERO),
          (108 + i, (-18, 0, 0)), (122 + i, (22, 0, 0)), (136 + i, (-14, 0, 0)), (148 + i, CERO))
    _pose(rig, "antebrazo.L", (52 + i, CERO), (72 + i, (50, 0, 0)), (80 + i, (50, 0, 0)), (98 + i, CERO),
          (108 + i, (8, 0, 0)), (122 + i, (28, 0, 0)), (136 + i, (8, 0, 0)), (148 + i, CERO))
    _pose(rig, "brazo.R", (98 + i, CERO), (108 + i, (22, 0, 0)), (122 + i, (-18, 0, 0)), (136 + i, (18, 0, 0)), (148 + i, CERO))
    _pose(rig, "antebrazo.R", (98 + i, CERO), (108 + i, (28, 0, 0)), (122 + i, (8, 0, 0)), (136 + i, (24, 0, 0)), (148 + i, CERO))
    # pasos en el lugar: un pie por vez
    for s, c in ((".L", 108 + i), (".R", 122 + i)):
        for k, m, g in ((c - 9, CERO, 0), (c, (0, -.10, .20), -12), (c + 9, CERO, 0)):
            marcar_hueso(rig, "pie_ik" + s, k, mundo=m, giro=(g, 0, 0))
    for c in (8, 62, 60 + i, 100 + i, 132 + i):
        parpadear(rig, c)


# nombre: (función, cámara, cuadros)
PRUEBAS = {"sorpresa": (sorpresa, "Camara retrato", 150), "cuerpo": (cuerpo, "Camara tres cuartos", 184)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prueba", choices=PRUEBAS, default="sorpresa")
    p.add_argument("--render", action="store_true")
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--muestras", type=int, default=16)
    p.add_argument("--cuadros", type=int, nargs=2)
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    bpy.ops.wm.open_mainfile(filepath=str(PROYECTO / "biblioteca/personajes/hombre_base_rig.blend"))
    animar, camara, duracion = PRUEBAS[op.prueba]
    animar(bpy.data.objects["HombreBase_Raiz"], bpy.data.objects["HombreBase_Rig"])
    e = bpy.context.scene
    e.frame_start, e.frame_end, e.render.fps = 1, duracion, FPS
    e.camera = bpy.data.objects[camara]
    if op.prueba == "cuerpo":
        e.camera.data.lens = 76                    # deja aire para los brazos
    e.eevee.taa_render_samples = op.muestras
    e.render.use_persistent_data = True            # reutiliza lo que no cambia entre cuadros
    e.render.resolution_percentage = op.escala
    e.render.image_settings.file_format = "FFMPEG"
    e.render.ffmpeg.format, e.render.ffmpeg.codec = "MPEG4", "H264"
    e.render.ffmpeg.constant_rate_factor = "HIGH"
    e.render.filepath = f"//../salida/videos/prueba_{op.prueba}.mp4"
    e.frame_set(1)
    destino = PROYECTO / f"animaciones/prueba_{op.prueba}.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True)
    print(f"LISTO: {destino}")
    if op.cuadros:
        e.frame_start, e.frame_end = op.cuadros
        e.render.image_settings.file_format = "PNG"
        e.render.filepath = str(PROYECTO / "salida/videos/cuadros/prueba_")
    if op.render or op.cuadros:
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
