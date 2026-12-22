"""Comprueba cada marca de cada escenario con un personaje puesto: cruces con muebles, piso y cámaras.

Uso: blender --background --factory-startup --python scripts/probar_escenarios.py -- [--escenarios bar_dia ruta_noche] [--imagenes CARPETA]
"""
import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PROYECTO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.escenarios import ESCENARIOS  # noqa: E402
from estudio3d.receta import actuar  # noqa: E402
from estudio3d.tomas import ENCUADRES, Toma  # noqa: E402

PERMITIDO = .035        # metros que la ropa puede hundirse en un asiento o una mesa


BLANDO = .08            # lo mismo, en cosas mullidas
MULLIDOS = ("Colchon", "Acolchado", "Sillon", "Butaca")


def arbol_de(objeto, grafo):
    ev = objeto.evaluated_get(grafo)
    malla = ev.to_mesh()
    malla.calc_loop_triangles()
    puntos = [ev.matrix_world @ v.co for v in malla.vertices]
    caras = [tuple(c.vertices) for c in malla.loop_triangles]
    ev.to_mesh_clear()
    return puntos, caras


def probar(nombre, marca, imagenes=None):
    t = Toma(0, 2)
    t.escenario(nombre)
    raiz, rig = t.ubicar("joven", marca)
    avisos = []
    for tipo in t.encuadres:
        t.camara_lista(tipo, rig)
        c = t.col.objects[-1]
        cara = rig.matrix_world @ rig.pose.bones["cabeza"].matrix @ Vector((0, .10, 0))
        v = cara - c.location
        if not t._libre(c.location.copy(), cara, -Vector((v.x, v.y, 0)).normalized()):
            avisos.append(f"cámara {tipo} tapada")
    t.luz_de_cara(rig)
    actuar(t, raiz, rig)
    t.escena.frame_set(30)
    grafo = bpy.context.evaluated_depsgraph_get()
    cuerpo = [(o.name, *arbol_de(o, grafo)) for o in raiz.children if o.type == "MESH" and not o.name.startswith(("Forma", "Diente", "Pestana"))]
    bajo = min(p.z for n, ps, _ in cuerpo if n.startswith("Bota") for p in ps)
    propios = {o.name for o in t.objetos_del_escenario if not o.name.startswith("Mesa")}
    toca, punto, _, _, objeto, _ = t.escena.ray_cast(grafo, raiz.matrix_world @ Vector((0, -.20, .06)), Vector((0, 0, -1)), distance=1)
    while toca and objeto.name not in propios:           # saltea al propio personaje
        toca, punto, _, _, objeto, _ = t.escena.ray_cast(grafo, punto - Vector((0, 0, .001)), Vector((0, 0, -1)), distance=1)
    if not toca or abs(punto.z - bajo) > .03:
        avisos.append(f"pies a {(bajo - punto.z) * 100:.0f} cm del piso" if toca else "sin piso debajo")
    for o in t.objetos_del_escenario:
        if o.type != "MESH" or o.name.startswith(("Pasto", "Hojas", "Alfombra")):
            continue
        ps, cs = arbol_de(o, grafo)
        if not cs:
            continue
        b = BVHTree.FromPolygons(ps, cs)
        for n, pp, pc in cuerpo:
            if n.startswith(("Bota", "Cordon")) and o.name.startswith(("Piso", "Vereda", "Calle", "Playa", "Tierra", "Ruta", "Sendero", "Campo")):
                continue
            if not BVHTree.FromPolygons(pp, pc).overlap(b):
                continue
            hondo = 0
            for q in pp[::3]:
                lugar, normal, _, d = b.find_nearest(q, .4)
                if lugar is not None and (q - lugar).dot(normal) < 0:
                    hondo = max(hondo, d)
            if hondo > (BLANDO if o.name.startswith(MULLIDOS) else PERMITIDO):
                avisos.append(f"{n} entra {hondo * 100:.0f} cm en {o.name}")
    if imagenes:
        r = t.escena.render
        r.resolution_x, r.resolution_y, t.escena.eevee.taa_render_samples = 324, 576, 8
        for tipo, marcador in zip(t.encuadres, [o for o in t.col.objects if o.type == "CAMERA"]):
            if tipo == "corto":
                continue
            t.escena.timeline_markers.clear()
            t.escena.camera, r.filepath = marcador, str(Path(imagenes) / f"{nombre}-{marca}-{tipo}.png")
            bpy.ops.render.render(write_still=True)
    print(f"{'BIEN' if not avisos else 'REVISAR'} {nombre} / {marca} : {'; '.join(avisos[:8]) or 'sin cruces'}", flush=True)
    return not avisos


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--escenarios", nargs="+", choices=ESCENARIOS, default=list(ESCENARIOS))
    p.add_argument("--imagenes")
    op = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    from scripts.crear_toma import ficha_de
    bien = [probar(e, m, op.imagenes) for e in op.escenarios for m in ficha_de(e)["marcas"]]
    print(f"{sum(bien)} de {len(bien)} marcas sin observaciones")


if __name__ == "__main__":
    main()
