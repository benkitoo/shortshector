"""Arma y renderiza una toma sin escribir código: un lugar, un personaje, una cámara y los efectos.

Uso, desde la carpeta del proyecto:
    blender --background --factory-startup --python scripts/crear_toma.py -- --escenario calle_barrio_noche --personaje joven --camara medio --efectos lluvia sirenas

Sin opciones, hace las preguntas una por una. Con --lista, muestra todo lo que hay.
El video queda en salida/videos/tomas/NOMBRE.mp4.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import bpy

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.efectos import EFECTOS  # noqa: E402
from estudio3d.escenarios import ESCENARIOS  # noqa: E402
from estudio3d.personaje.expresiones import EXPRESIONES  # noqa: E402
from estudio3d.receta import MIRADAS, armar  # noqa: E402
from estudio3d.tomas import ENCUADRES, PERSONAJES, Toma  # noqa: E402

# tamaño en porcentaje de 1080 x 1920, muestras y cuadros que se saltea
CALIDADES = {"borrador": (30, 6, 3), "notebook": (67, 12, 2), "final": (100, 24, 1)}


def ficha_de(escenario):
    """Lee las marcas y cámaras sin abrir el escenario entero."""
    with bpy.data.libraries.load(str(PROYECTO / f"biblioteca/escenarios/{escenario}.blend")) as (_, destino):
        destino.collections = [escenario]
    col = destino.collections[0]
    ficha = json.loads(col.get("ficha", '{"marcas": {}, "camaras": {}}'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return ficha


def elegir(titulo, opciones, varias=False):
    """Menú numerado. Enter deja la primera opción, o ninguna si se pueden elegir varias."""
    opciones = list(opciones)
    print(f"\n{titulo}")
    for i, o in enumerate(opciones, 1):
        print(f"  {i:2d}. {o}")
    while True:
        r = input("Números separados por espacios, o Enter para ninguno: " if varias else "Número (Enter = 1): ").split()
        try:
            n = [int(x) for x in r] or ([] if varias else [1])
            if all(1 <= x <= len(opciones) for x in n) and (varias or len(n) == 1):
                return [opciones[x - 1] for x in n] if varias else opciones[n[0] - 1]
        except ValueError:
            pass
        print("No entendí. Escribí los números de la lista.")


def preguntar(op):
    op.escenario = elegir("LUGAR", ESCENARIOS)
    ficha = ficha_de(op.escenario)
    if ficha["marcas"]:
        quien = elegir("PERSONAJE", [*PERSONAJES, "nadie"])
        op.personaje = None if quien == "nadie" else quien
    if op.personaje:
        op.marca = elegir("DÓNDE SE UBICA", ficha["marcas"])
        op.expresion = elegir("EXPRESIÓN", ["neutral", *EXPRESIONES])
        op.mirada = elegir("HACIA DÓNDE MIRA", MIRADAS)
    op.camara = elegir("CÁMARA", [*(ficha["marcas"][op.marca].get("camaras", ENCUADRES) if op.personaje else ()), *ficha["camaras"]])
    op.efectos = elegir("EFECTOS", [n for n in EFECTOS if (ficha.get("exterior") or n not in ("lluvia", "niebla", "relampago"))
                                    and (n != "patrullero" or "patrullero" in ficha)], varias=True)
    op.segundos = float(input("\nDuración en segundos (Enter = 4): ").replace(",", ".") or 4)
    op.calidad = elegir("CALIDAD", CALIDADES)
    op.nombre = input("\nNombre del video (Enter = automático): ").strip() or None


def listar():
    print("LUGARES")
    for nombre in ESCENARIOS:
        f = ficha_de(nombre)
        print(f"  {nombre}: marcas {', '.join(f['marcas']) or 'ninguna'}; cámaras {', '.join([*f['camaras'], *(c for c in ENCUADRES if any(c in m.get('camaras', ENCUADRES) for m in f['marcas'].values()))])}")
    print("PERSONAJES", ", ".join(PERSONAJES), "\nEFECTOS")
    for nombre, f in EFECTOS.items():
        print(f"  {nombre}: {f.__doc__.splitlines()[0]}")
    print("EXPRESIONES neutral,", ", ".join(EXPRESIONES), "\nMIRADAS", ", ".join(MIRADAS), "\nCALIDADES", ", ".join(CALIDADES))


def fondo_en_movimiento(op, salida):
    """Video a partir de una imagen de biblioteca/fondos, con un acercamiento lento. No arma ninguna escena 3D."""
    imagen = PROYECTO / f"biblioteca/fondos/{op.fondo}.jpg"
    if not imagen.exists():
        sys.exit(f"NO SE PUDO ARMAR: no existe {imagen.name}. Mirá biblioteca/fondos.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = bpy.context.scene
    porcentaje, _, salto = CALIDADES[op.calidad]
    r, fin = e.render, round(op.segundos * 30 / salto)
    r.resolution_x, r.resolution_y, r.fps = *(round(v * porcentaje / 200) * 2 for v in (1080, 1920)), 30 // salto
    e.frame_start, e.frame_end = 1, fin
    e.view_settings.view_transform = "Standard"
    tira = e.sequence_editor_create().strips.new_image("Fondo", str(imagen), 1, 1, fit_method="FIT")
    tira.frame_final_duration = fin
    base = tira.transform.scale_x
    for eje in ("scale_x", "scale_y"):
        for cuadro, escala in ((1, 1.01), (fin, 1.08)):
            setattr(tira.transform, eje, base * escala)
            tira.transform.keyframe_insert(eje, frame=cuadro)
    for f in e.animation_data.action.fcurves:
        for k in f.keyframe_points:
            k.interpolation = "LINEAR"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor, r.ffmpeg.gopsize = "MPEG4", "H264", "PERC_LOSSLESS", 15
    destino = salida / f"{op.nombre or 'fondo_' + op.fondo}.mp4"
    r.filepath = str(destino)
    bpy.ops.render.render(animation=True)
    print(f"TOMA LISTA: {destino}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--escenario", choices=ESCENARIOS)
    p.add_argument("--personaje", choices=PERSONAJES)
    p.add_argument("--marca")
    p.add_argument("--camara")
    p.add_argument("--lado", type=int, choices=(-1, 0, 1), default=1)
    p.add_argument("--efectos", nargs="*", default=[], choices=EFECTOS)
    p.add_argument("--expresion", choices=["neutral", *EXPRESIONES], default="neutral")
    p.add_argument("--mirada", choices=MIRADAS, default="camara")
    p.add_argument("--segundos", type=float, default=4)
    p.add_argument("--calidad", choices=CALIDADES, default="borrador")
    p.add_argument("--fondo", help="nombre de una imagen de biblioteca/fondos: hace un video con un acercamiento lento")
    p.add_argument("--nombre")
    p.add_argument("--cuadro", type=int, help="guarda solo ese cuadro, en PNG")
    p.add_argument("--guardar", action="store_true", help="deja también el .blend en animaciones/")
    p.add_argument("--lista", action="store_true")
    argumentos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    op = p.parse_args(argumentos)
    if op.lista:
        return listar()
    salida = PROYECTO / "salida/videos/tomas"
    salida.mkdir(parents=True, exist_ok=True)
    if op.fondo:
        return fondo_en_movimiento(op, salida)
    if not op.escenario:
        preguntar(op)

    inicio = time.time()
    t = Toma(0, op.segundos)
    try:
        armar(t, op.escenario, op.personaje, op.marca, op.camara, op.efectos, op.expresion, op.mirada, op.lado)
    except ValueError as error:
        print(f"NO SE PUDO ARMAR: {error}")
        sys.exit(1)
    e, r = t.escena, t.escena.render
    r.resolution_percentage, e.eevee.taa_render_samples, salto = CALIDADES[op.calidad]
    if op.calidad != "final":
        e.eevee.shadow_pool_size = "256"         # alcanza para tamaños chicos y pide menos memoria
    r.fps, e.frame_step = 30 // salto, salto
    r.resolution_x, r.resolution_y, r.resolution_percentage = *(round(v * r.resolution_percentage / 200) * 2 for v in (1080, 1920)), 100
    nombre = op.nombre or "_".join(x for x in (op.escenario, op.personaje, op.camara, *op.efectos) if x)
    if op.guardar:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(PROYECTO / f"animaciones/{nombre}.blend"), compress=True)
    if op.cuadro:
        e.frame_set(min(op.cuadro, t.fin))
        r.filepath = str(salida / f"{nombre}.png")
        bpy.ops.render.render(write_still=True)
    else:
        r.image_settings.file_format = "FFMPEG"
        r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor, r.ffmpeg.gopsize = "MPEG4", "H264", "PERC_LOSSLESS", 15
        parcial = salida / f"parcial_{nombre}.mp4"
        r.filepath = str(parcial)
        bpy.ops.render.render(animation=True)
        parcial.replace(salida / f"{nombre}.mp4")
    print(f"TOMA LISTA: {salida / nombre}{'.png' if op.cuadro else '.mp4'} ({(time.time() - inicio) / 60:.1f} minutos)")


if __name__ == "__main__":
    main()
