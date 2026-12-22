"""Genera un personaje y lo guarda como archivo .blend.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/crear_personaje.py -- --render

Opciones (después de "--"):
    --config RUTA   ficha del personaje (por defecto, config/personajes/hombre_base.json)
    --render        además guarda imágenes en salida/imagenes
    --expresiones   guarda un retrato por cada expresión
    --ropa NOMBRE   conjunto de config/ropa (por defecto, el de la ficha)
    --nombre N      nombre del archivo de salida (por defecto, el de la ficha)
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
from estudio3d.personaje.expresiones import EXPRESIONES, poner_expresion  # noqa: E402


def leer_ropa(ropa):
    """Acepta el nombre de un conjunto de config/ropa o la lista de prendas directa."""
    if isinstance(ropa, str):
        return json.loads((PROYECTO / "config/ropa" / f"{ropa}.json").read_text(encoding="utf-8"))
    return ropa


def main():
    argumentos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=PROYECTO / "config/personajes/hombre_base.json")
    p.add_argument("--render", action="store_true")
    p.add_argument("--expresiones", nargs="*")
    p.add_argument("--ropa")
    p.add_argument("--nombre")
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--camaras", nargs="*")
    op = p.parse_args(argumentos)

    config = json.loads(op.config.read_text(encoding="utf-8"))
    config["ropa"] = leer_ropa(op.ropa or config["ropa"])
    nombre_salida = op.nombre or op.config.stem
    escena = esc.escena_vacia()
    esc.configurar_eevee(escena)
    raiz = construir_personaje(config)
    camaras = esc.estudio_de_presentacion(escena)

    destino = PROYECTO / "biblioteca/personajes" / f"{nombre_salida}.blend"
    destino.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True)
    caras = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"LISTO: {destino} ({len(bpy.data.objects)} objetos, {caras} caras base)")

    escena.render.resolution_percentage = op.escala
    tomas = [(n, None) for n in op.camaras or camaras] if op.render else []
    if op.expresiones is not None:
        tomas += [("retrato", e) for e in op.expresiones or EXPRESIONES]
    for camara, expresion in tomas:
        poner_expresion(raiz, expresion)
        ruta = PROYECTO / "salida/imagenes" / f"{nombre_salida}_{expresion or camara}.png"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        esc.renderizar(escena, camaras[camara], ruta)
        print(f"IMAGEN: {ruta}")


if __name__ == "__main__":
    main()
