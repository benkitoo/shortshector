"""Casa de Caucete (frente, de mañana) y cocina humilde (interior).

frente: la puerta está en el origen y la cámara va del lado de -Y.
cocina: mesa en el origen; la silla queda del lado +Y, mirando a -Y.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

from ..escena import luz
from ..geometria import malla_de_rejilla, ruido
from ..materiales import baldosas, franjas, liso, luminoso, madera, metal_pintado, pared, ruidoso
from .interrogatorio import _silla
from .piezas import Pieza, hojear, texto


def casa_frente(col):
    """Devuelve el color del cielo. La hoja de la puerta es el objeto «Puerta casa»."""
    muro = pared("Pared casa", (.30, .20, .13), (.50, .37, .22), .55)
    tabla = madera("Puerta madera", (.075, .16, .135), True)
    Pieza().caja((0, 10, -.05), (120, 62, .10)).crear("Patio", ruidoso("Tierra", (.30, .215, .135), .25, 2.2, .95, .6), col)
    Pieza().caja((0, -.42, .02), (2.2, .85, .10)).crear("Umbral", ruidoso("Cemento umbral", (.30, .28, .25), .25, 8), col, .012)
    # pared con huecos: puerta (-.45 a .45) y ventana (1.35 a 2.45)
    p = Pieza().caja((-2.35, .1, 1.4), (3.8, .2, 2.8)).caja((.90, .1, 1.4), (.90, .2, 2.8)).caja((3.35, .1, 1.4), (1.8, .2, 2.8))
    p.caja((0, .1, 2.45), (.90, .2, .70)).caja((1.90, .1, .50), (1.10, .2, 1.0)).caja((1.90, .1, 2.45), (1.10, .2, .70)).crear("Frente casa", muro, col)
    # interior oscuro
    oscuro = ruidoso("Interior", (.10, .080, .060), .2, 3)
    Pieza().caja((0, 2.6, 1.4), (4, .1, 2.8)).caja((-1.3, 1.4, 1.4), (.1, 2.4, 2.8)).caja((2.7, 1.4, 1.4), (.1, 2.4, 2.8)).crear("Interior paredes", oscuro, col)
    Pieza().caja((.7, 1.4, .035), (4, 2.5, .07)).caja((.7, 1.4, 2.78), (4, 2.5, .05)).crear("Interior piso y techo", oscuro, col)
    # techo de caña y chapa, con alero
    chapa = madera("Cana del techo", (.17, .11, .06))
    Pieza().caja((-.02, .55, 2.96), (8.7, 2.6, .05), -5).crear("Techo casa", chapa, col)
    t = Pieza()
    for i in range(9):
        t.cano((-4 + i, -.62, 2.80), (-4 + i, .15, 2.87), .045, 10)
    t.crear("Rollizos", madera("Rollizo", (.14, .085, .045)), col)
    m = Pieza()
    for x in (-.47, .47):
        m.caja((x, .0, 1.06), (.07, .10, 2.12))
    m.caja((0, 0, 2.12), (1.01, .10, .07))
    for x in (1.35, 1.90, 2.45):
        m.caja((x, .02, 1.55), (.05, .08, 1.12))
    for z in (1.0, 1.55, 2.10):
        m.caja((1.90, .02, z), (1.15, .08, .05))
    m.crear("Marcos casa", madera("Marco casa", (.12, .15, .13)), col, .004)
    Pieza().caja((1.90, .09, 1.55), (1.10, .01, 1.10)).crear("Vidrio casa", liso("Vidrio casa", (.05, .06, .065), .06), col)
    Pieza().caja((1.63, .075, 1.60), (.48, .012, .98)).crear("Cortina", franjas("Cortina", (.52, .46, .36), (.46, .27, .20), .16), col)
    # la hoja gira sobre su bisagra izquierda y abre hacia adentro
    h = Pieza().caja((.43, 0, 1.05), (.86, .040, 2.06))
    for z in (.50, 1.45):
        h.caja((.43, -.022, z), (.62, .012, .70))
    h = h.crear("Puerta casa", tabla, col, .005)
    h.location = (-.43, .05, .02)
    pic = Pieza().cano((.78, -.02, 1.04), (.78, -.075, 1.04), .010).cano((.79, -.075, 1.04), (.68, -.075, 1.04), .009).crear("Picaporte casa", liso("Bronce casa", (.32, .21, .09), .32, 1), col)
    pic.parent = h
    # patio: macetas, bicicleta de chico y ropa tendida
    barro = ruidoso("Barro cocido", (.34, .14, .075), .25, 14)
    verde = ruidoso("Planta", (.055, .115, .030), .6, 40, .7, 1)
    for i, (x, y, r) in enumerate(((-.95, -.40, .15), (.92, -.30, .13), (1.25, -.42, .17))):
        Pieza().torno((x, y, .02), [(0, 0), (r * .7, 0), (r, r * 1.6), (r * 1.08, r * 1.6), (r * 1.08, r * 1.8), (r * .85, r * 1.75), (0, r * 1.7)], 24).crear(f"Maceta {i}", barro, col)
        rng = np.random.default_rng(i)
        q = Pieza()
        for _ in range(34):
            a, l, s = rng.uniform(0, 2 * np.pi), rng.uniform(.16, .36), rng.uniform(.25, 1)
            q.cano((x, y, r * 1.7), (x + math.cos(a) * l * s, y + math.sin(a) * l * s, r * 1.7 + l), .006, 4)
            q.caja((x + math.cos(a) * l * s, y + math.sin(a) * l * s, r * 1.7 + l), (.055, .045, .012), rng.uniform(-50, 50))
        q.crear(f"Planta {i}", verde, col)
    palo = madera("Palo", (.16, .11, .07))
    Pieza().cano((-4.6, -1.7, 0), (-4.6, -1.7, 1.95), .035).cano((-1.75, -1.2, 0), (-1.75, -1.2, 1.95), .035)\
        .cano((-4.6, -1.7, 1.90), (-1.75, -1.2, 1.90), .004, 6).crear("Tendedero", palo, col)
    prendas = ((.12, .40, .42, (.50, .14, .10), "remera"), (.31, .22, .40, (.14, .27, .42), "pantalon"), (.50, .46, .48, (.55, .52, .44), "remera"),
               (.69, .34, .34, (.55, .40, .12), "remera"), (.87, .27, .52, (.10, .13, .20), "pantalon"))
    for i, (f, w, l, c, tipo) in enumerate(prendas):
        cx, cy, v = -4.6 + 2.85 * f, -1.7 + .5 * f, np.linspace(0, 1, 30)[:, None]
        if tipo == "remera":                              # mangas arriba y cuerpo más angosto
            partes = [(0, np.where(v < .30, 1 - .25 * v, .60 + .04 * v))]
        else:                                             # dos piernas unidas en la cintura
            partes = [(s * .25, np.where(v < .30, .5, .42) * np.ones_like(v)) for s in (-1, 1)]
        for k, (corrido, ancho) in enumerate(partes):
            u = np.linspace(-.5, .5, 13)[None, :] * ancho + corrido
            g = np.stack(np.broadcast_arrays(cx + u * w, cy + u * w * .17 + .030 * np.sin(u * 9 + i) * v + .05 * v, 1.90 - l * v), axis=-1)
            malla_de_rejilla(f"Ropa tendida {i}{k}", g, liso(f"Ropa {i}", c, .9), col, False, grosor=.003, subdivision=1)
    # sierras al fondo
    a = np.linspace(-46, 46, 90)[None, :]
    v = np.linspace(0, 1, 10)[:, None]
    alto = 5.2 + 2.6 * np.sin(a * .13 + 1) + 1.3 * np.sin(a * .37) + .6 * np.sin(a * .9 + 2)
    g = np.stack(np.broadcast_arrays(a, 34 + 6 * v, alto * v), axis=-1)
    g[..., 2] += .8 * ruido(g, (.35, .35, .5)) * v
    malla_de_rejilla("Sierras", g, liso("Sierras", (.115, .135, .20), 1), col, False)
    hojear("Alamos", [(x + .12 * math.sin(k), 3.5, 1.2 + k * .5, .62 - .06 * abs(k - 3)) for x, n in
                      ((-5.6, 11), (-6.6, 13), (-4.7, 10), (5.6, 12), (6.6, 10)) for k in range(n)], 16000, (.075, .125, .030), col, .085)
    sol = bpy.data.lights.new("Sol", "SUN")
    sol.energy, sol.color, sol.angle = 4.2, (1, .86, .66), .02
    o = bpy.data.objects.new("Sol", sol)
    o.rotation_euler = (math.radians(52), 0, math.radians(-38))
    col.objects.link(o)
    luz("Cielo", (3, -6, 6), (0, 0, 1), 120, 6, (.72, .82, 1), col)
    return ((.42, .40, .36, 1), (.10, .20, .38, 1))


def cocina(col):
    muro = pared("Pared cocina", (.21, .27, .24), (.50, .47, .38), 1.2)
    tabla, blanco = madera("Mesa cocina", (.20, .115, .060)), liso("Loza", (.55, .53, .47), .25)
    cano = metal_pintado("Cano cocina", (.05, .05, .052), .5)
    Pieza().caja((0, -.7, -.05), (4.2, 5, .1)).crear("Piso cocina", baldosas("Calcareo", (.28, .20, .15), (.17, .13, .11), .20), col)
    Pieza().caja((0, -.7, 2.65), (4.2, 5, .1)).crear("Techo cocina", liso("Cal", (.42, .40, .34), .95), col)
    Pieza().caja((0, 1.65, 1.3), (4.2, .1, 2.6)).crear("Pared fondo", muro, col)
    Pieza().caja((1.85, -.7, 1.3), (.1, 5, 2.6)).crear("Pared derecha", muro, col)
    # pared izquierda con ventana
    v0, v1, h0, h1, x = -.35, .75, 1.02, 2.05, -1.85
    p = Pieza().caja((x, -.7, h0 / 2), (.1, 5, h0)).caja((x, -.7, (2.6 + h1) / 2), (.1, 5, 2.6 - h1))
    p.caja((x, (v0 - 3.2) / 2, (h0 + h1) / 2), (.1, v0 + 3.2, h1 - h0)).caja((x, (v1 + 1.8) / 2, (h0 + h1) / 2), (.1, 1.8 - v1, h1 - h0)).crear("Pared izquierda", muro, col)
    p = Pieza()
    for y in (v0, (v0 + v1) / 2, v1):
        p.caja((x, y, (h0 + h1) / 2), (.06, .045, h1 - h0))
    for z in (h0, (h0 + h1) / 2, h1):
        p.caja((x, (v0 + v1) / 2, z), (.06, v1 - v0, .045))
    p.crear("Marco ventana", madera("Marco ventana", (.30, .28, .23)), col, .003)
    Pieza().caja((x - .5, (v0 + v1) / 2, (h0 + h1) / 2), (.02, 2.6, 2.2)).crear("Afuera", luminoso("Afuera", (.78, .86, 1.0), 2.4), col).visible_shadow = False
    # mesa, silla y objetos
    Pieza().caja((0, -.20, .725), (1.10, .70, .030)).crear("Tapa", tabla, col, .006)
    p = Pieza()
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.caja((sx * .49, -.20 + sy * .29, .355), (.05, .05, .71))
    p.crear("Patas", tabla, col, .003)
    _silla("Silla cocina", (0, .40, 0), 0, cano, tabla, col)
    mate = Pieza().torno((.26, -.14, .74), [(0, 0), (.030, .002), (.043, .030), (.040, .062), (.030, .080), (.026, .080), (.026, .070), (0, .068)], 24)
    mate.crear("Mate", ruidoso("Calabaza", (.13, .065, .030), .3, 30, .5), col)
    Pieza().cano((.262, -.135, .79), (.292, -.110, .885), .0035, 8).crear("Bombilla", liso("Alpaca", (.50, .48, .44), .25, 1), col)
    Pieza().torno((.40, -.36, .74), [(0, 0), (.060, 0), (.062, .16), (.050, .20), (.030, .225), (.030, .25), (0, .25)], 24).crear("Termo", metal_pintado("Termo", (.06, .13, .11), .3), col)
    Pieza().torno((-.36, -.32, .74), [(0, .008), (.060, .010), (.085, .018), (.088, .018), (.062, 0), (0, 0)], 32).crear("Plato", blanco, col)
    # aparador con pocas cosas
    Pieza().caja((1.05, 1.42, .45), (1.30, .42, .90)).caja((1.05, 1.42, .915), (1.36, .46, .035)).crear("Aparador", madera("Aparador", (.23, .22, .17)), col, .006)
    p = Pieza()
    for i, (dx, r, h) in enumerate(((-.42, .055, .15), (-.24, .045, .20), (.30, .07, .11))):
        p.torno((1.05 + dx, 1.40, .933), [(0, 0), (r, 0), (r, h), (r * .8, h + .01), (0, h + .01)], 20)
    p.crear("Latas", metal_pintado("Latas", (.26, .10, .07), .8), col)
    # la luz de la ventana cruza la mesa
    d = bpy.data.lights.new("Sol cocina", "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 6500, (1, .87, .70), .55, .3, .05
    o = bpy.data.objects.new("Sol cocina", d)
    o.location = (-5.55, -.75, 2.90)
    o.rotation_euler = (Vector((0, .12, 1.15)) - o.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(o)
    luz("Ventana suave", (-1.70, .2, 1.55), (0, .1, 1.0), 45, 1.0, (.80, .88, 1), col)
    luz("Rebote cocina", (1.5, -1.6, 2.2), (0, .3, 1), 9, 1.6, (1, .90, .78), col)
    return ((.085, .095, .10, 1),)


MESES = ((1995, "DICIEMBRE"), (1996, "JULIO"), (1997, "MARZO"), (1998, "FEBRERO"))


def almanaque(col):
    """Almanaque de pared en el origen. Las hojas se llaman «Hoja 0» a «Hoja 3», de la primera a la última."""
    muro = pared("Pared almanaque", (.21, .27, .24), (.44, .41, .33), -5)
    Pieza().caja((0, .05, 0), (4, .1, 4)).crear("Pared", muro, col)
    papel, tinta, rojo = liso("Papel almanaque", (.62, .58, .48), .9), liso("Tinta almanaque", (.035, .035, .04), .8), liso("Rojo", (.42, .045, .035), .8)
    Pieza().caja((0, -.004, .02), (.35, .008, .50)).crear("Carton", liso("Carton", (.30, .22, .13), .9), col, .002)
    Pieza().cano((0, .0, .295), (0, -.020, .298), .004, 8).crear("Clavo", liso("Clavo", (.20, .19, .18), .4, 1), col)
    for k, (anio, mes) in enumerate(MESES):
        y = -.010 - .0022 * (len(MESES) - 1 - k)
        hoja = Pieza().caja((0, 0, -.225), (.33, .0008, .45)).crear(f"Hoja {k}", papel, col)
        hoja.location = (0, y, .25)
        piezas = [texto(f"Anio {k}", str(anio), (0, -.0010, -.075), .098, rojo, col, .0002),
                  texto(f"Mes {k}", mes, (0, -.0010, -.150), .036, tinta, col, .0002)]
        inicio = {1995: 4, 1996: 0, 1997: 5, 1998: 6}[anio]          # 0 = lunes
        dias = {"DICIEMBRE": 31, "JULIO": 31, "MARZO": 31, "FEBRERO": 28}[mes]
        for i in range(dias):
            f, c = divmod(i + inicio, 7)
            piezas.append(texto(f"Dia {k}-{i}", str(i + 1), (-.129 + c * .043, -.0010, -.205 - f * .040), .023, rojo if c == 6 else tinta, col, .0002))
        for t in piezas:
            t.parent = hoja
    luz("Luz almanaque", (-1.1, -1.0, .9), (0, 0, .05), 13, .28, (1, .80, .58), col)
    luz("Relleno almanaque", (1.4, -1.5, -.2), (0, 0, 0), 2.5, 1.0, (.55, .70, 1), col)
    return ((.008, .010, .014, 1),)
