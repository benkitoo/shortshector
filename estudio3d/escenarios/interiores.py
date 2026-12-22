"""Interiores para casos policiales. El personaje mira a -Y, hacia la cámara. Medidas en metros."""
import math

import numpy as np

from ..escena import luz
from ..materiales import baldosas, liso, luminoso, madera, metal_pintado, pared, ruidoso, tela
from .comunes import (FRIA, LUNA, TIBIA, ambiente, cuadro, ficha, foco, habitacion, lampara, libros, luz_de_ventana, mesa, mueble,
                      puerta_cerrada, silla, tubo, velador)
from .piezas import Pieza, texto

NOCHE, DIA = "noche", "dia"


def _parquet():
    return madera("Parquet", (.17, .095, .048))


def _paneles(col, nombre, x0, x1, y, alto, material):
    """Revestimiento de madera en la pared del fondo."""
    p, n = Pieza(), round((x1 - x0) / .62)
    p.caja(((x0 + x1) / 2, y, alto / 2), (x1 - x0, .04, alto)).caja(((x0 + x1) / 2, y - .035, alto), (x1 - x0, .06, .06))
    for i in range(n):
        p.caja((x0 + (i + .5) * (x1 - x0) / n, y - .028, alto * .52), ((x1 - x0) / n - .12, .02, alto * .74))
    p.crear(nombre, material, col, .004)


def dormitorio(col, momento):
    """Dormitorio sencillo: cama, mesa de luz, cómoda y ventana."""
    v = (-.75, .55, 1.0, 2.1)
    habitacion(col, pared("Pared dormitorio", (.24, .25, .29), (.38, .37, .35), -5), _parquet(), ventana=v)
    tabla = madera("Mueble dormitorio", (.14, .075, .038))
    # cama contra la pared del fondo, a la derecha
    Pieza().caja((.95, 1.74, .62), (1.28, .06, 1.24)).crear("Cabecera", tabla, col, .012)
    Pieza().caja((.95, .74, .20), (1.24, 1.98, .16)).caja((.40, -.18, .07), (.07, .07, .14)).caja((1.50, -.18, .07), (.07, .07, .14)).crear("Cama base", tabla, col, .008)
    Pieza().caja((.95, .74, .37), (1.20, 1.94, .20)).crear("Colchon", liso("Sabana", (.46, .45, .42), .95), col, .045)
    Pieza().caja((.95, .42, .455), (1.30, 1.34, .070)).caja((.95, -.27, .33), (1.30, .05, .30)).crear("Acolchado", tela("Acolchado", (.12, .16, .24), "algodon"), col, .025)
    Pieza().caja((.95, 1.42, .53), (.72, .40, .13)).crear("Almohada", liso("Funda", (.52, .51, .47), .95), col, .055)
    mueble(col, "Mesa de luz", (.03, 1.52), (.42, .38, .52), tabla, 2)
    velador(col, (.03, 1.50, .52), 34 if momento == NOCHE else 5)
    mueble(col, "Comoda", (-1.25, 1.52), (.95, .46, .88), tabla, 3, 2)
    libros(col, (-1.62, 1.55, .88), .30, .20, 3)
    cuadro(col, (-.55, 1.80, 1.75), (.38, .50), (.16, .20, .24))
    Pieza().caja((-.55, -.35, .010), (1.5, 1.9, .018)).crear("Alfombra", tela("Alfombra", (.20, .10, .085), "algodon"), col, .006)
    luz_de_ventana(col, momento, 2.1, v, (0, .2, .9))
    luz("Rebote", (1.6, -2.4, 2.3), (0, .4, 1), 14 if momento == DIA else 13, 1.6, (1, .92, .82) if momento == DIA else LUNA, col)
    ficha(col, {"cama": dict(lugar=(.55, -.62, 0), giro=-4, pose="sentado", asiento=.46), "ventana": dict(lugar=(-1.15, .15, 0), giro=-25, pose="parado")},
          dict(desde=(.10, -3.4, 1.45), hasta=(.05, -2.9, 1.40), mira=(.15, .6, 1.05), lente=28),
          dict(desde=(-.6, .1, 1.05), hasta=(-.5, .3, 1.0), mira=(.1, 1.5, .68), lente=44))
    return ambiente(momento)


def living(col, momento):
    """Living con sillón, televisor de tubo, mesa ratona y teléfono."""
    v = (-1.0, .5, .95, 2.15)
    habitacion(col, pared("Pared living", (.26, .19, .12), (.42, .36, .26), -5), _parquet(), ancho=2.3, ventana=v)
    pana = tela("Pana", (.21, .085, .050), "algodon")
    Pieza().caja((.10, 1.15, .22), (2.0, .86, .28)).caja((.10, 1.52, .60), (2.0, .20, .62), -6).crear("Sillon", pana, col, .05)
    Pieza().caja((-.97, 1.12, .36), (.20, .88, .56)).caja((1.17, 1.12, .36), (.20, .88, .56)).crear("Sillon brazos", pana, col, .05)
    Pieza().caja((-.37, 1.03, .405), (.90, .68, .13)).caja((.57, 1.03, .405), (.90, .68, .13)).crear("Sillon almohadones", pana, col, .04)
    tabla = madera("Mueble living", (.13, .070, .036))
    mesa(col, (.95, -.75), (.75, .55, .42), tabla)
    Pieza().torno((1.05, -.72, .42), [(0, .006), (.05, .006), (.058, .028), (.062, .028), (.056, 0), (0, 0)]).crear("Cenicero", liso("Vidrio ambar", (.10, .045, .012), .12), col)
    Pieza((.82, -.85, .42), 14).caja((0, 0, .008), (.21, .28, .016)).crear("Revista", ruidoso("Revista", (.30, .12, .08), .6, 5, .5, 0), col)
    # televisor sobre su mueble, contra la pared derecha
    mueble(col, "Mueble TV", (1.95, .15), (.62, .55, .55), tabla, 1, 2)
    Pieza().caja((1.95, .15, .80), (.56, .48, .48)).crear("Televisor", liso("Plastico TV", (.045, .038, .032), .5), col, .02)
    pantalla = luminoso("Pantalla TV", (.45, .62, 1), 2.4) if momento == NOCHE else liso("Pantalla apagada", (.018, .022, .022), .08)
    Pieza().caja((1.90, -.095, .82), (.40, .012, .34)).crear("Pantalla", pantalla, col, .004)
    mueble(col, "Mesa telefono", (-1.55, 1.50), (.46, .40, .66), tabla, 1)
    Pieza().caja((-1.55, 1.48, .695), (.20, .22, .07)).cano((-1.66, 1.48, .765), (-1.44, 1.48, .765), .022).crear("Telefono", liso("Baquelita", (.030, .028, .026), .3), col, .012)
    cuadro(col, (.10, 1.80, 1.68), (.90, .58), (.18, .20, .14))
    cuadro(col, (1.30, 1.80, 1.62), (.30, .38), (.24, .17, .12))
    Pieza().caja((.10, -.30, .010), (2.3, 1.7, .018)).crear("Alfombra", tela("Alfombra living", (.17, .12, .075), "algodon"), col, .006)
    c = Pieza()
    for s in (-1, 1):
        for k in range(6):
            c.cano((-2.23, -.25 + s * (.78 + k * .055), .25), (-2.23, -.25 + s * (.78 + k * .055), 2.28), .034, 10)
    c.crear("Cortinas", tela("Cortina", (.30, .24, .15), "algodon"), col)
    velador(col, (-1.66, 1.62, .66), 30 if momento == NOCHE else 4)
    if momento == NOCHE:
        luz("Luz TV", (1.88, -.14, .85), (0, .3, .9), 16, .38, (.50, .66, 1), col)
    luz_de_ventana(col, momento, 2.3, v, (.1, .5, .8))
    luz("Rebote", (1.6, -2.6, 2.3), (0, .6, 1), 16 if momento == DIA else 18, 1.6, (1, .90, .78) if momento == DIA else LUNA, col)
    ficha(col, {"sillon": dict(lugar=(-.35, .52, 0), giro=4, pose="sentado", asiento=.47), "parado": dict(lugar=(-.9, -.10, .02), giro=-10, pose="parado")},
          dict(desde=(.25, -3.4, 1.45), hasta=(.20, -2.9, 1.38), mira=(.10, .8, .98), lente=28),
          dict(desde=(-.75, .25, 1.05), hasta=(-.9, .45, 1.0), mira=(-1.55, 1.48, .76), lente=48))
    return ambiente(momento)


def oficina_policial(col, momento):
    """Oficina de comisaría: escritorio, máquina de escribir, archiveros y corcho."""
    v = (-.6, .8, 1.05, 2.05)
    habitacion(col, pared("Pared comisaria", (.115, .165, .135), (.42, .39, .30)), baldosas("Mosaico", (.20, .175, .14), (.13, .11, .092)), ancho=2.2, ventana=v)
    chapa, tabla, negro = metal_pintado("Chapa gris", (.17, .185, .175), .5), madera("Escritorio", (.16, .085, .042)), liso("Plastico negro", (.018, .018, .020), .42)
    mesa(col, (0, -.32), (1.45, .74, .74), tabla, .06, chapa)
    Pieza().caja((0, -.655, .46), (1.30, .02, .50)).crear("Escritorio frente", tabla, col)
    silla("Silla policia", (0, .40, 0), 0, metal_pintado("Cano negro", (.030, .031, .033), .4), liso("Tapizado", (.05, .06, .055), .45), col)
    # máquina de escribir, papeles, teléfono y lámpara de escritorio
    Pieza((.44, -.36, .74), -12).caja((0, 0, .045), (.32, .30, .09), 0).caja((0, .09, .115), (.34, .10, .07)).cano((-.20, .09, .15), (.20, .09, .15), .022).crear("Maquina", metal_pintado("Maquina", (.09, .12, .11), .3), col, .012)
    t = Pieza((.44, -.36, .74), -12)
    for f in range(4):
        for k in range(9):
            t.caja((-.115 + k * .029, -.115 + f * .032, .096 + f * .004), (.019, .019, .010))
    t.crear("Teclas", negro, col, .002)
    Pieza((.44, -.36, .74), -12).caja((0, .115, .23), (.21, .003, .19), 8).crear("Hoja en la maquina", liso("Papel", (.58, .55, .47), .9), col)
    for i, (x, g) in enumerate(((-.50, 8), (-.48, -4), (-.51, 2))):
        Pieza((x, -.42, .74 + i * .020), g).caja((0, 0, .009), (.24, .33, .018)).crear(f"Carpeta {i}", ruidoso(f"Cartulina {i}", (.38, .25, .12), .15, 8, .9, .1), col, .002)
    Pieza((-.55, -.10, .74), 20).caja((0, 0, .035), (.19, .21, .07)).cano((-.11, 0, .095), (.11, 0, .095), .021).crear("Telefono", negro, col, .012)
    for i, x in enumerate((1.05, 1.56)):
        mueble(col, f"Archivero {i}", (x, 1.50), (.48, .56, 1.36), chapa, 4)
    p = Pieza()
    for i in range(5):
        p.caja((1.20 + i * .10, 1.48, 1.36 + .06 * (i % 3) + .06), (.30, .22, .11))
    p.crear("Cajas de archivo", ruidoso("Carton", (.27, .18, .09), .2, 6, .9, .2), col, .004)
    # corcho con papeles
    Pieza().caja((-.55, 1.785, 1.62), (1.30, .03, .86)).crear("Corcho marco", tabla, col, .004)
    Pieza().caja((-.55, 1.772, 1.62), (1.22, .02, .78)).crear("Corcho", ruidoso("Corcho", (.27, .165, .080), .4, 30, .95, .4), col)
    azar, a, b = np.random.default_rng(6), Pieza(), Pieza()
    for i in range(11):
        x, z = -1.03 + (i % 4) * .32 + azar.uniform(-.04, .04), 1.88 - (i // 4) * .25 + azar.uniform(-.03, .03)
        (a if i % 3 else b).caja((x, 1.758, z), (azar.uniform(.13, .22), .003, azar.uniform(.13, .20)))
    a.crear("Papeles corcho", liso("Papel corcho", (.55, .52, .44), .9), col)
    b.crear("Avisos corcho", liso("Aviso", (.42, .36, .16), .9), col)
    tubo(col, 0, -.3, 2.65, 62 if momento == NOCHE else 26)
    luz_de_ventana(col, momento, 2.2, v, (0, .2, 1.0), .8)
    if momento == NOCHE:
        foco("Luz foco", (-.15, -.20, 1.45), (-.05, -.35, .74), 26, 110, TIBIA, col, .7, .05)
    ficha(col, {"escritorio": dict(lugar=(0, 0, 0), giro=0, pose="mesa", asiento=.415, mesa=.74), "parado": dict(lugar=(-1.25, .75, 0), giro=-15, pose="parado")},
          dict(desde=(.55, -3.4, 1.55), hasta=(.45, -2.95, 1.50), mira=(.02, .4, 1.12), lente=28),
          dict(desde=(.10, -1.35, 1.15), hasta=(.18, -1.15, 1.10), mira=(.42, -.36, .82), lente=46))
    return ambiente(momento)


def pizarra_investigacion(col, momento):
    """Pared con mapa, fotos sin rostro, notas y piolín rojo. Pensada para detalles y para alguien parado delante."""
    habitacion(col, pared("Pared oficina", (.13, .14, .15), (.30, .30, .28), 1.0), _parquet(), ancho=2.2, frente=-3.2)
    y = 1.78
    Pieza().caja((0, y, 1.55), (2.5, .04, 1.45)).crear("Tablero marco", madera("Marco tablero", (.11, .060, .032)), col, .005)
    Pieza().caja((0, y - .015, 1.55), (2.40, .03, 1.35)).crear("Tablero", ruidoso("Corcho", (.27, .165, .080), .4, 30, .95, .4), col)
    # mapa con calles
    Pieza().caja((0, y - .034, 1.56), (.86, .003, .74)).crear("Mapa", ruidoso("Mapa", (.42, .40, .30), .12, 4, .8, 0), col)
    azar, calles = np.random.default_rng(8), Pieza()
    for k in range(7):
        calles.caja((-.36 + k * .12, y - .036, 1.56), (.007, .002, .72)).caja((0, y - .036, 1.26 + k * .10), (.84, .002, .006))
    calles.cano((-.42, y - .036, 1.28), (.42, y - .036, 1.86), .007, 5).crear("Mapa calles", liso("Calles", (.24, .20, .15), .9), col)
    lugares = [(-.98, 1.98), (-.70, 1.62), (-1.00, 1.22), (.72, 2.02), (1.02, 1.70), (.74, 1.26), (-.62, 2.02), (1.04, 1.18)]
    marcos, fotos, figuras, notas, chinches = Pieza(), Pieza(), Pieza(), Pieza(), Pieza()
    for i, (x, z) in enumerate(lugares):
        if i < 6:
            marcos.caja((x, y - .036, z), (.21, .003, .26))
            fotos.caja((x, y - .039, z + .012), (.18, .002, .205))
            figuras.cano((x, y - .040, z + .045), (x, y - .043, z + .045), .036, 20).caja((x, y - .0415, z - .050), (.115, .003, .080))
        else:
            notas.caja((x, y - .036, z), (.17, .003, .17))
        chinches.cano((x, y - .040, z + .115), (x, y - .058, z + .115), .008, 10)
    for _ in range(7):
        notas.caja((azar.uniform(-1.1, 1.1), y - .0345, azar.uniform(1.0, 2.1)), (azar.uniform(.10, .16), .002, azar.uniform(.08, .15)))
    marcos.crear("Fotos borde", liso("Borde foto", (.52, .50, .44), .6), col)
    fotos.crear("Fotos", ruidoso("Foto gris", (.17, .17, .165), .35, 4, .4, 0), col)
    figuras.crear("Siluetas", liso("Silueta", (.030, .030, .032), .6), col)
    notas.crear("Notas", liso("Nota", (.50, .42, .17), .9), col)
    puntos = [(-.18, 1.70), (.12, 1.44), (.24, 1.78)]
    hilo = Pieza()
    for i, (x, z) in enumerate(lugares[:6]):
        px, pz = puntos[i % 3]
        hilo.cano((x, y - .052, z + .115), (px, y - .050, pz), .0028, 6)
    for px, pz in puntos:
        chinches.cano((px, y - .036, pz), (px, y - .058, pz), .009, 10)
    hilo.crear("Piolin", liso("Piolin rojo", (.50, .020, .015), .8), col)
    chinches.crear("Chinches", liso("Chinche", (.45, .030, .022), .3), col)
    mesa(col, (1.45, .35), (.85, .60, .74), madera("Mesa oficina", (.14, .075, .038)))
    for i in range(3):
        Pieza((1.40 + .02 * i, .32, .74 + i * .022), 9 * i).caja((0, 0, .010), (.24, .33, .020)).crear(f"Carpeta {i}", ruidoso(f"Cartulina {i}", (.38, .25, .12), .15, 8, .9, .1), col, .002)
    for s in (-1, 1):
        foco(f"Aplique {s}", (s * .75, .55, 2.5), (s * .45, 1.78, 1.5), 130, 74, (1, .80, .56), col, .8, .06)
    luz("Relleno", (-1.5, -2.6, 2.2), (0, 0, 1.3), 24, 1.4, (.60, .74, 1), col)
    luz("Contra", (1.9, 1.2, 2.4), (0, .2, 1.3), 15, .5, (1, .82, .60), col)
    ficha(col, {"delante": dict(lugar=(-.95, .35, 0), giro=18, pose="parado")},
          dict(desde=(.15, -3.0, 1.55), hasta=(.10, -2.3, 1.55), mira=(0, 1.7, 1.45), lente=28),
          dict(desde=(-.55, .35, 1.62), hasta=(.25, .45, 1.58), mira=(-.40, 1.78, 1.62), mira_hasta=(.35, 1.78, 1.56), lente=36))
    return ambiente(NOCHE)


def juzgado(col, momento):
    """Sala de audiencias: estrado, banco del acusado y barandas."""
    v = (-1.6, .2, 1.3, 2.9)
    habitacion(col, pared("Pared juzgado", (.22, .19, .14), (.44, .41, .33), -5), _parquet(), ancho=3.2, fondo=3.4, frente=-4.6, alto=3.6, ventana=v)
    nogal = madera("Nogal", (.13, .062, .030))
    _paneles(col, "Revestimiento", -3.2, 3.2, 3.36, 2.3, nogal)
    Pieza().caja((0, 2.6, .15), (4.4, 1.6, .30)).crear("Tarima", nogal, col, .01)
    Pieza().caja((0, 2.05, .78), (3.0, .10, .96)).caja((0, 2.22, 1.28), (3.2, .62, .06)).caja((-1.5, 2.3, .78), (.10, .5, .96)).caja((1.5, 2.3, .78), (.10, .5, .96)).crear("Estrado", nogal, col, .012)
    p = Pieza()
    for i in range(4):
        p.caja((-1.12 + i * .75, 1.99, .78), (.60, .03, .66))
    p.crear("Estrado paneles", nogal, col, .012)
    for i, x in enumerate((-.85, 0, .85)):
        Pieza().caja((x, 2.95, 1.35), (.56, .12, 1.15 + (.25 if i == 1 else 0))).caja((x, 2.72, .78), (.56, .50, .10)).crear(f"Sillon juez {i}", liso("Cuero sillon", (.10, .030, .022), .42), col, .04)
    Pieza((.55, 2.05, 1.31), 15).cano((-.07, 0, .035), (.07, 0, .035), .032, 18).cano((.0, 0, .035), (.0, -.20, .030), .010).crear("Martillo", nogal, col)
    Pieza().torno((0, 3.30, 2.74), [(0, 0), (0, .01)], 8)
    Pieza().cano((0, 3.40, 2.85), (0, 3.36, 2.85), .26, 40).crear("Emblema", liso("Bronce emblema", (.32, .22, .09), .35, 1), col, .01)
    # baranda y silla de quien declara, en el origen
    b = Pieza().caja((-1.95, -.50, .84), (1.9, .08, .07)).caja((1.95, -.50, .84), (1.9, .08, .07))
    for s in (-1, 1):
        for i in range(9):
            b.torno((s * (1.10 + i * .21), -.50, 0), [(.030, 0), (.030, .12), (.017, .22), (.030, .42), (.017, .62), (.030, .80)], 10)
    b.crear("Baranda", nogal, col)
    silla("Silla declarante", (0, .40, 0), 0, nogal, nogal, col)
    for i, (x, g) in enumerate(((-2.3, 0), (2.3, 0))):
        mesa(col, (x, .55), (1.3, .62, .76), nogal)
        Pieza((x, .5, .76), 8).caja((0, 0, .012), (.24, .33, .024)).crear(f"Expediente {i}", ruidoso("Cartulina", (.38, .25, .12), .15, 8), col, .002)
    if momento == DIA:
        luz_de_ventana(col, momento, 3.2, v, (0, .2, .9), 1.7)
    luz("Techo suave", (0, .3, 3.45), (0, .5, 0), 150 if momento == DIA else 125, 2.6, (1, .86, .68), col)
    luz("Relleno", (1.8, -4.0, 2.8), (0, 0, 1), 60, 2.0, (.84, .88, 1), col)
    ficha(col, {"declarante": dict(lugar=(0, 0, 0), giro=0, pose="sentado", asiento=.415), "de_pie": dict(lugar=(.75, -.05, 0), giro=-6, pose="parado")},
          dict(desde=(.35, -4.4, 1.55), hasta=(.25, -3.6, 1.50), mira=(0, 1.6, 1.45), lente=28),
          dict(desde=(1.15, .85, 1.75), hasta=(1.0, 1.0, 1.70), mira=(.52, 2.08, 1.34), lente=46))
    return ambiente(momento)


def pasillo_hospital(col, momento):
    """Pasillo de hospital con tubos, puertas y banco de espera."""
    noche = momento == NOCHE
    muro = pared("Pared hospital", (.17, .27, .25), (.44, .46, .42), 1.25)
    habitacion(col, muro, baldosas("Piso hospital", (.34, .35, .32), (.25, .27, .25), .40), ancho=1.45, fondo=11, frente=-4.2, alto=2.7, techo=(.42, .43, .40))
    hoja, marco = metal_pintado("Puerta hospital", (.30, .36, .34), .25), metal_pintado("Marco hospital", (.22, .23, .22), .4)
    p, m, v = Pieza(), Pieza(), Pieza()
    for s in (-1, 1):
        for y in (3.2, 6.6, 9.6) if s > 0 else (4.6, 8.0):
            x = s * 1.43
            p.caja((x, y, 1.03), (.05, .92, 2.06))
            v.caja((x - s * .028, y, 1.58), (.01, .22, .42))
            m.caja((x, y - .50, 1.05), (.07, .07, 2.12)).caja((x, y + .50, 1.05), (.07, .07, 2.12)).caja((x, y, 2.12), (.07, 1.07, .07))
    p.crear("Puertas", hoja, col, .004)
    m.crear("Marcos", marco, col, .003)
    v.crear("Mirillas", luminoso("Mirilla", (.75, .90, 1), .8) if noche else liso("Vidrio", (.06, .08, .085), .06), col)
    Pieza().caja((-1.40, 3.4, .92), (.05, 15, .11)).caja((1.40, 3.4, .92), (.05, 15, .11)).crear("Pasamanos", madera("Pasamanos", (.20, .12, .065)), col, .006)
    Pieza().caja((0, 10.95, 1.05), (1.7, .06, 2.1)).crear("Puerta vaiven", hoja, col, .004)
    Pieza().caja((-.42, 10.91, 1.55), (.34, .02, .50)).caja((.42, 10.91, 1.55), (.34, .02, .50)).crear("Visores", luminoso("Visor", (.80, .92, 1), 1.6), col)
    texto("Cartel", "GUARDIA", (0, 10.88, 2.35), .20, luminoso("Letras guardia", (1, .10, .06), 3), col, .003)
    # banco de espera contra la pared derecha y camilla al fondo
    a = Pieza()
    for k in range(3):
        a.caja((1.12, .15 + k * .56, .44), (.46, .50, .04)).caja((1.35, .15 + k * .56, .74), (.035, .48, .40))
    a.crear("Asientos", liso("Plastico asiento", (.055, .13, .16), .4), col, .012)
    Pieza().cano((1.12, -.05, .40), (1.12, 1.42, .40), .022).cano((1.12, .05, 0), (1.12, .05, .40), .02).cano((1.12, 1.32, 0), (1.12, 1.32, .40), .02).crear("Asientos patas", marco, col)
    cromo = liso("Acero", (.40, .41, .41), .3, 1)
    c = Pieza()
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.cano((-1.0 + sx * .28, 6.2 + sy * .85, .10), (-1.0 + sx * .28, 6.2 + sy * .85, .72), .016)
        c.cano((-1.0 + sx * .32, 5.3, .92), (-1.0 + sx * .32, 7.1, .92), .014)
    c.caja((-1.0, 6.2, .70), (.64, 1.95, .05)).crear("Camilla", cromo, col)
    Pieza().caja((-1.0, 6.2, .78), (.60, 1.90, .11)).crear("Camilla colchon", liso("Sabana", (.46, .47, .45), .95), col, .03)
    for i, y in enumerate((-2.2, .8, 3.8, 6.8, 9.6)):
        tubo(col, 0, y, 2.7, (56 if noche else 62), (.78, .95, .92), 0, not (noche and i in (1, 3)))
    luz("Relleno", (0, -3.9, 2.0), (0, 0, 1.2), 12 if noche else 34, 1.4, (.80, .92, 1), col)
    ficha(col, {"centro": dict(lugar=(-.15, .2, 0), giro=0, pose="parado"), "fondo": dict(lugar=(.1, 5.0, 0), giro=0, pose="parado"),
                "espera": dict(lugar=(.72, .71, 0), giro=-90, pose="sentado", asiento=.46)},
          dict(desde=(.15, -3.9, 1.40), hasta=(.10, -3.1, 1.42), mira=(0, 4, 1.35), lente=30),
          dict(desde=(-.5, 3.4, 1.35), hasta=(-.3, 4.4, 1.40), mira=(0, 10.9, 1.75), lente=48))
    return ambiente(momento)


def bar(col, momento):
    """Bar de barrio: mesa junto a la ventana, barra y botellas al fondo."""
    v = (-1.1, .7, .85, 2.15)
    habitacion(col, pared("Pared bar", (.15, .065, .045), (.36, .29, .19), 1.1), baldosas("Damero", (.32, .29, .23), (.045, .042, .040), .30), ancho=2.4, fondo=2.9, ventana=v, alto=2.9)
    roble, hierro = madera("Roble", (.15, .078, .038)), metal_pintado("Hierro bar", (.035, .036, .036), .4)
    Pieza().torno((0, -.24, 0), [(.15, 0), (.15, .02), (.035, .05), (.030, .70), (.12, .715), (0, .715)], 28).crear("Mesa pie", hierro, col)
    Pieza().torno((0, -.24, .712), [(0, 0), (.44, 0), (.45, .012), (.44, .028), (0, .028)], 48).crear("Mesa tapa", roble, col)
    silla("Silla bar", (0, .40, 0), 0, roble, roble, col)
    silla("Silla vacia", (.10, -1.02, 0), 172, roble, roble, col)
    Pieza().torno((.17, -.20, .74), [(0, .004), (.055, .006), (.062, .012), (.030, 0), (0, 0)], 28).torno((.17, -.20, .748), [(0, 0), (.022, 0), (.034, .052), (.031, .052), (.020, .006), (0, .006)], 28).crear("Pocillo", liso("Loza", (.55, .53, .47), .25), col)
    Pieza().torno((-.20, -.40, .74), [(0, .004), (.030, .004), (.034, .11), (.031, .11), (.028, .008), (0, .008)], 24).crear("Vaso", liso("Vidrio vaso", (.30, .32, .32), .05), col)
    # barra, estantes y botellas
    Pieza().caja((.35, 1.62, .53), (2.7, .40, 1.06)).crear("Barra", roble, col, .01)
    Pieza().caja((.35, 1.55, 1.08), (2.85, .62, .05)).crear("Barra tapa", ruidoso("Marmol bar", (.16, .15, .14), .3, 3, .25, 0), col, .01)
    e, azar, g = Pieza(), np.random.default_rng(3), {}
    for z in (1.38, 1.80, 2.22):
        e.caja((.45, 2.78, z), (3.2, .22, .035))
        x = -1.0
        while x < 1.95:
            k, r, h = int(azar.integers(4)), azar.uniform(.030, .042), azar.uniform(.22, .30)
            g.setdefault(k, Pieza()).torno((x, 2.77, z + .018), [(0, 0), (r, 0), (r, h * .6), (r * .32, h * .78), (r * .32, h), (0, h)], 14)
            x += azar.uniform(.085, .16)
    e.crear("Estantes", roble, col, .004)
    for k, p in g.items():
        p.crear(f"Botellas {k}", liso(f"Botella {k}", ((.030, .075, .030), (.14, .060, .015), (.22, .22, .20), (.11, .020, .018))[k], .08), col)
    Pieza().caja((.45, 2.89, 1.85), (3.2, .01, 1.0)).crear("Espejo", liso("Espejo", (.20, .20, .19), .12, .9), col)
    noche = momento == NOCHE
    lampara(col, 0, -.24, 1.78, 2.9, 62 if noche else 18, esmalte=(.10, .030, .022))
    for x in (-.4, 1.1):
        foco(f"Luz barra {x}", (x, 1.9, 2.75), (x, 2.7, 1.5), 60 if noche else 22, 95, TIBIA, col, .8, .06)
    luz_de_ventana(col, momento, 2.4, v, (0, .1, .95))
    if noche:
        luz("Neon", (-2.28, -.2, 1.9), (0, .1, 1), 16, .8, (1, .16, .10), col)
    luz("Relleno", (1.8, -3.0, 2.4), (0, .2, 1), 7 if noche else 18, 1.6, (.86, .88, 1), col)
    ficha(col, {"mesa": dict(lugar=(0, 0, 0), giro=0, pose="mesa", asiento=.415, mesa=.74, camaras=["medio", "corto"]), "barra": dict(lugar=(1.35, .72, 0), giro=-12, pose="parado")},
          dict(desde=(.70, -3.35, 1.50), hasta=(.60, -2.9, 1.45), mira=(.05, .5, 1.10), lente=30),
          dict(desde=(.45, -.95, 1.12), hasta=(.38, -.80, 1.06), mira=(.12, -.22, .77), lente=48))
    return ambiente(momento)


def aula(col, momento):
    """Aula vacía de escuela: pizarrón, bancos y ventana."""
    v = (-1.9, .9, 1.0, 2.3)
    habitacion(col, pared("Pared aula", (.12, .20, .22), (.44, .42, .34), 1.2), _parquet(), ancho=2.9, fondo=3.2, frente=-4.6, alto=3.0, ventana=v)
    tabla, cano = madera("Pupitre", (.22, .13, .065)), metal_pintado("Cano pupitre", (.10, .13, .12), .6)
    Pieza().caja((.2, 3.17, 1.62), (3.3, .05, 1.30)).crear("Pizarron marco", tabla, col, .005)
    Pieza().caja((.2, 3.15, 1.62), (3.2, .04, 1.20)).crear("Pizarron", ruidoso("Pizarron", (.030, .062, .046), .35, 1.3, .8, .05), col)
    Pieza().caja((.2, 3.08, .98), (3.2, .10, .025)).crear("Portatizas", tabla, col)
    q = 0
    for fila, y in enumerate((-2.6, -1.35, 1.25)):
        for x in (-1.55, 0, 1.55):
            if fila == 1 and x == 0:
                continue
            Pieza().caja((x, y, .70), (.62, .44, .028), 4).crear(f"Pupitre {q}", tabla, col, .005)
            p = Pieza()
            for s in (-1, 1):
                p.cano((x + s * .27, y - .16, 0), (x + s * .27, y - .16, .68), .013).cano((x + s * .27, y + .16, 0), (x + s * .27, y + .16, .69), .013).cano((x + s * .27, y - .16, .30), (x + s * .27, y + .16, .30), .010)
            p.crear(f"Pupitre patas {q}", cano, col)
            silla(f"Silla aula {q}", (x, y - .52, 0), 180, cano, tabla, col)
            q += 1
    mesa(col, (1.75, 2.35), (1.2, .62, .76), tabla)
    libros(col, (1.45, 2.4, .76), .24, .23, 7)
    Pieza().cano((-2.0, 3.2, 2.45), (-2.0, 3.17, 2.45), .15, 36).crear("Reloj", liso("Cuadrante", (.55, .52, .43), .5), col)
    for i, y in enumerate((-2.2, 1.2)):
        tubo(col, 0, y, 3.0, 20 if momento == DIA else 60, giro=90, prendido=momento == DIA or i == 1)
    luz_de_ventana(col, momento, 2.9, v, (.1, .6, .9), 1.6)
    luz("Relleno", (2.2, -4.0, 2.5), (0, 0, 1), 30 if momento == DIA else 26, 1.8, (.92, .92, 1), col)
    ficha(col, {"frente": dict(lugar=(-.75, 2.35, 0), giro=6, pose="parado"), "pasillo": dict(lugar=(-.02, -.30, 0), giro=0, pose="parado")},
          dict(desde=(.45, -4.35, 1.65), hasta=(.35, -3.7, 1.60), mira=(0, 1.6, 1.25), lente=28),
          dict(desde=(-.5, -.5, 1.30), hasta=(-.3, .2, 1.40), mira=(.4, 3.1, 1.60), lente=34))
    return ambiente(momento)


def deposito(col, momento):
    """Depósito o galpón abandonado: chapas, pallets, tambores y una lámpara."""
    habitacion(col, metal_pintado("Chapa galpon", (.13, .14, .135), .95), ruidoso("Cemento galpon", (.14, .13, .118), .45, 1.4, .55, .6), ancho=3.4, fondo=5.5, frente=-4.6, alto=4.2, techo=(.07, .07, .068),
               ventana=(1.2, 2.8, 2.5, 3.4))
    viga, tabla = metal_pintado("Viga", (.10, .060, .040), .9), madera("Pallet", (.21, .145, .080))
    p = Pieza()
    for y in (-1.8, 1.0, 3.8):
        p.caja((0, y, 4.02), (6.8, .14, .22))
        for s in (-1, 1):
            p.caja((s * 3.28, y, 2.0), (.16, .16, 4.0))
    p.crear("Vigas", viga, col)
    n = Pieza()
    for k in range(34):                                      # nervaduras de la chapa
        n.caja((-3.3 + k * .20, 5.48, 2.1), (.035, .03, 4.2))
    n.crear("Nervaduras", metal_pintado("Chapa galpon 2", (.11, .12, .115), .95), col)
    for i, (x, y, g, h) in enumerate(((2.3, 3.6, 8, 5), (-2.35, 4.2, -6, 3), (2.45, .8, 3, 2))):
        for k in range(h):
            b = Pieza((x, y, k * .145), g + k * 1.5)
            for j in range(6):
                b.caja((-.50 + j * .20, 0, .125), (.13, 1.1, .022))
            for j in (-.45, 0, .45):
                b.caja((0, j, .060), (1.12, .09, .10))
            b.crear(f"Pallet {i}-{k}", tabla, col)
    for i, (x, y, tono) in enumerate(((-2.4, 1.7, (.045, .09, .13)), (-1.78, 2.15, (.21, .060, .030)), (-2.55, 2.45, (.10, .10, .095)))):
        Pieza().torno((x, y, 0), [(0, 0), (.29, 0), (.29, .29), (.302, .30), (.29, .31), (.29, .58), (.302, .59), (.29, .60), (.29, .87), (.27, .88), (0, .87)], 28).crear(f"Tambor {i}", metal_pintado(f"Tambor {i}", tono, .85), col)
    silla("Silla sola", (0, .40, 0), 0, metal_pintado("Cano viejo", (.10, .10, .095), .9), tabla, col)
    c = Pieza()
    for x, y, a in ((1.55, 4.7, .5), (1.1, 4.75, .42), (1.35, 4.72, .36)):
        c.caja((x, y, a / 2 + (.5 if a == .36 else 0)), (a, a, a))
    c.crear("Cajas", ruidoso("Carton", (.24, .155, .075), .2, 6, .9, .2), col, .006)
    noche = momento == NOCHE
    lampara(col, 0, .15, 2.55, 4.2, 300 if noche else 60)
    luz_de_ventana(col, momento, 3.4, (1.2, 2.8, 2.5, 3.4), (.2, .6, .6), 2.2)
    luz("Relleno", (2.6, -4.0, 3.2), (0, .5, 1), 70 if noche else 60, 2.0, (.56, .70, 1), col)
    luz("Contra", (-.3, 5.2, 3.6), (0, .3, 1.2), 60 if noche else 90, 1.0, (.55, .72, 1), col)
    ficha(col, {"silla": dict(lugar=(0, 0, 0), giro=0, pose="sentado", asiento=.415), "parado": dict(lugar=(-.95, .3, 0), giro=6, pose="parado")},
          dict(desde=(.75, -4.3, 1.55), hasta=(.60, -3.6, 1.50), mira=(0, 1.4, 1.55), lente=28),
          dict(desde=(-.6, .2, 1.25), hasta=(-.8, .4, 1.20), mira=(-2.2, 2.0, .65), lente=40))
    return ambiente(momento)


def pasillo_edificio(col, momento):
    """Palier de un edificio de departamentos, con puertas numeradas y luz temporizada."""
    muro = pared("Pared palier", (.17, .12, .085), (.40, .36, .27), 1.05)
    habitacion(col, muro, baldosas("Granito palier", (.24, .22, .19), (.18, .165, .145), .30), ancho=1.35, fondo=6.4, frente=-4.0, alto=2.6)
    nogal, bronce = madera("Puerta depto", (.13, .064, .032), True), liso("Bronce", (.32, .21, .09), .32, 1)
    p, m, t = Pieza(), Pieza(), Pieza()
    for s, y in ((-1, 1.7), (1, 2.9), (-1, 4.6)):
        x = s * 1.33
        p.caja((x, y, 1.02), (.05, .86, 2.04))
        m.caja((x, y - .47, 1.04), (.08, .08, 2.10)).caja((x, y + .47, 1.04), (.08, .08, 2.10)).caja((x, y, 2.10), (.08, 1.02, .08))
        t.cano((x - s * .03, y - .34, 1.0), (x - s * .09, y - .34, 1.0), .022).cano((x - s * .025, y, 1.50), (x - s * .032, y, 1.50), .012)
    p.crear("Puertas", nogal, col, .004)
    m.crear("Marcos", madera("Marco depto", (.10, .050, .026), True), col, .003)
    t.crear("Herrajes", bronce, col)
    puerta_cerrada(col, .0, 6.4, nogal)
    texto("Numero", "3B", (0, 6.345, 1.66), .11, bronce, col, .004)
    Pieza().caja((-1.31, -.6, 1.25), (.03, .09, .13)).crear("Interruptor", luminoso("Interruptor", (1, .45, .12), .8), col, .004)
    Pieza().torno((.98, .95, 0), [(0, 0), (.13, 0), (.17, .30), (.18, .30), (.18, .33), (0, .31)], 24).crear("Maceta", ruidoso("Barro cocido", (.30, .13, .07), .25, 6), col)
    h, azar = Pieza(), np.random.default_rng(4)
    for _ in range(18):
        a, l = azar.uniform(0, 2 * math.pi), azar.uniform(.35, .75)
        h.cano((.98, .95, .30), (.98 + .16 * math.cos(a), .95 + .16 * math.sin(a), .30 + l), .007, 5).caja((.98 + .17 * math.cos(a), .95 + .17 * math.sin(a), .30 + l), (.10, .05, .010), azar.uniform(-60, 60))
    h.crear("Planta", ruidoso("Planta", (.040, .080, .026), .5, 6, .6, 0), col)
    noche = momento == NOCHE
    for i, y in enumerate((-1.2, 1.9, 5.0)):
        prendido = not noche or i != 0
        Pieza().torno((0, y, 2.50), [(0, 0), (.10, .015), (.13, .06), (.13, .10)], 28).crear(f"Foco {i}", luminoso("Plafon", (1, .74, .44), 7) if prendido else liso("Plafon apagado", (.34, .32, .28), .4), col).visible_shadow = False
        if prendido:
            foco(f"Luz foco {i}", (0, y, 2.46), (0, y, 0), 110 if noche else 95, 150, (1, .76, .48), col, .8, .10)
    luz("Relleno", (0, -3.7, 1.9), (0, 0, 1.2), 7 if noche else 26, 1.2, (.62, .76, 1), col)
    ficha(col, {"cerca": dict(lugar=(0, .1, 0), giro=0, pose="parado"), "puerta": dict(lugar=(.05, 4.9, 0), giro=0, pose="parado")},
          dict(desde=(.15, -3.7, 1.35), hasta=(.10, -2.9, 1.38), mira=(0, 3, 1.35), lente=30),
          dict(desde=(.45, 3.9, 1.45), hasta=(.35, 4.4, 1.50), mira=(0, 6.4, 1.45), lente=44))
    return ambiente(momento)


def laboratorio(col, momento):
    """Laboratorio forense: mesada, microscopio, bolsas de evidencia y caja de luz."""
    habitacion(col, pared("Pared laboratorio", (.27, .32, .33), (.45, .47, .46), 1.4), baldosas("Piso laboratorio", (.35, .36, .35), (.29, .30, .30), .40), ancho=2.3, fondo=1.9)
    blanco, acero, negro = metal_pintado("Mueble blanco", (.42, .43, .42), .15), liso("Acero", (.38, .39, .40), .28, 1), liso("Plastico negro", (.018, .018, .020), .42)
    Pieza().caja((0, -.36, .87), (2.1, .70, .035)).crear("Mesada", acero, col, .006)
    p = Pieza()
    for s in (-1, 1):
        p.caja((s * .92, -.36, .43), (.10, .62, .85))
    p.caja((0, -.64, .55), (1.8, .03, .55)).crear("Mesada base", blanco, col, .005)
    m = Pieza((-.48, -.32, .888), 20)                         # microscopio
    m.caja((0, 0, .018), (.17, .23, .036)).caja((0, .085, .17), (.05, .05, .30)).caja((0, -.01, .13), (.13, .13, .012)).cano((0, -.005, .16), (0, -.005, .26), .020)
    m.cano((0, .01, .26), (0, -.115, .37), .026).caja((0, .05, .29), (.055, .13, .05)).crear("Microscopio", blanco, col, .006)
    Pieza((-.48, -.32, .888), 20).cano((-.03, -.10, .36), (-.03, -.15, .40), .013).cano((.03, -.10, .36), (.03, -.15, .40), .013).cano((0, -.005, .135), (0, -.005, .165), .012).crear("Oculares", negro, col)
    b, e = Pieza(), Pieza()
    for x, y, g in ((.30, -.46, 8), (.56, -.40, -12), (.44, -.22, 4)):
        b._sumar([(x + dx, y + dy, .8885 + dz) for dx, dy, dz in ((-.10, -.075, 0), (.10, -.075, 0), (.10, .075, 0), (-.10, .075, 0), (-.08, -.055, .025), (.08, -.055, .025), (.08, .055, .025), (-.08, .055, .025))],
                 [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        e.caja((x, y + .02, .9150), (.11, .045, .001))
    b.crear("Bolsas de evidencia", liso("Bolsa", (.34, .30, .22), .25), col)
    e.crear("Etiquetas", liso("Etiqueta evidencia", (.50, .10, .05), .7), col)
    r = Pieza()
    for k in range(6):
        r.torno((.86 + (k % 3) * .045, -.24 + (k // 3) * .05, .888), [(0, .004), (.012, .008), (.013, .11), (.011, .11), (.010, .012), (0, .010)], 12)
    r.crear("Tubos de ensayo", liso("Vidrio tubo", (.32, .36, .36), .05), col)
    Pieza().caja((0, 1.70, 1.62), (4.0, .32, .035)).caja((0, 1.70, 2.05), (4.0, .32, .035)).crear("Estantes", blanco, col, .004)
    azar, g = np.random.default_rng(9), {}
    for z in (1.638, 2.068):
        x = -1.9
        while x < 1.9:
            k, r_, h = int(azar.integers(3)), azar.uniform(.035, .06), azar.uniform(.12, .22)
            g.setdefault(k, Pieza()).torno((x, 1.68, z), [(0, 0), (r_, 0), (r_, h * .8), (r_ * .5, h * .9), (r_ * .5, h), (0, h)], 16)
            x += r_ * 2 + azar.uniform(.02, .09)
    for k, q in g.items():
        q.crear(f"Frascos {k}", liso(f"Frasco {k}", ((.13, .055, .015), (.36, .38, .37), (.05, .10, .13))[k], .1), col)
    Pieza().caja((-1.05, 1.86, 1.12), (.95, .05, .58)).crear("Caja de luz", blanco, col, .005)
    Pieza().caja((-1.05, 1.832, 1.12), (.87, .01, .50)).crear("Negatoscopio", luminoso("Negatoscopio", (.80, .93, 1), 1.7), col)
    Pieza().caja((-1.22, 1.824, 1.12), (.32, .004, .42)).caja((-.86, 1.824, 1.12), (.32, .004, .42)).crear("Radiografias", ruidoso("Radiografia", (.045, .070, .090), .7, 5, .3, 0), col)
    luz("Luz negatoscopio", (-1.05, 1.78, 1.12), (0, 0, 1.2), 16, .7, (.80, .93, 1), col)
    mueble(col, "Mueble bajo", (.95, 1.62), (2.2, .46, .90), blanco, 3, 4)
    noche = momento == NOCHE
    tubo(col, -.7, -.2, 2.65, 40 if noche else 62, prendido=not noche)
    tubo(col, .7, -.2, 2.65, 52 if noche else 62)
    luz("Relleno", (1.7, -3.0, 2.2), (0, 0, 1.2), 16 if noche else 24, 1.5, FRIA, col)
    ficha(col, {"mesada": dict(lugar=(.02, .28, 0), giro=0, pose="parado"), "adelante": dict(lugar=(1.35, -1.05, 0), giro=-15, pose="parado")},
          dict(desde=(.45, -3.4, 1.60), hasta=(.35, -2.95, 1.55), mira=(0, .6, 1.25), lente=28),
          dict(desde=(.55, -1.25, 1.35), hasta=(.40, -1.10, 1.28), mira=(.05, -.35, .95), lente=42))
    return ambiente(momento)


def interior_auto(col, momento):
    """Interior de un auto, visto por el parabrisas. Quien maneja va en el origen; el acompañante, a su derecha."""
    noche = momento == NOCHE
    cuero, plastico, chapa = ruidoso("Tapizado auto", (.075, .062, .050), .15, 9, .55, .3), liso("Tablero", (.026, .025, .024), .55), liso("Chapa auto", (.045, .062, .090), .28)
    # el volante queda en x = 0; el centro del auto, en x = -.38
    cx = -.38
    for i, x in enumerate((0, -.76)):
        Pieza().caja((x, .30, .30), (.52, .56, .20)).caja((x, .66, .74), (.50, .16, .74), -13).caja((x, .78, 1.22), (.27, .10, .19), -13).crear(f"Butaca {i}", cuero, col, .045)
    Pieza().caja((cx, 1.45, .32), (1.36, .55, .24)).caja((cx, 1.76, .74), (1.36, .16, .70), -14).crear("Asiento trasero", cuero, col, .05)
    Pieza().caja((cx, -.52, .66), (1.46, .30, .20)).caja((cx, -.70, .74), (1.46, .30, .08), -10).caja((0, -.42, .77), (.42, .16, .10)).crear("Tablero", plastico, col, .03)
    Pieza().caja((0, -.335, .775), (.30, .006, .065)).crear("Relojes", luminoso("Relojes", (1, .52, .16), 1.6 if noche else .15), col)
    # volante inclinado, con su columna
    from mathutils import Matrix, Vector
    giro = Matrix.Rotation(math.radians(62), 3, "X")
    centro, aro, n = Vector((0, -.20, .80)), Pieza(), 40
    pt = [centro + giro @ Vector((.185 * math.cos(a), .185 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for i in range(n):
        aro.cano(pt[i], pt[(i + 1) % n], .0135, 10)
    for a in (math.radians(195), math.radians(345), math.radians(90 + 180)):
        aro.cano(centro, centro + giro @ Vector((.18 * math.cos(a), .18 * math.sin(a), 0)), .013, 8)
    aro.cano(centro + giro @ Vector((0, 0, .015)), centro + giro @ Vector((0, 0, -.03)), .05, 24).cano(centro, (0, -.45, .70), .026).crear("Volante", plastico, col)
    # carrocería: parantes, techo, puertas y capot
    p = Pieza().caja((cx, .75, 1.475), (1.34, 1.75, .05)).caja((cx, .75, 1.44), (1.28, 1.70, .02))
    for s in (-1, 1):
        x0, x1 = cx + s * .79, cx + s * .66
        p.cano((x0, -.92, .88), (x1, -.12, 1.46), .032).cano((x0, .78, .86), (x1, .74, 1.46), .038).cano((x0, 2.15, .92), (x1, 1.62, 1.46), .045)
        p.caja((cx + s * .79, .65, .50), (.07, 3.1, .72))
    p.cano((cx - .66, -.12, 1.46), (cx + .66, -.12, 1.46), .030).crear("Carroceria", chapa, col, .010)
    Pieza().caja((cx, .55, -.03), (1.5, 3.2, .06)).crear("Piso auto", plastico, col)
    Pieza().caja((cx, -1.65, .80), (1.52, 1.55, .08), 3).crear("Capot", chapa, col, .03)
    q = Pieza()
    for s in (-1, 1):
        q.caja((cx + s * .745, .45, .60), (.03, 2.0, .46))
    q.crear("Puertas interior", cuero, col, .012)
    Pieza().caja((cx, -.16, 1.36), (.24, .03, .065)).cano((cx, -.14, 1.45), (cx, -.15, 1.38), .008).crear("Espejo", liso("Espejo auto", (.05, .055, .06), .1, .9), col, .008)
    # afuera: ruta y campo que se pierden atrás
    Pieza().caja((cx, 12, -.35), (60, 60, .1)).crear("Campo", ruidoso("Tierra campo", (.15, .125, .075), .35, 1.4), col)
    Pieza().caja((cx, 12, -.29), (6.6, 60, .02)).crear("Ruta", ruidoso("Asfalto", (.050, .050, .053), .35, 6), col)
    l = Pieza()
    for i in range(10):
        l.caja((cx - 1.6, 3 + i * 5, -.275), (.12, 2.6, .006))
    l.crear("Linea", liso("Pintura vial", (.42, .41, .37), .7), col)
    if noche:
        luz("Luz tablero", (0, -.30, .82), (0, .25, 1.15), 1.5, .22, (1, .58, .24), col)
        luz("Luna", (2.2, -2.8, 2.6), (0, .2, 1.1), 42, 1.4, LUNA, col)
        luz("Contra", (cx - .5, 3.6, 1.6), (-.1, .3, 1.15), 34, .7, (1, .72, .44), col)
        for s in (-1, 1):
            Pieza().cano((cx + s * .28, 22, .55), (cx + s * .28, 21.95, .55), .10, 16).crear(f"Auto de atras {s}", luminoso("Faros lejanos", (1, .86, .62), 26), col)
        return _fin_auto(col, ((.014, .018, .034, 1), (.004, .006, .014, 1)))
    from .comunes import sol
    sol(col, 3.6, 50, 40)
    luz("Cielo", (1.2, -4, 3.4), (-.2, .2, 1.1), 90, 2.4, (.80, .88, 1), col)
    return _fin_auto(col, ((.42, .40, .36, 1), (.10, .20, .38, 1)))


def _fin_auto(col, cielo):
    ficha(col, {"conductor": dict(lugar=(0, 0, 0), giro=0, pose="volante", asiento=.40, camaras=["medio", "corto"]), "acompanante": dict(lugar=(-.76, 0, 0), giro=0, pose="sentado", asiento=.40, camaras=["medio", "corto"])},
          dict(desde=(-.20, -2.35, 1.32), hasta=(-.18, -2.05, 1.30), mira=(-.36, .3, 1.12), lente=50),
          dict(desde=(-.42, .62, 1.22), hasta=(-.40, .55, 1.20), mira=(.0, -.30, .84), lente=30), exterior=True, techos=[(-1.4, .6, -2.6, 2.4)])
    return cielo


INTERIORES = {f.__name__: f for f in (dormitorio, living, oficina_policial, juzgado, pasillo_hospital, bar, aula, deposito,
                                      pasillo_edificio, laboratorio, interior_auto)}
