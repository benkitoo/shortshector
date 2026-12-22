"""Renderiza las tomas de un corto, una por una, en salida/videos/CASO/toma_NN.mp4.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/renderizar_short.py -- --caso madaf

Si se corta, volvé a correrlo: saltea las tomas que ya terminaron.
Opciones: --tomas 1 5 (solo esas), --rehacer (aunque ya existan), --escala N (tamaño en porcentaje),
--muestras N (calidad), --saltar 5 (borrador: un cuadro de cada 5), --cuadros 1 70 (solo esos cuadros, en PNG), --guardar (deja el .blend de cada toma en animaciones/).
"""
import argparse
import importlib.util
import sys
import time
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.tomas import Toma  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--caso", default="madaf")
    p.add_argument("--tomas", type=int, nargs="+")
    p.add_argument("--rehacer", action="store_true")
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--muestras", type=int, default=24)
    p.add_argument("--cuadros", type=int, nargs="+")
    p.add_argument("--saltar", type=int, choices=(1, 2, 3, 5, 6, 10), default=1)
    p.add_argument("--guardar", action="store_true")
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    ficha = importlib.util.spec_from_file_location("tomas_del_caso", PROYECTO / f"casos/{op.caso}/tomas.py")
    caso = importlib.util.module_from_spec(ficha)
    ficha.loader.exec_module(caso)
    salida = PROYECTO / f"salida/videos/{op.caso}"
    salida.mkdir(parents=True, exist_ok=True)

    for numero in op.tomas or caso.TOMAS:
        final = salida / f"toma_{numero:02d}.mp4"
        if final.exists() and not (op.rehacer or op.cuadros):
            print(f"YA ESTABA: {final.name}", flush=True)
            continue
        desde, hasta, armar = caso.TOMAS[numero]
        toma = Toma(desde, hasta)
        armar(toma)
        e, r = toma.escena, toma.escena.render
        r.resolution_percentage, e.eevee.taa_render_samples = op.escala, op.muestras
        r.fps, e.frame_step = 30 // op.saltar, op.saltar
        if op.guardar:
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=str(PROYECTO / f"animaciones/{op.caso}_toma_{numero:02d}.blend"), compress=True)
        inicio = time.time()
        if op.cuadros:
            for c in op.cuadros:
                e.frame_set(min(c, toma.fin))
                r.filepath = str(salida / f"cuadros/toma_{numero:02d}_{c:03d}.png")
                bpy.ops.render.render(write_still=True)
            continue
        r.image_settings.file_format = "FFMPEG"
        r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor, r.ffmpeg.gopsize = "MPEG4", "H264", "PERC_LOSSLESS", 15
        # se escribe con otro nombre y se renombra al final, así una toma cortada no pasa por terminada
        parcial = salida / f"parcial_{numero:02d}.mp4"
        r.filepath = str(parcial)
        bpy.ops.render.render(animation=True)
        parcial.replace(final)
        total, cuadros = time.time() - inicio, len(range(1, toma.fin + 1, op.saltar))
        print(f"TOMA {numero:02d} LISTA: {cuadros} cuadros en {total / 60:.1f} minutos ({total / cuadros:.1f} s por cuadro)", flush=True)
    print("CORTO COMPLETO" if not op.cuadros else "CUADROS LISTOS")


if __name__ == "__main__":
    main()
