"""Funciones de geometría compartidas por todas las piezas.

Casi todo se modela como una "rejilla": un arreglo (anillos, segmentos, 3) que
después se convierte en una malla de cuadriláteros. Medidas en metros, eje Z
hacia arriba y personaje mirando hacia -Y.
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise


def suave(a, b, x):
    """Transición suave de 0 a 1 entre a y b (acepta a > b)."""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def campana(x, centro, ancho):
    return np.exp(-(((x - centro) / ancho) ** 2))


def interpolar(x, xs, ys):
    """Interpolación cúbica monótona: une estaciones sin ondas indeseadas."""
    x, xs, ys = np.asarray(x, float), np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.concatenate([[d[0]], np.zeros(len(xs) - 2), [d[-1]]])
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            m[i] = 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
    t = np.clip((x - xs[i]) / h[i], 0, 1)
    return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def radio_superelipse(theta, a, b, n):
    """Radio polar de una elipse que se vuelve más cuadrada cuando n crece."""
    return ((np.abs(np.cos(theta)) / a) ** n + (np.abs(np.sin(theta)) / b) ** n) ** (-1 / n)


def angulos(segmentos):
    return np.linspace(0, 2 * np.pi, segmentos, endpoint=False)


def tubo(estaciones, segmentos=24, anillos=24, referencia=(0, -1, 0)):
    """Tubo a lo largo de un recorrido.

    Cada estación es (x, y, z, radio_a, radio_b, cuadratura). radio_a apunta
    hacia `referencia` y radio_b es el perpendicular.
    """
    e = np.asarray(estaciones, float)
    largo = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e[:, :3], axis=0), axis=1))])
    s = np.linspace(0, largo[-1], anillos)
    c = np.stack([interpolar(s, largo, e[:, k]) for k in range(6)], axis=1)
    centro = c[:, :3]
    tangente = np.gradient(centro, axis=0)
    tangente /= np.linalg.norm(tangente, axis=1, keepdims=True)
    ref = np.asarray(referencia, float)
    a = ref - (tangente @ ref)[:, None] * tangente
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(tangente, a)
    th = angulos(segmentos)
    r = radio_superelipse(th[None, :], c[:, 3:4], c[:, 4:5], c[:, 5:6])
    return (centro[:, None] + a[:, None] * (r * np.cos(th))[..., None]
            + b[:, None] * (r * np.sin(th))[..., None])


def redondear_extremo(rejilla, radio, pasos=4, final=True):
    """Agrega anillos que cierran un extremo en forma de cúpula."""
    r = rejilla if final else rejilla[::-1]
    centro = r[-1].mean(axis=0)
    eje = centro - r[-2].mean(axis=0)
    eje /= np.linalg.norm(eje)
    extra = [centro + (r[-1] - centro) * np.cos(t) + eje * radio * np.sin(t)
             for t in np.linspace(0, np.pi / 2 * 0.93, pasos + 1)[1:]]
    r = np.concatenate([r, np.stack(extra)])
    return r if final else r[::-1]


def normales(rejilla, cerrada=True):
    """Normales de una rejilla, orientadas hacia afuera de su eje."""
    if cerrada:
        du = np.roll(rejilla, -1, axis=1) - np.roll(rejilla, 1, axis=1)
    else:
        du = np.gradient(rejilla, axis=1)
    n = np.cross(du, np.gradient(rejilla, axis=0))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    afuera = rejilla - rejilla.mean(axis=1, keepdims=True)
    return n if (n * afuera).sum() >= 0 else -n


def ruido(puntos, escala=(1, 1, 1), semilla=0.0):
    """Ruido Perlin (-1 a 1) evaluado en un arreglo de puntos (..., 3)."""
    p = np.asarray(puntos) * np.asarray(escala) + semilla * 7.31
    return np.array([noise.noise(Vector(q)) for q in p.reshape(-1, 3)]).reshape(p.shape[:-1])


def crear_malla(nombre, vertices, caras, material, coleccion, uv=None, atributos=None,
                subdivision=0, grosor=0.0):
    """Crea el objeto final, con material y sombreado suave.

    `pos_reposo` guarda la posición original de cada vértice: los materiales la
    usan para que la textura no se deslice cuando el personaje se mueva.
    """
    vertices = np.asarray(vertices, float).reshape(-1, 3)
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(vertices.tolist(), [], [tuple(int(i) for i in c) for c in caras])
    malla.attributes.new("pos_reposo", "FLOAT_VECTOR", "POINT").data.foreach_set(
        "vector", vertices.astype(np.float32).ravel())
    for clave, valores in (atributos or {}).items():
        malla.attributes.new(clave, "FLOAT", "POINT").data.foreach_set(
            "value", np.asarray(valores, np.float32).ravel())
    if uv is not None:
        capa = malla.uv_layers.new(name="UVMap")
        capa.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())

    bm = bmesh.new()
    bm.from_mesh(malla)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(malla)
    bm.free()

    malla.polygons.foreach_set("use_smooth", [True] * len(malla.polygons))
    malla.materials.append(material)
    objeto = bpy.data.objects.new(nombre, malla)
    coleccion.objects.link(objeto)
    if grosor:
        m = objeto.modifiers.new("Grosor", "SOLIDIFY")
        m.thickness, m.offset = grosor, 1.0
    if subdivision:
        m = objeto.modifiers.new("Suavizado", "SUBSURF")
        m.levels, m.render_levels = max(0, subdivision - 1), subdivision
    return objeto


def malla_de_rejilla(nombre, rejilla, material, coleccion, cerrada=True, tapas=(False, False),
                     atributos=None, quitar=None, **opciones):
    """Convierte una rejilla en malla. `quitar` es una máscara de vértices sobrantes."""
    filas, cols = rejilla.shape[:2]
    # UV en metros, para que las telas mantengan la misma escala en toda prenda.
    paso = np.roll(rejilla, -1, axis=1) - rejilla
    ancho = np.linalg.norm(paso, axis=2).mean(axis=0)
    u = np.concatenate([[0], np.cumsum(ancho)])
    alto = np.linalg.norm(np.diff(rejilla, axis=0), axis=2).mean(axis=1)
    v = np.concatenate([[0], np.cumsum(alto)])
    caras, uv = [], []
    for i in range(filas - 1):
        for j in range(cols if cerrada else cols - 1):
            k = (j + 1) % cols
            cara = (i * cols + j, i * cols + k, (i + 1) * cols + k, (i + 1) * cols + j)
            if quitar is not None and all(quitar.flat[q] for q in cara):
                continue
            caras.append(cara)
            uv += [(u[j], v[i]), (u[j + 1], v[i]), (u[j + 1], v[i + 1]), (u[j], v[i + 1])]
    vertices = rejilla.reshape(-1, 3)
    atributos = {k: np.asarray(a).reshape(-1) for k, a in (atributos or {}).items()}
    for activa, fila in zip(tapas, (0, filas - 1)):
        if activa:
            centro = len(vertices)
            vertices = np.vstack([vertices, rejilla[fila].mean(axis=0)])
            atributos = {k: np.append(a, a[fila * cols]) for k, a in atributos.items()}
            for j in range(cols):
                caras.append((fila * cols + j, fila * cols + (j + 1) % cols, centro))
                uv += [(u[j], v[fila]), (u[j + 1], v[fila]), (u[j], v[fila])]
    objeto = crear_malla(nombre, vertices, caras, material, coleccion, uv, atributos, **opciones)
    if quitar is not None:
        bm = bmesh.new()
        bm.from_mesh(objeto.data)
        bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context="VERTS")
        bm.to_mesh(objeto.data)
        bm.free()
    return objeto


def vertices_de(rejilla, tapas=(False, False)):
    """Vértices en el mismo orden que usa malla_de_rejilla."""
    v = [rejilla.reshape(-1, 3)] + [rejilla[f].mean(axis=0)[None] for a, f in zip(tapas, (0, -1)) if a]
    return np.vstack(v)


def espejo(rejilla):
    """Refleja una pieza izquierda para obtener la derecha."""
    return rejilla * np.array([-1, 1, 1])


def fundir(nombre, objetos, material, coleccion, voxel, suavizado=4, reduccion=1.0):
    """Une varias piezas cerradas en una sola superficie continua."""
    bm = bmesh.new()
    for o in objetos:
        bm.from_mesh(o.data)
    temporal = bpy.data.meshes.new("temporal")
    bm.to_mesh(temporal)
    bm.free()
    for o in objetos:
        bpy.data.meshes.remove(o.data)
    objeto = bpy.data.objects.new("temporal", temporal)
    coleccion.objects.link(objeto)
    m = objeto.modifiers.new("Fundir", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    m = objeto.modifiers.new("Alisar", "SMOOTH")
    m.factor, m.iterations = 0.5, suavizado
    if reduccion < 1:
        m = objeto.modifiers.new("Reducir", "DECIMATE")
        m.ratio = reduccion
    evaluado = objeto.evaluated_get(bpy.context.evaluated_depsgraph_get())
    resultado = evaluado.to_mesh()
    vertices = np.array([v.co[:] for v in resultado.vertices])
    caras = [tuple(p.vertices) for p in resultado.polygons]
    evaluado.to_mesh_clear()
    bpy.data.meshes.remove(temporal)
    return crear_malla(nombre, vertices, caras, material, coleccion)
