"""Dos terrenos separados por una medianera: el jardín de una casa y la obra de al lado."""
import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

from ..escena import luz
from ..geometria import crear_malla
from ..materiales import baldosas, liso, luminoso, madera, metal_pintado, pared, ruidoso
from .comunes import LUNA, arbol, cielo, ficha, foco, frente_de_casa, pasto, sol, suelo
from .piezas import Pieza, hojear

BANCAL = .62                    # altura del jardín sobre el piso de la obra
HUECO = (.95, .30)              # centro y altura, en X y Z, de la parte del terreno que se desmorona


def _tierra(nombre="Tierra jardin", color=(.115, .075, .045)):
    return ruidoso(nombre, color, .5, 5, .97, 1.0)


def _planta(col, nombre, x, y, z=0.0, alto=.7, hojas=16, semilla=0, color=(.050, .095, .030)):
    """Mata de hojas largas que salen de un punto."""
    azar, v, c = np.random.default_rng(semilla), [], []
    for i in range(hojas):
        a, largo = i * 2.4 + azar.uniform(-.3, .3), alto * azar.uniform(.7, 1.1)
        d, l = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        for k in range(7):
            u = k / 6
            p = np.array([x, y, z]) + d * largo * .75 * u ** 1.25 + np.array([0, 0, largo * (1.25 * u - .75 * u * u)])
            ancho = .060 * largo * np.sin(np.pi * min(1, .12 + u * .88)) + .002
            v += [p - l * ancho, p + l * ancho]
        b = i * 14
        c += [(b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2) for k in range(6)]
    return crear_malla(nombre, v, c, ruidoso(f"Hoja {nombre}", color, .4, 4, .5, .1), col)


def jardin_medianera(col, momento):
    """Jardín de una casa con la medianera al fondo. Del otro lado se ve el patio del vecino."""
    muro = pared("Medianera", (.20, .175, .14), (.34, .31, .25), .55)
    suelo(col, "Tierra", _tierra(), -5, 5, -6, 2.2)
    pasto(col, "Pasto jardin", -3.4, 3.4, -4.8, 1.15, 60000, .085, (.075, .115, .032))
    Pieza().caja((0, 2.3, 1.1), (10, .20, 2.2)).caja((-4.6, -1.8, 1.1), (.2, 8.2, 2.2)).caja((4.6, -1.8, 1.1), (.2, 8.2, 2.2)).crear("Medianera", muro, col, .01)
    Pieza().caja((0, 2.3, 2.23), (10, .28, .07)).crear("Medianera remate", ruidoso("Remate", (.27, .15, .10), .3, 9), col, .008)
    for i, (x, y, h) in enumerate(((-3.5, 1.72, .95), (-2.4, 1.80, .70), (-1.35, 1.76, .85), (-.55, 1.66, .45), (1.45, 1.78, .60), (2.1, 1.72, 1.0), (3.4, 1.78, .75))):
        _planta(col, f"Planta {i}", x, y, 0, h, 17, i, ((.050, .095, .030), (.075, .105, .030), (.040, .080, .040))[i % 3])
    hojear("Enredadera", [(-4.0 + .33 * k, 2.17, 1.75 + .30 * np.sin(k * 1.7), .30) for k in range(8)], 2600, (.040, .072, .024), col, .055)
    arbol(col, 3.5, .45, .80, 4)
    # borde de ladrillos del cantero y una silla de jardín vacía
    p = Pieza()
    for k in range(34):
        p.caja((-4.3 + k * .26, 1.24 + .015 * (k % 3 - 1), .035), (.23, .11, .10))
    p.crear("Borde cantero", ruidoso("Ladrillo cantero", (.24, .115, .070), .35, 9), col, .008)
    blanco = metal_pintado("Hierro silla", (.36, .36, .33), .7)
    s = Pieza((.30, .70, 0), 28)
    s.torno((0, 0, .43), [(0, 0), (.22, 0), (.22, .025), (0, .025)], 28)
    for a, b in ((-.16, -.15), (.16, -.15), (-.16, .15), (.16, .15)):
        s.cano((a, b, .43), (a * 1.25, b * 1.25, 0), .012, 8)
    for a in np.linspace(-.17, .17, 6):
        s.cano((a, .18, .44), (a * 1.05, .24, .90 - a * a * 2.5), .009, 8)
    s.cano((-.18, .24, .82), (.18, .24, .82), .012, 8).crear("Silla jardin", blanco, col)
    # el terreno vecino
    suelo(col, "Patio vecino", baldosas("Patio vecino", (.26, .17, .12), (.21, .13, .09), .30), -5, 5, 2.4, 9.5)
    frente_de_casa(col, 0, 9.8, 7.6, 3.5, ((.16, .13, .10), (.42, .38, .30)), momento, 1)
    hojear("Seto vecino", [(-4 + k * .5, 6.9, .55, .45) for k in range(5)], 3500, (.045, .080, .028), col, .06)
    if momento == "dia":
        sol(col, 3.6, 50, -34)
        luz("Cielo", (2, -5, 6), (0, 0, .8), 130, 6, (.72, .82, 1), col)
    else:
        luz("Luna", (-3.8, -4.5, 6.5), (0, .8, .4), 620, 1.2, LUNA, col)
        luz("Luna del vecino", (3, 5.4, 5.5), (0, 6, 0), 170, 2.5, LUNA, col)
        foco("Luz de la casa", (2.6, -5.4, 2.4), (.2, 1.7, .4), 420, 62, (1, .68, .36), col, .8, .08)
    ficha(col, {"pasto": dict(lugar=(.35, -.35, 0), giro=0, pose="parado")},
          dict(desde=(.35, -4.6, 1.30), hasta=(.25, -3.9, 1.32), mira=(0, 2, 1.05), lente=30),
          dict(desde=(-.55, -2.9, .20), hasta=(-.30, -1.7, .24), mira=(.15, 2.2, .62), lente=32), exterior=True)
    return cielo(momento)


def _terron(nombre, radio, semilla, material, col):
    """Cascote irregular, con el origen en el centro."""
    malla, bm = bpy.data.meshes.new(nombre), bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    corrido = Vector((semilla * 3.1, semilla * 1.7, 0))
    estira = Vector((1, 1, 1)) + .30 * noise.noise_vector(corrido)
    for v in bm.verts:
        n = v.co.normalized()
        r = radio * (1 + .40 * noise.noise(n * 1.3 + corrido) + .20 * noise.noise(n * 3.5 + corrido) + .09 * noise.noise(n * 9 + corrido))
        v.co = Vector((n.x * estira.x, n.y * estira.y, n.z * .85 * estira.z)) * r
    bm.to_mesh(malla)
    bm.free()
    malla.shade_smooth()
    malla.attributes.new("pos_reposo", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array([v.co[:] for v in malla.vertices], np.float32).ravel())
    malla.materials.append(material)
    o = bpy.data.objects.new(nombre, malla)
    col.objects.link(o)
    return o


def obra_medianera(col):
    """Obra con la medianera a medio levantar. Los objetos «Terron» se pueden animar: ver `desmoronar`."""
    ladrillo, cemento = ruidoso("Ladrillo hueco", (.33, .145, .080), .35, 7, .9, .5), ruidoso("Cemento obra", (.27, .26, .24), .3, 8, .92, .6)
    suelo(col, "Contrapiso", ruidoso("Contrapiso", (.21, .195, .17), .4, 3, .95, .8), -5, 5, -6, 1.75)
    # medianera nueva, en escalera, y la vieja del otro costado
    p, j = Pieza(), Pieza()
    azar = np.random.default_rng(5)
    for f in range(12):
        z, fin = .10 + f * .195, .10 - .22 * max(0, f - 1)
        x = -4.6 + (.17 if f % 2 else 0)
        while x + .33 < fin:
            p.caja((x + .165, 1.90 + azar.uniform(-.004, .004), z), (.318, .18, .180))
            x += .335
        if x > -4.4:
            j.caja(((-4.6 + x) / 2, 1.905, z), (x + 4.6, .155, .195))
    p.crear("Medianera nueva", ladrillo, col, .006)
    j.crear("Mezcla", cemento, col)
    Pieza().caja((3.65, 1.92, 1.15), (3.3, .22, 2.3)).crear("Medianera vieja", pared("Medianera vieja", (.20, .175, .14), (.36, .33, .27), 1.0), col, .02)
    # corte del terreno del jardín, con el hueco que tapan los terrones
    xs, zs, v = np.linspace(-.35, 2.15, 90), np.linspace(0, BANCAL, 26), []
    for z in zs:
        for x in xs:
            hondo = .42 * np.exp(-((x - HUECO[0]) / .34) ** 4 - ((z - HUECO[1] - .04) / .25) ** 4)
            r = noise.noise(Vector((x * 3, z * 4, 1))) * .07 + noise.noise(Vector((x * 11, z * 11, 4))) * .025
            v.append((x, 1.86 - .16 * (1 - z / BANCAL) + hondo + r, z))
    n = len(xs)
    crear_malla("Corte de tierra", v, [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(len(zs) - 1) for i in range(n - 1)], _tierra("Tierra corte", (.105, .066, .039)), col)
    borde = [v[(len(zs) - 1) * n + i] for i in range(n)]
    crear_malla("Jardin vecino", borde + [(x, 9.0, BANCAL) for x in xs], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], _tierra(), col)
    suelo(col, "Jardin vecino izq", _tierra(), -5, -.30, 2.02, 9, BANCAL)
    suelo(col, "Jardin vecino der", _tierra(), 2.10, 5, 2.04, 9, BANCAL)
    pasto(col, "Pasto vecino", -4.8, 4.8, 2.25, 6.5, 20000, .14, (.075, .115, .032)).location.z = BANCAL
    for i, (x, y, h) in enumerate(((-.15, 2.5, .60), (1.75, 2.55, .85), (2.5, 2.9, .75), (.75, 3.4, .55))):
        _planta(col, f"Planta {i}", x, y, BANCAL, h, 16, i + 20)
    arbol(col, -1.6, 4.9, .95, 6)
    Pieza().caja((0, 9.2, 2.2), (12, .3, 4.4)).crear("Casa del fondo", pared("Casa del fondo", (.17, .15, .13), (.38, .34, .27), 1.0), col)
    m, h = Pieza(), Pieza()
    for x in (-1.5, 1.6):
        h.caja((x, 9.04, 2.15), (1.2, .02, 1.15))
        for d in (-.62, 0, .62):
            m.caja((x + d, 9.02, 2.15), (.07, .06, 1.25))
        for z in (1.55, 2.75):
            m.caja((x, 9.02, z), (1.32, .06, .07))
    h.crear("Vidrios del fondo", liso("Vidrio fondo", (.030, .038, .045), .1), col)
    m.crear("Marcos del fondo", madera("Marco fondo", (.16, .09, .05)), col, .004)
    # terrones que rellenan el hueco
    material, azar, k = _tierra("Tierra corte", (.105, .066, .039)), np.random.default_rng(3), 0
    for hondo, radio, cantidad in ((.27, .085, 18), (.15, .080, 28), (.075, .062, 56)):
        for i in range(cantidad):
            a, r, tam = i * 2.39996, ((i + .5) / cantidad) ** .5, radio * azar.uniform(.75, 1.2)
            x, z = HUECO[0] + .33 * r * np.cos(a), max(HUECO[1] + .04 + .24 * r * np.sin(a), tam * .8)
            o = _terron(f"Terron {k:02d}", tam, k + 1, material, col)
            o.location, o.rotation_euler = (x, 1.70 + .16 * z / BANCAL + hondo, z), azar.uniform(-3, 3, 3)
            k += 1
    # cascotes fijos: en el corte, para que el hueco no se distinga antes de tiempo, y sueltos en el piso
    for i in range(130):
        en_piso, tam = i >= 90, azar.uniform(.022, .058)
        x, z = azar.uniform(-.30, 2.10), azar.uniform(.03, .56)
        if not en_piso and abs(x - HUECO[0]) < .36 and abs(z - HUECO[1] - .04) < .27:
            continue
        o = _terron(f"Cascote {i}", tam * (.6 if en_piso else 1), i + 200, material, col)
        o.location = (x, 1.66 - abs(azar.normal(0, .13)), tam * .3) if en_piso else (x, 1.70 + .16 * z / BANCAL + tam * .35, z)
        o.rotation_euler = azar.uniform(-3, 3, 3)
    # materiales de obra
    p = Pieza((-1.95, .55, 0), 12)
    for z in range(5):
        for a in range(4):
            for b in range(2 if z < 4 else 1):
                p.caja((-.52 + a * .345, -.10 + b * .20, .095 + z * .188), (.33, .185, .18))
    p.crear("Pila de ladrillos", ladrillo, col, .006)
    b = Pieza()
    for i, (x, y, z, g) in enumerate(((2.55, .75, .08, 0), (2.60, .78, .23, 0), (2.50, .72, .38, 0))):
        b.caja((x, y, z), (.62, .42, .145))
    b.crear("Bolsas de cemento", ruidoso("Papel cemento", (.33, .29, .22), .25, 5, .9, .3), col, .045)
    c = Pieza().torno((1.95, .35, 0), [(0, .01), (.115, .01), (.145, .27), (.152, .27), (.120, 0), (0, 0)], 28)
    c.crear("Balde", liso("Plastico balde", (.045, .045, .048), .5), col)
    Pieza().caja((-3.1, 1.55, 1.05), (.05, .05, 2.1)).caja((-3.9, 1.55, 1.05), (.05, .05, 2.1)).caja((-3.5, 1.5, 1.35), (1.4, .28, .045)).crear("Andamio", madera("Tabla obra", (.30, .20, .11)), col, .004)
    Pieza().caja((.12, 1.64, .60), (.045, .045, 1.2)).crear("Estaca", madera("Estaca", (.30, .20, .11), True), col, .003)
    Pieza().cano((-4.4, 1.77, 1.12), (.12, 1.66, 1.12), .0022, 5).crear("Tanza", luminoso("Tanza", (.75, .62, .10), .25), col)
    sol(col, 3.8, 48, -42, (1, .90, .74))
    luz("Cielo", (2, -5, 6), (0, 0, .8), 150, 6, (.72, .82, 1), col)
    ficha(col, {"frente_al_muro": dict(lugar=(.30, .62, 0), giro=172, pose="parado"), "obra": dict(lugar=(-.5, -.2, 0), giro=0, pose="parado")},
          dict(desde=(-.55, -3.6, 1.55), hasta=(-.40, -3.0, 1.55), mira=(.25, 1.9, 1.05), lente=32),
          dict(desde=(.35, -.75, .75), hasta=(.55, -.35, .66), mira=(.95, 1.9, .34), lente=38), exterior=True)
    return cielo("dia")
