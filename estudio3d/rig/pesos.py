"""Pesos de deformación calculados por posición.

La misma regla se aplica a todas las capas de una zona (remera, campera,
bolsillos), así se mueven juntas y no se atraviesan.
"""
import bmesh
import numpy as np

from ..geometria import suave


def _cadena(p, huesos, anchos, art):
    """Reparte pesos a lo largo de una cadena; `anchos` es la zona de mezcla de cada articulación."""
    queda, pesos = np.ones(len(p)), {}
    for i, ancho in enumerate(anchos):
        a, b = (np.array(art[h][1] - art[h][0]) for h in huesos[i:i + 2])
        normal = a / np.linalg.norm(a) + b / np.linalg.norm(b)
        s = suave(-ancho, ancho, (p - np.array(art[huesos[i + 1]][0])) @ (normal / np.linalg.norm(normal)))
        pesos[huesos[i]] = queda * (1 - s)
        queda = queda * s
    pesos[huesos[-1]] = queda
    return pesos


def _repartir(pesos, nuevos):
    """Agrega influencias nuevas y reduce las anteriores en proporción."""
    resto = 1 - sum(nuevos.values())
    pesos = {h: w * resto for h, w in pesos.items()}
    for h, w in nuevos.items():
        pesos[h] = pesos.get(h, 0) + w
    return pesos


def _muslo(p, art):
    return suave(-.085, .085, art["muslo.L"][0].z - p[:, 2])


def torso(p, art, _):
    pesos = _cadena(p, ["pelvis", "columna1", "columna2", "pecho"], [.055, .055, .060], art)
    x, z = np.abs(p[:, 0]), p[:, 2]
    brazo = .36 * suave(.155, .215, x) * suave(1.20, 1.36, z)
    clavicula = .75 * suave(.050, .165, x) * suave(1.27, 1.41, z) * (1 - brazo)
    izq = suave(-.045, .045, p[:, 0])
    muslo = _muslo(p, art)
    nuevos = {}
    for s, lado in ((".L", p[:, 0] > 0), (".R", p[:, 0] <= 0)):
        nuevos["brazo" + s], nuevos["clavicula" + s] = brazo * lado, clavicula * lado
        nuevos["muslo" + s] = muslo * (izq if s == ".L" else 1 - izq)
    return _repartir(pesos, nuevos)


def pierna(p, art, s):
    pesos = _cadena(p, ["muslo" + s, "pantorrilla" + s], [.060], art)
    return _repartir(pesos, {"pelvis": 1 - _muslo(p, art)})


def manga(p, art, s):
    return _cadena(p, ["clavicula" + s, "brazo" + s, "antebrazo" + s], [.045, .055], art)


def bota(p, art, s):
    pierna_ = suave(.080, .135, p[:, 2])
    punta = suave(-.090, -.130, p[:, 1])
    return {"pantorrilla" + s: pierna_, "pie" + s: (1 - pierna_) * (1 - punta), "puntera" + s: (1 - pierna_) * punta}


def cuello(p, art, _):
    return _cadena(p, ["pecho", "cuello", "cabeza"], [.035, .030], art)


def _distancia(p, a, b):
    a, b = np.array(a), np.array(b)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1)


def mano(p, art, s):
    """Cada vértice sigue al dedo más cercano, con mezcla en los nudillos."""
    base = _cadena(p, ["antebrazo" + s, "mano" + s], [.016], art)
    dedos = ("indice", "medio", "anular", "menique")
    d = np.stack([np.min([_distancia(p, *art[f"{n}{i}{s}"][:2]) for i in (1, 2, 3)], axis=0) for n in dedos])
    # pertenencia suave entre dedos vecinos, solo cerca de los nudillos
    cerca = np.exp(-(d - d.min(axis=0)) / .0012)
    cerca /= cerca.sum(axis=0)
    dp = np.min([_distancia(p, *art[f"pulgar{i}{s}"][:2]) for i in (1, 2, 3)], axis=0)
    palma = np.minimum(d.min(axis=0), _distancia(p, *art["mano" + s][:2]) - .018)
    es_pulgar = suave(.004, -.004, dp - palma)
    pesos = {h: np.zeros(len(p)) for h in base}
    for n, parte in [*zip(dedos, cerca * (1 - es_pulgar)), ("pulgar", es_pulgar)]:
        ancho = .010
        for h, w in _cadena(p, ["mano" + s] + [f"{n}{i}{s}" for i in (1, 2, 3)], [ancho, .008, .007], art).items():
            pesos[h] = pesos.get(h, 0) + w * parte
    pesos["antebrazo" + s] = base["antebrazo" + s]
    for h in pesos:
        if h != "antebrazo" + s:
            pesos[h] = pesos[h] * base["mano" + s]
    return pesos


def rigido(hueso):
    return lambda p, art, s: {hueso.replace("*", s): np.ones(len(p))}


UNAS = ("indice3*", "medio3*", "anular3*", "menique3*")
# primera coincidencia por comienzo de nombre
REGLAS = [("Cabeza", rigido("cabeza")), ("Cabello", rigido("cabeza")), ("Ceja", rigido("cabeza")),
          ("Dientes", rigido("cabeza")), ("Oreja", rigido("cabeza")), ("Parpado", rigido("cabeza")),
          ("Pestanas", rigido("cabeza")), ("Ojo", rigido("ojo*")), ("Cuello", cuello),
          ("CamperaManga", manga), ("CamperaPuno", rigido("antebrazo*")), ("Campera", torso), ("Camiseta", torso),
          ("PuloverManga", manga), ("PuloverPuno", rigido("antebrazo*")), ("Pulover", torso), ("RugbyCuello", torso),
          ("Bolsillo", torso), ("Boton", torso), ("Cierre", torso), ("JeanCadera", torso), ("Jean", pierna),
          ("Bota", bota), ("Cordon", bota), ("Mano", mano),
          *((f"Una{i + 1}", rigido(h)) for i, h in enumerate(UNAS))]


def _alisar(objeto, w, pasos):
    """Promedia pesos entre vértices vecinos para suavizar los pliegues."""
    e = np.empty(len(objeto.data.edges) * 2, int)
    objeto.data.edges.foreach_get("vertices", e)
    a, b = e.reshape(-1, 2).T
    n = np.maximum(np.bincount(np.concatenate([a, b]), minlength=w.shape[1]), 1)
    for _ in range(pasos):
        suma = np.stack([np.bincount(a, f[b], w.shape[1]) + np.bincount(b, f[a], w.shape[1]) for f in w])
        w = .5 * w + .5 * suma / n
    return w


def aplicar_pesos(objeto, art):
    """Crea los grupos de vértices de una pieza (máximo 4 huesos por vértice)."""
    regla = next((f for inicio, f in REGLAS if objeto.name.startswith(inicio)), None)
    if regla is None:
        raise ValueError(f"No hay regla de pesos para {objeto.name}: agregala en REGLAS")
    p = np.empty(len(objeto.data.vertices) * 3)
    objeto.data.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    lado = objeto.name[-2:] if objeto.name[-2:] in (".L", ".R") else ""
    if objeto.name.startswith("Boton"):       # un botón no se deforma: usa el peso de su centro
        p = np.repeat(p.mean(axis=0)[None], len(p), axis=0)
    pesos = {h: np.asarray(v, float) for h, v in regla(p, art, lado).items()}
    nombres = [h for h, v in pesos.items() if v.max() > .001]
    w = np.stack([pesos[h] for h in nombres])
    if objeto.name.startswith("Mano"):
        w = _alisar(objeto, w, 10)
    if len(w) > 4:
        w = np.where(w >= np.sort(w, axis=0)[-4], w, 0)
    w = np.where(w < .002, 0, w)
    w /= w.sum(axis=0)
    objeto.vertex_groups.clear()
    for h in nombres:
        objeto.vertex_groups.new(name=h)
    bm = bmesh.new()
    bm.from_mesh(objeto.data)
    capa = bm.verts.layers.deform.verify()
    for i, v in enumerate(bm.verts):
        for g in np.nonzero(w[:, i])[0]:
            v[capa][int(g)] = float(w[g, i])
    bm.to_mesh(objeto.data)
    bm.free()
