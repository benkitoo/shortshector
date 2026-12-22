"""Guarda cada escenario vacío como imagen de 1080 x 1920 en biblioteca/fondos/ESCENARIO_CAMARA.jpg.

Uso: blender --background --factory-startup --python scripts/renderizar_fondos.py -- [--escenarios bar_noche] [--rehacer]
"""
import argparse
import sys
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.escenarios import ESCENARIOS  # noqa: E402
from estudio3d.tomas import Toma  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--escenarios", nargs="+", choices=ESCENARIOS, default=list(ESCENARIOS))
    p.add_argument("--camaras", nargs="+", choices=("general", "detalle"), default=["general", "detalle"])
    p.add_argument("--rehacer", action="store_true")
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    destino = PROYECTO / "biblioteca/fondos"
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in op.escenarios:
        t = Toma(0, 1)
        t.escenario(nombre)
        r = t.escena.render
        r.image_settings.file_format, r.image_settings.quality, t.escena.eevee.taa_render_samples = "JPEG", 88, 16
        t.escena.eevee.shadow_pool_size = "512"          # con 256, en cinco lugares no alcanza y las sombras salen rayadas
        for camara in t.ficha["camaras"]:
            archivo = destino / f"{nombre}_{camara}.jpg"
            if camara not in op.camaras or (archivo.exists() and not op.rehacer):
                continue
            t.escena.timeline_markers.clear()
            t.escena.camera, r.filepath = t.camara_lista(camara, pulso=0), str(archivo)
            t.escena.timeline_markers.clear()
            bpy.ops.render.render(write_still=True)
            print(f"FONDO LISTO: {archivo.name}", flush=True)


if __name__ == "__main__":
    main()
