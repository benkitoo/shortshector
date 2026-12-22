"""Exteriores para casos policiales. El personaje mira a -Y, hacia la cámara. Medidas en metros."""
import numpy as np

from ..escena import luz
from ..materiales import baldosas, liso, luminoso, madera, metal_pintado, pared, ruidoso
from .comunes import LUNA, arbol, auto, cielo, farol, ficha, foco, frente_de_casa, pasto, sol, suelo
from .piezas import Pieza, hojear, texto


def _luces(col, momento, luna=(4, -6, 8), potencia=420):
    """Sol o luna según el momento."""
    if momento == "dia":
        sol(col)
        luz("Cielo", (3, -6, 7), (0, 0, 1), 130, 6, (.72, .82, 1), col)
    elif momento == "atardecer":
        luz("Sol bajo", (-8, -6, 3.6), (0, .6, .9), 1900, 1.4, (1, .58, .30), col)
        luz("Cielo", (2, -5, 6), (0, .3, .8), 230, 5, (.62, .70, 1), col)
    else:
        luz("Luna", luna, (0, .5, .5), potencia, 3.5, LUNA, col)


def _asfalto():
    return ruidoso("Asfalto", (.060, .060, .063), .22, 26, .62, .5)


def calle_barrio(col, momento):
    """Calle de barrio con casas bajas, veredas y un auto estacionado."""
    noche = momento == "noche"
    suelo(col, "Calle", _asfalto(), -16, 16, -7, 1.6, -.14)
    suelo(col, "Vereda", baldosas("Vainilla", (.27, .22, .14), (.20, .16, .10), .20), -16, 16, 1.7, 5.2)
    Pieza().caja((0, 1.65, -.06), (32, .16, .14)).crear("Cordon", ruidoso("Granito", (.17, .17, .165), .3, 12), col, .015)
    tonos = (((.13, .10, .09), (.40, .33, .24)), ((.10, .13, .12), (.30, .33, .29)), ((.16, .08, .06), (.42, .28, .20)), ((.12, .12, .13), (.36, .35, .33)))
    x = -10.4
    for i, (a, h) in enumerate(((5.0, 3.3), (4.4, 2.9), (5.2, 3.6), (4.6, 3.0), (5.0, 3.4))):
        frente_de_casa(col, x + a / 2, a - .02, 4.6, h, tonos[i % 4], momento, i)
        x += a
    farol(col, -2.2, 1.95, noche)
    farol(col, 6.5, 1.95, noche)
    arbol(col, 3.1, 2.35, .95, 1)
    auto(col, "Auto", 4.2, .55, 90, (.16, .035, .030))
    _luces(col, momento)
    ficha(col, {"calle": dict(lugar=(-.9, -.35, -.14), giro=0, pose="parado"), "vereda": dict(lugar=(-1.0, 2.75, 0), giro=0, pose="parado")},
          dict(desde=(1.0, -6.6, 1.35), hasta=(.6, -5.9, 1.38), mira=(-.2, 2, 1.45), lente=32),
          dict(desde=(-5.6, -2.6, .55), hasta=(-5.0, -2.4, .60), mira=(3.2, 1.4, .9), lente=38),
          exterior=True, patrullero=(-3.4, .55, 90))
    return cielo(momento)


def ruta(col, momento):
    """Ruta recta entre campos, con un auto en la banquina."""
    noche = momento == "noche"
    suelo(col, "Campo", ruidoso("Tierra campo", (.17, .135, .075), .35, 1.4, .95, .5), -60, 60, -14, 90, -.06)
    Pieza().caja((0, 38, -.03), (6.6, 104, .06)).crear("Ruta", _asfalto(), col)
    blanca, amarilla = Pieza(), Pieza()
    for s in (-1, 1):
        blanca.caja((s * 3.05, 38, .0005), (.11, 104, .001))
    for i in range(18):
        amarilla.caja((0, -11 + i * 5.2, .0005), (.12, 2.6, .001))
    blanca.crear("Linea blanca", liso("Pintura vial", (.42, .41, .37), .7), col)
    amarilla.crear("Linea amarilla", liso("Pintura amarilla", (.45, .30, .05), .7), col)
    pasto(col, "Pasto derecho", 3.7, 16, -7, 34, 16000, .42, (.17, .15, .055))
    pasto(col, "Pasto izquierdo", -16, -3.7, -7, 34, 16000, .42, (.17, .15, .055), semilla=8)
    madero, hilo = madera("Poste", (.13, .095, .06), True), Pieza()
    p = Pieza()
    for s in (-1, 1):
        for i in range(12):
            p.cano((s * 7.2, -4 + i * 4, 0), (s * 7.2, -4 + i * 4, 1.15), .05, 8)
        for z in (.45, .78, 1.08):
            hilo.cano((s * 7.2, -6, z), (s * 7.2, 44, z), .006, 5)
    p.crear("Alambrado postes", madero, col)
    hilo.crear("Alambrado hilos", liso("Alambre", (.20, .19, .18), .5, .8), col)
    for i in range(7):                                       # postes de luz a lo lejos
        Pieza().cano((9.5, 4 + i * 11, 0), (9.5, 4 + i * 11, 7), .10, 8).caja((9.5, 4 + i * 11, 6.6), (1.6, .10, .10)).crear(f"Poste de luz {i}", madero, col)
    for i, (x, y, e) in enumerate(((-12, 20, 1.6), (-10, 32, 1.8), (13, 26, 1.7), (15, 45, 2.0), (-14, 50, 2.1))):
        arbol(col, x, y, e, i, cantidad=2600)
    auto(col, "Auto", 2.9, 3.4, 4, (.28, .27, .24), luces=noche)
    if noche:                                                # un auto que viene de lejos y se refleja en el asfalto
        for s in (-1, 1):
            Pieza().cano((-1.6 + s * .60, 42, .65), (-1.6 + s * .60, 41.95, .65), .11, 20).crear(f"Auto lejano {s}", luminoso("Faros lejanos", (1, .90, .70), 40), col).visible_shadow = False
            foco(f"Haz lejano {s}", (-1.6 + s * .60, 41.8, .65), (-1.2, 0, .25), 9000, 34, (1, .88, .66), col, .8, .10)
    _luces(col, momento, potencia=900)
    ficha(col, {"asfalto": dict(lugar=(-.75, 0, 0), giro=0, pose="parado"), "junto_al_auto": dict(lugar=(1.25, 2.3, 0), giro=-8, pose="parado")},
          dict(desde=(-.9, -6.8, 1.15), hasta=(-.7, -6.0, 1.18), mira=(.35, 6, 1.35), lente=32),
          dict(desde=(-.4, -3.2, .22), hasta=(-.35, -2.4, .24), mira=(.2, 10, .75), lente=30),
          exterior=True, patrullero=(-1.75, 6.5, 0))
    return cielo(momento)


def bosque(col, momento):
    """Claro entre árboles, con tierra, pasto y hojas caídas."""
    suelo(col, "Tierra", ruidoso("Tierra humeda", (.085, .062, .038), .45, 2.4, .95, .9), -18, 18, -9, 22)
    azar = np.random.default_rng(5)
    n = 0
    for _ in range(400):
        x, y = azar.uniform(-10, 10), azar.uniform(-1.5, 19)
        if (y < 9 and abs(x) < 1.8 + .06 * max(0, y)) or (y < 1.5 and abs(x) < 2.8):
            continue
        cerca = y < 9
        arbol(col, x, y, azar.uniform(1.25, 1.9), n, (.032, .052, .018), 2600 if cerca else 1500)
        n += 1
        if n == 42:
            break
    monte = hojear("Monte", [(x, 20.5 + (i % 3) * .8, z, 1.7) for i, x in enumerate(np.linspace(-15, 15, 19)) for z in (.8, 2.6, 4.4, 5.8)], 26000, (.022, .038, .014), col, .20)
    monte.visible_shadow = False
    Pieza().caja((0, 23.5, 3.4), (60, .2, 7.2)).crear("Monte cerrado", ruidoso("Monte cerrado", (.016, .024, .010), .5, 1.5, .95, 0), col)
    pasto(col, "Pasto", -9, 9, -4, 12, 15000, .26, (.060, .080, .026), hueco=(0, .3, 1.7))
    h = np.random.default_rng(2)
    p = Pieza()
    for _ in range(900):
        x, y = h.uniform(-6, 6), h.uniform(-5, 9)
        p.caja((x, y, .012), (.075, .045, .004), h.uniform(-25, 25))
    p.crear("Hojas caidas", ruidoso("Hoja seca", (.20, .105, .035), .6, 3, .9, .1), col)
    Pieza().cano((-1.9, 2.4, .17), (1.3, 3.2, .20), .17, 14).crear("Tronco caido", ruidoso("Corteza caida", (.085, .060, .040), .5, 14, .95, .9), col)
    _luces(col, momento, (3, 9, 9), 1500)
    if momento == "noche":
        luz("Luna de frente", (-3, -5, 6), (0, 0, 1), 260, 3, LUNA, col)
    ficha(col, {"claro": dict(lugar=(0, .2, 0), giro=0, pose="parado")},
          dict(desde=(.5, -5.6, 1.25), hasta=(.35, -4.9, 1.28), mira=(0, 2, 1.45), lente=32),
          dict(desde=(-.8, -2.2, .30), hasta=(-.5, -1.7, .32), mira=(.2, 3, .55), lente=34),
          exterior=True, patrullero=(.2, 8.2, 12))
    return cielo(momento)


def parada_colectivo(col, momento):
    """Refugio de colectivo con banco, sobre una avenida."""
    noche = momento == "noche"
    suelo(col, "Vereda", ruidoso("Cemento alisado", (.20, .19, .175), .18, 9, .8, .4), -14, 14, -1.0, 4.4)
    suelo(col, "Calle", _asfalto(), -14, 14, -9, -1.15, -.14)
    Pieza().caja((0, -1.08, -.06), (28, .16, .14)).crear("Cordon", ruidoso("Granito", (.17, .17, .165), .3, 12), col, .015)
    Pieza().caja((0, 4.5, 1.5), (28, .2, 3.0)).crear("Paredon", pared("Paredon", (.17, .13, .10), (.29, .26, .21), .9), col)
    chapa, tabla = metal_pintado("Chapa refugio", (.055, .10, .13), .6), madera("Asiento", (.15, .085, .045))
    p = Pieza()
    for x in (-1.35, 1.35):
        p.caja((x, .62, 1.2), (.07, .07, 2.4)).caja((x, -.42, 1.2), (.07, .07, 2.4))
    p.caja((0, .10, 2.44), (3.1, 1.6, .06), 3).crear("Refugio", chapa, col, .006)
    Pieza().caja((0, .67, 1.30), (2.7, .03, 1.60)).crear("Refugio fondo", metal_pintado("Chapa fondo", (.12, .14, .14), .75), col)
    Pieza().caja((0, .28, .42), (2.3, .40, .045)).crear("Banco", tabla, col, .006)
    p = Pieza()
    for x in (-.95, .95):
        p.caja((x, .28, .20), (.05, .34, .40))
    p.crear("Banco patas", chapa, col)
    Pieza().cano((1.95, -.55, 0), (1.95, -.55, 2.5), .032).crear("Cartel poste", chapa, col)
    Pieza().caja((1.95, -.58, 2.35), (.46, .03, .52)).crear("Cartel", liso("Cartel parada", (.045, .11, .26), .4), col, .004)
    texto("Cartel texto", "PARADA", (1.95, -.60, 2.35), .095, liso("Letras parada", (.60, .60, .56), .5), col, .001)
    farol(col, -2.9, -.6, noche, 4.8, .8, 1, 700)
    if noche:
        tubo_z = 2.36
        Pieza().cano((-.6, .1, tubo_z), (.6, .1, tubo_z), .018).crear("Tubo", luminoso("Tubo encendido", (.78, .92, 1), 9), col).visible_shadow = False
        luz("Luz tubo", (0, .08, 2.32), (0, .05, 0), 34, 1.0, (.78, .92, 1), col)
    _luces(col, momento, potencia=260)
    ficha(col, {"banco": dict(lugar=(-.35, -.10, 0), giro=0, pose="sentado", asiento=.44), "parado": dict(lugar=(.95, -.62, 0), giro=-10, pose="parado")},
          dict(desde=(.9, -5.4, 1.25), hasta=(.6, -4.7, 1.28), mira=(0, .3, 1.35), lente=34),
          dict(desde=(2.6, -2.7, 1.5), hasta=(2.4, -2.4, 1.6), mira=(1.7, -.2, 2.05), lente=48),
          exterior=True, patrullero=(-3.7, -2.3, 90), techos=[(-1.65, 1.65, -.75, 1.0)])
    return cielo(momento)


def callejon(col, momento):
    """Pasaje angosto entre paredones, con tachos, escalera y una sola luz."""
    ladrillo = pared("Ladrillo", (.15, .075, .050), (.20, .105, .070), 1.3)
    suelo(col, "Piso", ruidoso("Cemento mojado", (.070, .070, .072), .4, 7, .38, .5), -3, 3, -8, 11)
    for s in (-1, 1):
        Pieza().caja((s * 1.75, 1.5, 3), (.3, 19, 6)).crear(f"Paredon {s}", ladrillo, col)
    Pieza().caja((0, 9.2, 2.2), (4, .3, 4.4)).crear("Fondo", pared("Fondo callejon", (.10, .10, .10), (.20, .19, .17), 1.0), col)
    hierro, verde = metal_pintado("Hierro callejon", (.07, .075, .075), .9), metal_pintado("Contenedor", (.045, .095, .060), .9)
    Pieza().caja((1.02, 3.5, .62), (1.05, 1.7, 1.05)).crear("Contenedor", verde, col, .02)
    Pieza().caja((.98, 3.5, 1.19), (1.12, 1.76, .07), 0).crear("Contenedor tapa", hierro, col, .012)
    for i, (x, y) in enumerate(((-1.22, 2.3), (-1.18, 2.95))):
        Pieza().torno((x, y, 0), [(0, 0), (.23, 0), (.27, .68), (.285, .69), (.285, .72), (0, .78)], 24).crear(f"Tacho {i}", hierro, col)
    p = Pieza()
    for z in (3.0, 5.0):                                        # escalera de incendio
        p.caja((-1.15, 4.6, z), (.9, 2.2, .05))
        for k in range(8):
            p.cano((-.72, 3.55 + k * .30, z), (-.72, 3.55 + k * .30, z + .9), .011, 6)
        p.cano((-.72, 3.5, z + .9), (-.72, 5.7, z + .9), .016, 6)
    p.crear("Escalera", hierro, col)
    c = Pieza()
    for x, r in ((-1.55, .05), (1.55, .06)):
        c.cano((x, 6.4, 0), (x, 6.4, 6), r)
    c.crear("Canos", hierro, col)
    b = Pieza()
    for x, y, a, h in ((-1.15, .9, .42, .34), (-1.2, .92, .30, .25), (1.18, 1.75, .45, .40)):
        b.caja((x, y, h / 2 + (.34 if h == .25 else 0)), (a, a * .8, h))
    b.crear("Cajas", ruidoso("Carton", (.24, .155, .075), .2, 6, .9, .2), col, .006)
    if momento == "noche":
        Pieza().caja((1.52, 2.6, 3.05), (.20, .16, .10)).crear("Aplique", hierro, col)
        Pieza().caja((1.42, 2.6, 3.0), (.14, .12, .05)).crear("Farol", luminoso("Farol encendido", (1, .62, .28), 14), col).visible_shadow = False
        foco("Luz farol", (1.36, 2.6, 2.96), (.1, .9, 0), 420, 120, (1, .66, .34), col, .8, .06)
        luz("Contraluz", (0, 8.8, 4.6), (0, 0, 1), 260, 1.6, (.45, .62, 1), col)
        luz("Calle", (.6, -7, 3.2), (0, 0, 1), 60, 2.0, (.55, .68, 1), col)
    else:
        luz("Cielo", (0, 2, 9), (0, 1, 0), 620, 3, (.74, .84, 1), col)
        luz("Calle", (.6, -7, 3.6), (0, 1, 1), 230, 2.6, (1, .92, .82), col)
    ficha(col, {"centro": dict(lugar=(0, .6, 0), giro=0, pose="parado"), "fondo": dict(lugar=(-.1, 5.3, 0), giro=0, pose="parado")},
          dict(desde=(.45, -5.4, 1.15), hasta=(.30, -4.6, 1.20), mira=(0, 3, 1.55), lente=32),
          dict(desde=(-.6, -.9, .35), hasta=(-.4, -.5, .36), mira=(.5, 4, .8), lente=34),
          exterior=True, techos=[(-1.7, -.65, 3.4, 5.8)])
    return cielo(momento)


def estacion_servicio(col, momento):
    """Estación de servicio de ruta: surtidores, techo iluminado y un auto."""
    noche = momento == "noche"
    suelo(col, "Playa", ruidoso("Cemento playa", (.17, .165, .155), .2, 9, .5, .4), -14, 14, -8, 12)
    blanco, rojo, hierro = metal_pintado("Chapa blanca", (.44, .43, .39), .4), metal_pintado("Chapa roja", (.36, .045, .030), .4), metal_pintado("Columna", (.24, .24, .23), .5)
    Pieza().caja((0, 2.1, .075), (1.5, 4.0, .15)).crear("Isla", ruidoso("Cemento isla", (.24, .23, .21), .2, 8), col, .02)
    for i, y in enumerate((1.2, 3.1)):
        Pieza().caja((0, y, .82), (.62, .46, 1.34)).crear(f"Surtidor {i}", blanco, col, .02)
        Pieza().caja((0, y, 1.62), (.66, .50, .26)).crear(f"Surtidor cabezal {i}", rojo, col, .02)
        Pieza().caja((0, y - .235, 1.24), (.44, .012, .26)).crear(f"Surtidor visor {i}", luminoso("Visor", (.55, .80, .62), 1.1 if noche else .15), col)
        Pieza().cano((.33, y, 1.05), (.40, y, .55), .016).cano((.40, y, .55), (.36, y - .05, .95), .016).crear(f"Manguera {i}", liso("Goma", (.02, .02, .02), .6), col)
    for y in (.35, 3.95):
        Pieza().caja((0, y, 2.1), (.20, .20, 4.0)).crear(f"Columna {y}", hierro, col, .01)
    Pieza().caja((0, 2.1, 4.28), (7.4, 6.4, .42)).crear("Techo playa", blanco, col, .02)
    Pieza().caja((0, -1.12, 4.28), (7.42, .03, .26)).crear("Cenefa", rojo, col)
    texto("Cartel", "ESTACIÓN", (0, -1.16, 4.28), .24, luminoso("Letras estacion", (1, .92, .80), 3 if noche else .4), col, .004)
    Pieza().caja((0, 10.5, 1.6), (11, .3, 3.2)).crear("Local", pared("Pared local", (.30, .06, .045), (.44, .42, .37), .6), col)
    vidrio = luminoso("Vidriera", (.90, .95, 1), 1.0) if noche else liso("Vidriera", (.05, .06, .065), .06)
    Pieza().caja((-1.2, 10.33, 1.45), (4.6, .02, 1.7)).crear("Vidriera", vidrio, col)
    m = Pieza()
    for k in range(5):
        m.caja((-3.5 + k * 1.15, 10.31, 1.45), (.06, .05, 1.76))
    m.crear("Carpinteria", hierro, col)
    auto(col, "Auto", 2.15, 2.6, 180, (.055, .085, .13))
    if noche:
        for k, (x, y) in enumerate(((-1.8, .6), (1.8, .6), (-1.8, 3.6), (1.8, 3.6))):
            Pieza().caja((x, y, 4.06), (1.1, .42, .02)).crear(f"Tubo {k}", luminoso("Tubo encendido", (.86, .95, 1), 9), col).visible_shadow = False
            luz(f"Luz tubo {k}", (x, y, 4.02), (x, y, 0), 120, .9, (.84, .94, 1), col)
    _luces(col, momento, potencia=300)
    ficha(col, {"surtidor": dict(lugar=(-1.35, .7, 0), giro=6, pose="parado")},
          dict(desde=(-1.6, -7.2, 1.35), hasta=(-1.4, -6.4, 1.4), mira=(-.1, 2, 1.95), lente=32),
          dict(desde=(-1.6, -1.2, 1.25), hasta=(-1.4, -.9, 1.28), mira=(0, 1.2, 1.25), lente=46),
          exterior=True, patrullero=(-3.2, 3.0, 0), techos=[(-3.8, 3.8, -1.2, 5.4)])
    return cielo(momento)


def cementerio(col, momento):
    """Cementerio de pueblo con cruces, lápidas y cipreses. Las lápidas no llevan nombres."""
    suelo(col, "Tierra", ruidoso("Tierra cementerio", (.13, .105, .070), .35, 1.8, .95, .7), -20, 20, -9, 26)
    Pieza().caja((0, 6, -.02), (1.7, 32, .06)).crear("Sendero", ruidoso("Grava", (.24, .22, .185), .35, 34, .95, 1), col)
    pasto(col, "Pasto derecho", 1.0, 9, -5, 16, 12000, .16, (.085, .105, .038))
    pasto(col, "Pasto izquierdo", -9, -1.0, -5, 16, 12000, .16, (.085, .105, .038), semilla=9)
    marmol, piedra = ruidoso("Marmol", (.36, .35, .32), .2, 3, .5, .1), ruidoso("Piedra", (.20, .195, .18), .4, 5, .9, .5)
    azar, claro, gris = np.random.default_rng(11), Pieza(), Pieza()
    for fila in range(7):
        for x in (-5.2, -3.5, -1.95, 1.95, 3.5, 5.2):
            y, p = 1.2 + fila * 2.1 + azar.uniform(-.2, .2), claro if azar.random() < .5 else gris
            p.caja((x, y - .55, .07), (.78, 1.35, .14))
            if azar.random() < .5:
                p.caja((x, y + .15, .62), (.09, .08, 1.1)).caja((x, y + .15, .86), (.52, .08, .09))
            else:
                p.caja((x, y + .15, .48), (.62, .11, .82)).cano((x, y + .095, .89), (x, y + .205, .89), .31, 24)
    claro.crear("Tumbas claras", marmol, col, .008)
    gris.crear("Tumbas grises", piedra, col, .008)
    for i, (x, y) in enumerate(((-7.2, 5), (7.2, 7), (-7.4, 13), (7.4, 15), (-2.6, 21), (2.8, 22))):
        Pieza().cano((x, y, 0), (x, y, 1.2), .12, 10).crear(f"Cipres {i} tronco", ruidoso("Corteza", (.075, .052, .036), .5, 16), col)
        hojear(f"Cipres {i}", [(x, y, .9 + k * .55, .80 * (1 - k / 13) + .10) for k in range(12)], 5000, (.030, .055, .022), col, .08)
    Pieza().caja((0, 24, 1.2), (40, .3, 2.4)).crear("Muro", pared("Muro cementerio", (.22, .20, .17), (.36, .34, .29), .8), col)
    _luces(col, momento, (4, 6, 9), 1300)
    if momento == "noche":
        luz("Luna de frente", (-3, -5, 6), (0, 0, 1), 260, 3, LUNA, col)
    ficha(col, {"sendero": dict(lugar=(0, .2, .01), giro=0, pose="parado")},
          dict(desde=(.4, -5.4, 1.35), hasta=(.25, -4.7, 1.38), mira=(0, 3, 1.35), lente=32),
          dict(desde=(-.5, -1.6, .75), hasta=(-.7, -1.2, .75), mira=(-2.1, 1.6, .55), lente=42),
          exterior=True, patrullero=(0, 9.5, 0))
    return cielo(momento)


EXTERIORES = {f.__name__: f for f in (calle_barrio, ruta, bosque, parada_colectivo, callejon, estacion_servicio, cementerio)}
