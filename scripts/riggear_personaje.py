"""Agrega el rig a un personaje y lo guarda aparte, sin tocar el archivo original.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/riggear_personaje.py

Lee biblioteca/personajes/hombre_base.blend y crea hombre_base_rig.blend.
Opción (después de "--"): --personaje NOMBRE (por defecto, hombre_base)
"""
import argparse
import json
import sys
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.rig import riggear  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--personaje", default="hombre_base")
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    carpeta = PROYECTO / "biblioteca/personajes"
    config = json.loads((PROYECTO / f"config/personajes/{op.personaje}.json").read_text(encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=str(carpeta / f"{op.personaje}.blend"))
    _, rig = riggear(config)
    destino = carpeta / f"{op.personaje}_rig.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True)
    print(f"LISTO: {destino} ({len(rig.data.bones)} huesos)")


if __name__ == "__main__":
    main()
