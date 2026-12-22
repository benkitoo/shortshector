"""Crea un escenario reutilizable en biblioteca/escenarios/NOMBRE.blend.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/crear_escenario.py -- --escenario sala_interrogatorio
"""
import argparse
import sys
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.escena import configurar_eevee, escena_vacia, poner_cielo  # noqa: E402
from estudio3d.escenarios import ESCENARIOS  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--escenario", choices=ESCENARIOS, default="sala_interrogatorio")
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    escena = escena_vacia()
    configurar_eevee(escena)
    col = bpy.data.collections.new(op.escenario)
    escena.collection.children.link(col)
    cielo = ESCENARIOS[op.escenario](col)
    if cielo:                               # uno o dos colores; queda anotado para quien use el escenario
        poner_cielo(escena, *cielo)
        col["cielo"] = [c for color in cielo for c in color]
    destino = PROYECTO / f"biblioteca/escenarios/{op.escenario}.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True)
    print(f"LISTO: {destino} ({len(col.objects)} objetos)")


if __name__ == "__main__":
    main()
