"""Partes compartidas por los escenarios: habitaciones, ventanas, luces, muebles, autos y árboles.

Cada escenario termina con `ficha(...)`, que guarda dónde se ubica el personaje y desde dónde filma la cámara.
"""
import json
import math

import bpy
import numpy as np
from mathutils import Vector

from ..escena import luz
from ..materiales import liso, luminoso, madera, metal_pintado, pared, ruidoso
from .interrogatorio import _silla as silla                                  # noqa: F401
from .piezas import Pieza, hojear

TIBIA, FRIA, LUNA = (1, .74, .46), (.72, .84, 1), (.42, .58, 1)


def ficha(col, marcas, general, detalle=None, **extra):
    """Guarda marcas y cámaras en la colección, así viajan con el archivo del escenario.

    marcas: {nombre: dict(lugar=(x, y, z), giro=grados, pose="parado" | "sentado" | "mesa" | "volante", ...)}.
    general y detalle: dict(desde, hasta, mira, lente). Los planos medio y corto salen solos de cada marca.
    extra: patrullero=(x, y, giro), techos=[(x0, x1, y0, y1), ...] donde no cae lluvia, y exterior=True.
    """
    camaras = {"general": general}
    if detalle:
        camaras["detalle"] = detalle
    col["ficha"] = json.dumps({"marcas": marcas, "camaras": camaras, **extra})


def foco(nombre, posicion, destino, potencia, angulo, color, col, blando=.6, tamano=.08):
    d = bpy.data.lights.new(nombre, "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = potencia, color, math.radians(angulo), blando, tamano
    o = bpy.data.objects.new(nombre, d)
    o.location = posicion
    o.rotation_euler = (Vector(destino) - Vector(posicion)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(o)
    return o


def sol(col, fuerza=4.0, inclinacion=52, giro=-38, color=(1, .87, .68)):
    d = bpy.data.lights.new("Sol", "SUN")
    d.energy, d.color, d.angle = fuerza, color, .02
    o = bpy.data.objects.new("Sol", d)
    o.rotation_euler = (math.radians(inclinacion), 0, math.radians(giro))
    col.objects.link(o)
    return o


def cielo(momento):
    """Colores de horizonte y altura para exteriores."""
    return {"dia": ((.42, .40, .36, 1), (.10, .20, .38, 1)), "atardecer": ((.52, .27, .16, 1), (.10, .13, .24, 1)),
            "noche": ((.034, .044, .078, 1), (.007, .010, .024, 1))}[momento]


def ambiente(momento):
    """Luz pareja para interiores."""
    return ((.075, .082, .090, 1),) if momento == "dia" else ((.030, .037, .055, 1),)


# ---------------------------------------------------------------- habitaciones

def habitacion(col, muro, piso, ancho=2.1, fondo=1.8, frente=-3.6, alto=2.65, ventana=None, techo=(.40, .38, .33), zocalo=(.09, .06, .04)):
    """Caja de paredes x = ±ancho. `ventana` = (y0, y1, z0, z1) abre un hueco en la pared izquierda."""
    largo, medio, a = fondo - frente, (fondo + frente) / 2, ancho
    Pieza().caja((0, medio, -.05), (2 * a + .2, largo + .2, .1)).crear("Piso", piso, col)
    Pieza().caja((0, medio, alto + .05), (2 * a + .2, largo + .2, .1)).crear("Techo", liso("Techo", techo, .95), col)
    Pieza().caja((0, fondo + .05, alto / 2), (2 * a + .2, .1, alto)).caja((a + .05, medio, alto / 2), (.1, largo, alto))\
        .caja((0, frente - .05, alto / 2), (2 * a + .2, .1, alto)).crear("Paredes", muro, col)
    x = -a - .05
    if ventana:
        y0, y1, z0, z1 = ventana
        p = Pieza().caja((x, medio, z0 / 2), (.1, largo, z0)).caja((x, medio, (alto + z1) / 2), (.1, largo, alto - z1))
        p.caja((x, (frente + y0) / 2, (z0 + z1) / 2), (.1, y0 - frente, z1 - z0)).caja((x, (fondo + y1) / 2, (z0 + z1) / 2), (.1, fondo - y1, z1 - z0))
        p.crear("Pared ventana", muro, col)
        m = Pieza()
        for y in (y0, (y0 + y1) / 2, y1):
            m.caja((x + .02, y, (z0 + z1) / 2), (.07, .045, z1 - z0))
        for z in (z0, z1):
            m.caja((x + .02, (y0 + y1) / 2, z), (.07, y1 - y0, .05))
        m.crear("Marco ventana", madera("Marco ventana", (.30, .28, .23)), col, .003)
    else:
        Pieza().caja((x, medio, alto / 2), (.1, largo, alto)).crear("Pared ventana", muro, col)
    z = Pieza().caja((0, fondo - .008, .05), (2 * a, .016, .10)).caja((a - .008, medio, .05), (.016, largo, .10)).caja((-a + .008, medio, .05), (.016, largo, .10))
    z.crear("Zocalos", liso("Zocalo", zocalo, .5), col, .003)


def luz_de_ventana(col, momento, ancho, ventana, destino, fuerza=1.0):
    """Entra por el hueco de `habitacion`: sol de día, luna y farol de noche."""
    y0, y1, z0, z1 = ventana
    centro, hacia = Vector((-ancho, (y0 + y1) / 2, (z0 + z1) / 2)), Vector(destino)
    lejos = centro + (centro - hacia).normalized() * 3.6
    dia = momento == "dia"
    foco("Luz por la ventana", lejos, hacia, (5200 if dia else 900) * fuerza, 32, (1, .87, .70) if dia else LUNA, col, .3, .05)
    luz("Ventana suave", centro + Vector((.12, 0, 0)), hacia, (42 if dia else 6) * fuerza, 1.0, (.80, .88, 1) if dia else LUNA, col)
    afuera = luminoso("Afuera", (.78, .86, 1.0) if dia else (.05, .08, .16), 2.2 if dia else .5)
    Pieza().caja((-ancho - .75, (y0 + y1) / 2, (z0 + z1) / 2), (.02, y1 - y0 + 2.2, z1 - z0 + 1.6)).crear("Afuera", afuera, col).visible_shadow = False


def velador(col, posicion, potencia=26, color=TIBIA):
    x, y, z = posicion
    Pieza().torno((x, y, z), [(0, 0), (.07, 0), (.07, .015), (.014, .03), (.012, .22), (0, .22)], 20).crear("Velador pie", liso("Bronce velador", (.25, .16, .07), .35, 1), col)
    Pieza().torno((x, y, z + .20), [(.13, 0), (.085, .17)], 24).crear("Velador pantalla", luminoso("Pantalla", (1, .62, .30), 2.2), col).visible_shadow = False
    d = bpy.data.lights.new("Luz velador", "POINT")
    d.energy, d.color, d.shadow_soft_size = potencia, color, .07
    o = bpy.data.objects.new("Luz velador", d)
    o.location = (x, y, z + .29)
    col.objects.link(o)


def tubo(col, x, y, alto, potencia=55, color=(.80, .93, 1), giro=0, prendido=True):
    """Tubo fluorescente de techo. El nombre «Tubo» permite hacerlo parpadear."""
    p = Pieza((x, y, 0), giro)
    p.caja((0, 0, alto - .03), (.16, 1.25, .05)).crear("Tubo base", liso("Chapa tubo", (.35, .35, .33), .5), col)
    Pieza((x, y, 0), giro).cano((0, -.57, alto - .075), (0, .57, alto - .075), .018)\
        .crear("Tubo", luminoso("Tubo encendido", color, 9) if prendido else liso("Tubo apagado", (.30, .32, .33), .3), col).visible_shadow = False
    if prendido:
        luz("Luz tubo", (x, y, alto - .11), (x, y, 0), potencia, .9, color, col)


def lampara(col, x, y, z, alto, potencia=70, color=(1, .80, .56), esmalte=(.030, .060, .050)):
    """Lámpara colgante. El nombre «Foco» permite apagarla o hacerla parpadear."""
    o = Pieza().cano((x, y, z + .13), (x, y, alto), .004, 8).torno((x, y, z), [(.020, .15), (.026, .14), (.034, .115), (.085, .085), (.165, .012), (.170, 0)])\
        .crear("Lampara", metal_pintado("Esmalte", esmalte, .3), col)
    o.modifiers.new("Grosor", "SOLIDIFY").thickness = .003
    Pieza().torno((x, y, z), [(.001, -.005), (.020, .002), (.030, .022), (.026, .045), (.014, .068), (.012, .09)], 20)\
        .crear("Foco", luminoso("Foco encendido", (1, .72, .42), 16), col).visible_shadow = False
    foco("Luz foco", (x, y, z - .02), (x, y, 0), potencia, 146, color, col, .7, .07)


# ---------------------------------------------------------------- muebles

def mesa(col, centro, medidas, material, pata=.05, metal=None):
    """`centro` es (x, y) y `medidas` (ancho, fondo, alto)."""
    (x, y), (a, f, h) = centro, medidas
    Pieza().caja((x, y, h - .015), (a, f, .03)).crear("Mesa tapa", material, col, .005)
    p = Pieza()
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.caja((x + sx * (a / 2 - pata), y + sy * (f / 2 - pata), (h - .03) / 2), (pata, pata, h - .03))
    p.crear("Mesa patas", metal or material, col, .003)


def mueble(col, nombre, centro, medidas, material, cajones=3, puertas=1, tirador=None):
    """Cómoda, archivero o aparador, apoyado en el piso y mirando a -Y."""
    (x, y), (a, f, h) = centro, medidas
    Pieza().caja((x, y, h / 2), (a, f, h)).crear(nombre, material, col, .006)
    p, t = Pieza(), Pieza()
    for i in range(cajones):
        for j in range(puertas):
            cx, cz = x - a / 2 + (j + .5) * a / puertas, (i + .5) * h / cajones
            p.caja((cx, y - f / 2 - .006, cz), (a / puertas - .025, .014, h / cajones - .025))
            t.caja((cx, y - f / 2 - .024, cz + h / cajones * .18), (.09, .018, .014))
    p.crear(nombre + " frentes", material, col, .003)
    t.crear(nombre + " tiradores", tirador or liso("Tirador", (.32, .30, .26), .35, .9), col, .003)


def cuadro(col, centro, medidas, color=(.20, .22, .20), marco=(.10, .055, .03)):
    """Cuadro colgado en la pared del fondo."""
    (x, y, z), (a, h) = centro, medidas
    Pieza().caja((x, y - .012, z), (a + .05, .024, h + .05)).crear("Cuadro marco", madera("Marco cuadro", marco), col, .003)
    Pieza().caja((x, y - .026, z), (a, .006, h)).crear("Cuadro", ruidoso(f"Lamina {x:.1f}", color, .6, 5, .7, .1), col)


def libros(col, desde, largo, alto=.22, semilla=1):
    """Fila de lomos sobre un estante, a lo largo de X."""
    azar, (x, y, z), grupos = np.random.default_rng(semilla), desde, {}
    colores = ((.24, .05, .04), (.06, .10, .17), (.10, .13, .07), (.30, .22, .11), (.09, .07, .06))
    fin = x + largo
    while x < fin:
        a, h = azar.uniform(.018, .045), alto * azar.uniform(.72, 1)
        grupos.setdefault(int(azar.integers(5)), Pieza()).caja((x + a / 2, y, z + h / 2), (a * .94, .15, h))
        x += a
    for k, p in grupos.items():
        p.crear(f"Libros {semilla}-{k}", liso(f"Lomo {k}", colores[k], .7), col, .002)


def puerta_cerrada(col, x, y, material, ancho=.86, alto=2.05, marco=None):
    """Puerta cerrada en la pared del fondo, sin animar."""
    m = Pieza()
    for s in (-1, 1):
        m.caja((x + s * (ancho / 2 + .035), y - .02, alto / 2), (.07, .07, alto))
    m.caja((x, y - .02, alto + .035), (ancho + .14, .07, .07)).crear("Marco puerta", marco or material, col, .004)
    p = Pieza().caja((x, y - .010, alto / 2), (ancho, .035, alto - .01))
    for z, h in ((.52, .72), (1.42, .82)):
        p.caja((x, y - .030, z), (ancho * .70, .010, h))
    p.crear("Puerta", material, col, .004)
    q = x - ancho / 2 + .08
    Pieza().cano((q, y - .02, 1.02), (q, y - .085, 1.02), .010).cano((q - .01, y - .085, 1.02), (q + .11, y - .085, 1.02), .009)\
        .crear("Picaporte", liso("Bronce", (.32, .21, .09), .32, 1), col)


# ---------------------------------------------------------------- exteriores

def arbol(col, x, y, escala=1.0, semilla=0, hojas=(.045, .085, .022), cantidad=6000):
    corteza, e, s = ruidoso("Corteza", (.075, .052, .036), .5, 16, .95, .9), escala, semilla
    p = Pieza().cano((x, y, -.05), (x + .05 * e, y, 1.5 * e), .115 * e, 12).cano((x + .05 * e, y, 1.45 * e), (x - .10 * e, y + .1 * e, 3.0 * e), .085 * e, 10)
    p.cano((x + .03 * e, y, 1.7 * e), (x + .75 * e, y + .2 * e, 3.1 * e), .055 * e, 8).cano((x, y, 2.1 * e), (x - .75 * e, y - .1 * e, 3.2 * e), .05 * e, 8)
    p.crear(f"Arbol {s} tronco", corteza, col)
    if cantidad:
        hojear(f"Arbol {s} copa", [(x + dx * e, y + dy * e, dz * e, r * e) for dx, dy, dz, r in
                                   ((0, .1, 3.5, .85), (.8, .2, 3.3, .65), (-.8, 0, 3.4, .7), (.2, -.4, 4.0, .75))], cantidad, hojas, col, .085 * e)


def pasto(col, nombre, x0, x1, y0, y1, cantidad, alto=.30, color=(.085, .115, .035), hueco=None, semilla=3, ancho=1.0):
    """Matas de pasto. `hueco` = (x, y, radio) queda libre y `ancho` afina las hojas."""
    azar = np.random.default_rng(semilla)
    n = cantidad
    c = np.stack([azar.uniform(x0, x1, n), azar.uniform(y0, y1, n)], 1)
    if hueco:
        c = c[np.hypot(c[:, 0] - hueco[0], c[:, 1] - hueco[1]) > hueco[2] * azar.uniform(.8, 1.3, len(c))]
        n = len(c)
    a, h, w = azar.uniform(0, 2 * np.pi, n), alto * azar.uniform(.35, 1.1, n), (.010 + .012 * azar.random(n)) * ancho
    d, incl = np.stack([np.cos(a), np.sin(a)], 1), azar.normal(0, .35, (n, 2)) * h[:, None]
    v = np.zeros((n, 3, 3))
    v[:, 0, :2], v[:, 1, :2], v[:, 2, :2], v[:, 2, 2] = c - d * w[:, None], c + d * w[:, None], c + incl, h
    from ..geometria import crear_malla
    return crear_malla(nombre, v.reshape(-1, 3), np.arange(n * 3).reshape(-1, 3).tolist(), ruidoso(f"Pasto {nombre}", color, .6, 2, .8, 0), col)


def farol(col, x, y, prendido, alto=4.6, brazo=.9, hacia=-1, potencia=900):
    """Farol de calle. El nombre «Farol» permite hacerlo parpadear."""
    hierro = metal_pintado("Hierro farol", (.045, .050, .050), .5)
    fy = y + hacia * brazo
    Pieza().cano((x, y, 0), (x, y, alto), .055).cano((x, y, alto - .05), (x, fy, alto + .12), .032).caja((x, fy, alto + .12), (.16, .42, .09)).crear("Farol poste", hierro, col)
    vidrio = luminoso("Farol encendido", (1, .62, .28), 14) if prendido else liso("Farol apagado", (.35, .34, .30), .3)
    Pieza().caja((x, fy, alto + .065), (.12, .34, .03)).crear("Farol", vidrio, col).visible_shadow = False
    if prendido:
        foco("Luz farol", (x, fy, alto + .03), (x, fy + hacia * .15, 0), potencia, 118, (1, .64, .32), col, .8, .10)


def frente_de_casa(col, x, ancho, y, alto, colores, momento, semilla=0):
    """Fachada sencilla con puerta y ventana. `y` es el plano del frente."""
    muro, s = pared(f"Fachada {semilla}", *colores, .75), semilla
    Pieza().caja((x, y + .15, alto / 2), (ancho, .3, alto)).crear(f"Fachada {s}", muro, col)
    Pieza().caja((x, y + .02, alto + .05), (ancho + .06, .46, .12)).crear(f"Cornisa {s}", muro, col, .01)
    px, vx = x - ancho * .27, x + ancho * .18
    marco, tabla = metal_pintado("Marco fachada", (.20, .19, .16), .5), madera(f"Puerta fachada {s}", ((.10, .05, .03), (.06, .09, .08), (.13, .09, .05))[s % 3], True)
    Pieza().caja((px, y - .005, 1.03), (.86, .05, 2.06)).crear(f"Puerta fachada {s}", tabla, col, .004)
    m = Pieza()
    for lado in (-1, 1):
        m.caja((px + lado * .47, y - .015, 1.05), (.07, .07, 2.12)).caja((vx + lado * .58, y - .015, 1.55), (.06, .07, 1.24))
    m.caja((px, y - .015, 2.12), (1.0, .07, .07)).caja((vx, y - .015, .95), (1.24, .07, .06)).caja((vx, y - .015, 2.15), (1.24, .07, .06)).caja((vx, y - .015, 1.55), (.04, .06, 1.2))
    m.crear(f"Marcos fachada {s}", marco, col, .003)
    prendida = momento == "noche" and s % 2 == 0
    vidrio = luminoso(f"Ventana prendida {s}", (1, .58, .26), 1.3) if prendida else liso("Vidrio fachada", (.030, .038, .045), .08)
    Pieza().caja((vx, y - .004, 1.55), (1.14, .012, 1.18)).crear(f"Vidrio fachada {s}", vidrio, col)
    if prendida:
        luz(f"Luz ventana {s}", (vx, y - .10, 1.6), (vx, y - 2, .3), 16, 1.0, (1, .66, .34), col)


def perfil(puntos, x0, x1, angosto=0.0):
    """Sólido a partir de un contorno (y, z), estirado entre x0 y x1. `angosto` mete los puntos altos hacia adentro."""
    n, zs = len(puntos), [z for _, z in puntos]
    z0, z1 = min(zs), max(zs)
    v = [(x + (angosto if x == x0 else -angosto) * (z - z0) / (z1 - z0), y, z) for x in (x0, x1) for y, z in puntos]
    return v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]


def auto(col, nombre, x, y, giro, color, luces=False, patrullero=False):
    """Sedán de los 80 y 90, de 4,3 metros. Con giro 0 la trompa mira a -Y. El origen está en el piso, al centro."""
    pintura = metal_pintado(f"Pintura {nombre}", color, .12)
    vidrio, goma, cromo = liso("Vidrio auto", (.012, .016, .020), .05), liso("Goma", (.018, .018, .019), .8), liso("Cromo", (.45, .45, .44), .22, 1)
    def sumar(contorno, x0, x1, material, sufijo, bisel, angosto=0.0):
        p = Pieza((x, y, 0), giro)
        v, c = perfil(contorno, x0, x1, angosto)
        p._sumar(v, c)
        return p.crear(f"{nombre} {sufijo}", material, col, bisel)
    sumar([(-2.12, .30), (-2.15, .58), (-2.05, .74), (-.95, .86), (1.05, .88), (2.02, .84), (2.15, .62), (2.12, .32)], -.83, .83, pintura, "carroceria", .035)
    sumar([(-.98, .85), (-.36, 1.36), (.72, 1.38), (1.28, .87)], -.76, .76, vidrio, "vidrios", .02, .12)
    sumar([(-.42, 1.335), (-.34, 1.385), (.70, 1.405), (.80, 1.345)], -.655, .655, pintura, "techo", .015)
    p = Pieza((x, y, 0), giro)
    for s in (-1, 1):                                             # parantes
        for a, b in (((-.96, .86), (-.37, 1.36)), ((.14, .87), (.14, 1.37)), ((1.25, .88), (.73, 1.375))):
            p.cano((s * .765, a[0], a[1]), (s * .645, b[0], b[1]), .024, 8)
    p.crear(f"{nombre} parantes", pintura, col)
    r, c = Pieza((x, y, 0), giro), Pieza((x, y, 0), giro)
    for s in (-1, 1):
        for ry in (-1.32, 1.30):
            r.cano((s * .66, ry, .30), (s * .845, ry, .30), .30, 28)
            c.cano((s * .80, ry, .30), (s * .853, ry, .30), .165, 20)
    r.crear(f"{nombre} ruedas", goma, col, .02)
    c.caja((0, -2.16, .42), (1.62, .10, .13)).caja((0, 2.16, .42), (1.62, .10, .13)).crear(f"{nombre} cromados", cromo, col, .012)
    f, t = Pieza((x, y, 0), giro), Pieza((x, y, 0), giro)
    for s in (-1, 1):
        f.caja((s * .60, -2.115, .635), (.30, .05, .135))
        t.caja((s * .62, 2.125, .665), (.30, .05, .14))
    f.crear(f"{nombre} faros", luminoso("Faros", (1, .90, .70), 14) if luces else liso("Faros apagados", (.42, .42, .40), .15), col, .006)
    t.crear(f"{nombre} luces traseras", luminoso("Traseras", (1, .04, .02), 3) if luces else liso("Traseras apagadas", (.22, .015, .012), .2), col, .006)
    Pieza((x, y, 0), giro).caja((0, -2.10, .63), (.84, .05, .11)).crear(f"{nombre} parrilla", liso("Parrilla", (.02, .02, .02), .4), col)
    g = math.radians(giro)
    mundo = lambda px, py, pz: (x + px * math.cos(g) - py * math.sin(g), y + px * math.sin(g) + py * math.cos(g), pz)      # noqa: E731
    if luces:
        for s in (-1, 1):
            foco(f"{nombre} haz {s}", mundo(s * .60, -2.24, .64), mundo(s * .75, -9, .10), 1500, 52, (1, .88, .66), col, .7, .05)
    if patrullero:
        Pieza((x, y, 0), giro).caja((0, .12, 1.415), (1.05, .26, .03)).crear(f"{nombre} barral", cromo, col, .004)
        for s, tono, nom in ((-1, (.05, .12, 1), "azul"), (1, (1, .03, .02), "roja")):
            Pieza((x, y, 0), giro).caja((s * .30, .12, 1.485), (.44, .20, .11)).crear(f"Sirena {nom}", luminoso(f"Sirena {nom}", tono, 14), col, .02).visible_shadow = False
            d = bpy.data.lights.new(f"Luz sirena {nom}", "POINT")
            d.energy, d.color, d.shadow_soft_size = 190, tono, .10
            o = bpy.data.objects.new(f"Luz sirena {nom}", d)
            o.location = mundo(s * .34, .12, 1.72)
            col.objects.link(o)
        Pieza((x, y, 0), giro).caja((0, -.10, .60), (1.675, 1.9, .20)).crear(f"{nombre} franja", liso("Franja patrullero", (.55, .55, .52), .4), col)


def suelo(col, nombre, material, x0=-14, x1=14, y0=-9, y1=16, z=0):
    Pieza().caja(((x0 + x1) / 2, (y0 + y1) / 2, z - .06), (x1 - x0, y1 - y0, .12)).crear(nombre, material, col)
