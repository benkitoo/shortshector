"""Genera un personaje y lo guarda como archivo .blend.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/crear_personaje.py -- --render

Opciones (después de "--"):
    --config RUTA   ficha del personaje (por defecto, config/personajes/hombre_base.json)
    --render        además guarda imágenes en salida/imagenes
    --escala N      tamaño de las imágenes en porcentaje (por defecto, 100)
"""
import argparse
import json
import sys
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d import escena as esc  # noqa: E402
from estudio3d.personaje import construir_personaje  # noqa: E402


def main():
    argumentos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=PROYECTO / "config/personajes/hombre_base.json")
    p.add_argument("--render", action="store_true")
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--camaras", nargs="*")
    op = p.parse_args(argumentos)

    config = json.loads(op.config.read_text(encoding="utf-8"))
    escena = esc.escena_vacia()
    esc.configurar_eevee(escena)
    construir_personaje(config)
    camaras = esc.estudio_de_presentacion(escena)

    destino = PROYECTO / "biblioteca/personajes" / f"{op.config.stem}.blend"
    destino.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True)
    caras = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"LISTO: {destino} ({len(bpy.data.objects)} objetos, {caras} caras base)")

    if op.render:
        escena.render.resolution_percentage = op.escala
        for nombre in op.camaras or camaras:
            ruta = PROYECTO / "salida/imagenes" / f"{op.config.stem}_{nombre}.png"
            ruta.parent.mkdir(parents=True, exist_ok=True)
            esc.renderizar(escena, camaras[nombre], ruta)
            print(f"IMAGEN: {ruta}")


if __name__ == "__main__":
    main()
