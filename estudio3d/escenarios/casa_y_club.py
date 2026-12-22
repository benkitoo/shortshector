"""Una casa con sótano, cortada al medio, su frente de dos plantas, una cancha de rugby y un vestuario."""
import numpy as np

from ..escena import luz
from ..geometria import malla_de_rejilla, tubo
from ..materiales import baldosas, liso, luminoso, madera, metal_pintado, pared, ruidoso, tela
from .comunes import FRIA, TIBIA, ambiente, arbol, cielo, cuadro, farol, ficha, foco, lampara, mesa, mueble, pasto, silla, sol, suelo
from .piezas import Pieza

SUBSUELO = -2.75                                # altura del piso del sótano


def _comedor(col, momento):
    """Planta baja: la mesa familiar, con tres lugares."""
    muro = pared("Pared comedor", (.17, .075, .050), (.40, .33, .22), .95)
    Pieza().caja((0, 0, -.125), (4.8, 3.4, .25)).crear("Losa", ruidoso("Hormigon", (.20, .19, .175), .3, 7, .9, .4), col)
    Pieza().caja((0, .02, .008), (4.58, 3.3, .016)).crear("Parquet", madera("Parquet comedor", (.16, .080, .038)), col)
    Pieza().caja((0, 1.65, 1.3), (4.8, .1, 2.6)).caja((-2.35, 0, 1.3), (.1, 3.4, 2.6)).caja((2.35, 0, 1.3), (.1, 3.4, 2.6)).crear("Paredes comedor", muro, col)
    Pieza().caja((0, 0, 2.70), (4.8, 3.4, .20)).crear("Techo comedor", liso("Cal comedor", (.42, .39, .33), .95), col)
    tabla, blanco = madera("Mesa comedor", (.15, .070, .034)), liso("Loza", (.55, .53, .47), .25)
    mesa(col, (0, 0), (1.30, .80, .74), tabla)
    pana = tela("Pana silla", (.16, .045, .035), "algodon")
    for i, (x, y, giro) in enumerate(((0, .70, 0), (-.95, 0, 90), (.95, 0, -90))):
        silla(f"Silla {i}", (x, y, 0), giro, tabla, pana, col)
    p, v = Pieza(), Pieza()
    for x, y in ((0, .05), (-.28, 0), (.28, 0)):
        p.torno((x, y, .74), [(0, .008), (.055, .010), (.082, .018), (.085, .018), (.060, 0), (0, 0)], 32)
    for x, y in ((.13, .10), (-.30, -.15), (.30, -.15)):
        v.torno((x, y, .74), [(0, 0), (.028, 0), (.032, .095), (.030, .095), (.026, .006), (0, .006)], 20)
    p.torno((0, -.22, .74), [(0, 0), (.07, 0), (.11, .06), (.105, .06), (.065, .01), (0, .01)], 28).crear("Platos", blanco, col)
    v.crear("Vasos", liso("Vidrio vaso", (.20, .24, .24), .06), col)
    mueble(col, "Aparador", (1.35, 1.36), (1.30, .42, .90), tabla, 2, 3)
    q = Pieza()
    for x, r, h in ((.95, .05, .20), (1.30, .07, .12), (1.72, .045, .24)):
        q.torno((x, 1.38, .90), [(0, 0), (r, 0), (r * 1.15, h * .5), (r * .6, h), (0, h)], 20)
    q.crear("Adornos", liso("Plata", (.42, .41, .38), .28, .9), col)
    cuadro(col, (0, 1.60, 1.72), (.74, .52), (.13, .18, .17))
    cuadro(col, (-1.45, 1.60, 1.62), (.34, .44), (.24, .17, .10))
    lampara(col, 0, 0, 1.78, 2.60, 95)
    luz("Relleno comedor", (0, -2.9, 1.9), (0, .4, .9), 150 if momento == "dia" else 70, 1.8, FRIA if momento == "dia" else TIBIA, col)


def _hojas_de_diario(col, x0, x1, y, z0, z1, semilla=2):
    """Paredes tapadas con hojas de diario, sin texto legible."""
    azar, hojas, letras = np.random.default_rng(semilla), [Pieza(), Pieza()], Pieza()
    k = 0
    for x in np.arange(x0 + .2, x1, .37):
        for z in np.arange(z0 + .27, z1, .50):
            cx, cz, d = x + azar.uniform(-.03, .03), z + azar.uniform(-.04, .04), .0015 * (k % 4)
            hojas[k % 2].caja((cx, y - .004 - d, cz), (.39, .002, .54))
            letras.caja((cx, y - .0055 - d, cz + .215), (.30, .001, .035))
            for c in (-.12, 0, .12):
                for f in range(int(azar.integers(13, 19))):
                    letras.caja((cx + c, y - .0055 - d, cz + .165 - f * .020), (.10 * azar.uniform(.75, 1), .001, .007))
            k += 1
    for i, tono in enumerate(((.36, .31, .21), (.29, .25, .17))):
        hojas[i].crear(f"Diarios {i}", ruidoso(f"Diario {i}", tono, .3, 5, .95, .2), col)
    letras.crear("Letras diario", liso("Tinta diario", (.07, .065, .055), .9), col)


def _sotano(col):
    """Celda del subsuelo: cama, ventilador, fardos y un ropero de chapa que tapa la entrada."""
    s, hormigon = SUBSUELO, ruidoso("Hormigon sotano", (.115, .110, .100), .45, 5, .95, .6)
    Pieza().caja((0, 0, s - .10), (4.8, 3.4, .20)).caja((0, 1.65, s / 2 - .1), (4.8, .1, -s - .2)).caja((-2.35, 0, s / 2 - .1), (.1, 3.4, -s - .2))\
        .caja((2.35, 0, s / 2 - .1), (.1, 3.4, -s - .2)).crear("Sotano", hormigon, col)
    _hojas_de_diario(col, -2.25, 1.35, 1.60, s + .15, -.45)
    cano, trapo = metal_pintado("Cano cama", (.050, .055, .055), .7), tela("Colchon", (.24, .22, .17), "algodon")
    p = Pieza()
    for x in (-1.75, .15):
        for y in (.74, 1.46):
            p.cano((x, y, s), (x, y, s + .62), .017)
        p.cano((x, .74, s + .60), (x, 1.46, s + .60), .017).cano((x, .74, s + .28), (x, 1.46, s + .28), .017)
    p.cano((-1.75, .74, s + .28), (.15, .74, s + .28), .017).cano((-1.75, 1.46, s + .28), (.15, 1.46, s + .28), .017).crear("Cama", cano, col)
    Pieza().caja((-.80, 1.10, s + .365), (1.84, .74, .15)).crear("Colchon", trapo, col, .04)
    Pieza().caja((-1.48, 1.12, s + .48), (.36, .52, .10)).crear("Almohada", tela("Almohada", (.34, .32, .27), "algodon"), col, .04)
    paja = ruidoso("Paja", (.27, .185, .070), .7, 34, .95, 1.0)
    p = Pieza()
    for x, y, z in ((1.02, 1.28, .20), (1.02, 1.28, .61), (-2.02, .20, .20)):
        p.caja((x, y, s + z), (.74 if x > 0 else .46, .46 if x > 0 else .80, .40))
    p.crear("Fardos", paja, col, .03)
    # ventilador de pie
    x, y = .62, .55
    p = Pieza().torno((x, y, s), [(0, 0), (.17, 0), (.16, .025), (.02, .035), (.014, .80), (0, .80)], 24)
    for r in (.07, .13, .185):
        a = np.linspace(0, 2 * np.pi, 29)
        for i in range(28):
            p.cano((x + r * np.cos(a[i]), y - .07, s + .95 + r * np.sin(a[i])), (x + r * np.cos(a[i + 1]), y - .07, s + .95 + r * np.sin(a[i + 1])), .003, 6)
    p.cano((x, y - .03, s + .95), (x, y + .09, s + .95), .045, 18).cano((x, y, s + .78), (x, y + .04, s + .95), .014).crear("Ventilador", cano, col)
    p = Pieza()
    for g in range(0, 180, 45):
        c, q = np.cos(np.radians(g)), np.sin(np.radians(g))
        p.cano((x - .16 * c, y - .045, s + .95 - .16 * q), (x + .16 * c, y - .045, s + .95 + .16 * q), .016, 4)
    p.crear("Aspas", liso("Aspas", (.10, .13, .13), .4), col)
    # la entrada: un hueco en la pared derecha, con el ropero corrido
    Pieza().caja((2.297, -.10, s + .85), (.012, .80, 1.70)).crear("Hueco", liso("Hueco", (.004, .004, .005), 1), col)
    chapa = metal_pintado("Chapa ropero", (.10, .125, .115), .7)
    Pieza().caja((2.03, .82, s + .97), (.46, .92, 1.82)).crear("Ropero", chapa, col, .012)
    Pieza().caja((1.795, .60, s + .97), (.012, .42, 1.72)).caja((1.795, 1.04, s + .97), (.012, .42, 1.72)).crear("Ropero puertas", chapa, col, .004)
    p = Pieza()
    for y in (.44, 1.20):
        p.cano((1.90, y - .015, s + .03), (1.90, y + .015, s + .03), .03, 14)
    p.crear("Ropero ruedas", liso("Goma ruedas", (.02, .02, .02), .8), col)
    Pieza().torno((1.45, -.35, s), [(0, 0), (.11, 0), (.135, .26), (.130, .26), (.105, .01), (0, .01)], 24).crear("Balde", metal_pintado("Balde", (.14, .15, .15), .6), col)
    # un foco pelado
    Pieza().cano((-.30, .10, -.25), (-.30, .10, -.72), .005, 8).crear("Cable foco", liso("Cable", (.02, .02, .02), .6), col)
    Pieza().torno((-.30, .10, -.84), [(.001, 0), (.022, .008), (.032, .030), (.026, .055), (.014, .080), (.014, .12), (0, .12)], 20)\
        .crear("Foco sotano", luminoso("Foco sotano", (1, .66, .34), 16), col).visible_shadow = False
    foco("Luz sotano", (-.30, .10, -.87), (-.30, .10, s), 85, 172, (1, .66, .36), col, .8, .04)
    luz("Relleno sotano", (.3, -2.4, s + 1.5), (0, .8, s + .8), 17, 1.4, (.50, .66, 1), col)


def casa_corte(col, momento):
    """Corte de una casa: el comedor arriba y un sótano escondido abajo. El frente queda abierto hacia la cámara."""
    _comedor(col, momento)
    _sotano(col)
    tierra = ruidoso("Tierra", (.070, .046, .030), .6, 6, 1, 1)
    Pieza().caja((-5.4, .5, -3.1), (6, 5, 6)).caja((5.4, .5, -3.1), (6, 5, 6)).caja((0, .5, -4.45), (4.8, 5, 3)).crear("Tierra", tierra, col)
    s = SUBSUELO
    ficha(col, {"cabecera": dict(lugar=(0, .30, .016), giro=0, pose="mesa", asiento=.415, mesa=.7235), "izquierda": dict(lugar=(-.55, 0, .016), giro=90, pose="mesa", asiento=.415, mesa=.7235),
                "derecha": dict(lugar=(.55, 0, .016), giro=-90, pose="mesa", asiento=.415, mesa=.7235), "sotano": dict(lugar=(-.62, .44, s), giro=8, pose="sentado", asiento=.45)},
          dict(desde=(0, -7.6, -.1), hasta=(0, -7.1, -.1), mira=(0, 0, -.15), lente=38),
          dict(desde=(.5, -2.7, s + 1.45), hasta=(.35, -2.3, s + 1.35), mira=(-.3, .9, s + .75), lente=30))
    return ((.010, .013, .020, 1),) if momento == "noche" else ambiente(momento)


def chalet(col, momento):
    """Frente de una casa de dos plantas en una calle arbolada, con una ventanita de sótano al ras del piso."""
    noche = momento == "noche"
    asfalto = ruidoso("Asfalto chalet", (.050, .050, .052), .4, 20, .85, .5)
    suelo(col, "Calle", asfalto, -16, 16, -9, .4, -.14)
    suelo(col, "Vereda", baldosas("Vereda chalet", (.24, .23, .21), (.19, .18, .165), .40), -16, 16, .5, 7)
    Pieza().caja((0, .45, -.06), (32, .16, .14)).crear("Cordon", ruidoso("Granito", (.17, .17, .165), .3, 12), col, .015)
    muro = pared("Frente chalet", (.20, .19, .17), (.46, .43, .37), .60)
    marco, postigo = metal_pintado("Marco chalet", (.30, .29, .26), .4), madera("Postigo", (.045, .080, .060), True)
    Pieza().caja((0, 4.2, 2.85), (7.2, 2.4, 5.7)).crear("Chalet", muro, col)
    Pieza().caja((0, 4.15, 5.75), (7.6, 2.8, .16)).caja((0, 2.94, 2.95), (7.3, .16, .14)).crear("Cornisas", muro, col, .01)
    for x, tono, h in ((-6.4, (.33, .22, .15), 4.6), (6.4, (.27, .29, .27), 4.9)):
        Pieza().caja((x, 4.6, h / 2), (5.4, 2.4, h)).crear(f"Vecina {x:.0f}", pared(f"Vecina {x:.0f}", tuple(v * .5 for v in tono), tono, .6), col)
    m, p, v, y = Pieza(), Pieza(), Pieza(), 3.0
    for x, z in ((-2.3, 1.62), (2.3, 1.62), (-2.3, 4.25), (0, 4.25), (2.3, 4.25)):
        v.caja((x, y - .006, z), (1.06, .012, 1.30))
        for s in (-1, 1):
            m.caja((x + s * .55, y - .02, z), (.06, .06, 1.40))
            p.caja((x + s * .86, y - .02, z), (.50, .035, 1.36))
        m.caja((x, y - .02, z + .67), (1.16, .06, .06)).caja((x, y - .03, z - .67), (1.24, .10, .06)).caja((x, y - .02, z), (.04, .05, 1.3)).caja((x, y - .02, z + .1), (1.08, .05, .035))
    vidrio = luminoso("Ventana prendida", (1, .50, .20), .75) if noche else liso("Vidrio chalet", (.035, .045, .055), .07)
    v.crear("Vidrios", vidrio, col)
    p.crear("Postigos", postigo, col, .004)
    Pieza().caja((0, y - .02, 1.10), (1.02, .05, 2.20)).crear("Puerta chalet", madera("Puerta chalet", (.085, .040, .022), True), col, .005)
    for s in (-1, 1):
        m.caja((s * .56, y - .03, 1.13), (.09, .09, 2.30))
    m.caja((0, y - .03, 2.27), (1.21, .09, .09)).crear("Marcos", marco, col, .004)
    Pieza().caja((0, 2.72, .05), (1.5, .56, .10)).crear("Umbral", ruidoso("Granito", (.17, .17, .165), .3, 12), col, .01)
    Pieza().cano((.38, 2.94, 1.08), (.38, 2.90, 1.08), .028, 20).crear("Pomo", liso("Bronce chalet", (.32, .21, .09), .3, 1), col)
    # ventanita del sótano
    vx = 1.75
    Pieza().caja((vx, y - .006, .22), (.62, .014, .24)).crear("Ventana sotano", luminoso("Ventana sotano", (1, .42, .13), 1.6) if noche else liso("Vidrio sotano", (.010, .010, .012), .3), col)
    r = Pieza().caja((vx, y - .02, .355), (.72, .05, .04)).caja((vx, y - .02, .085), (.72, .05, .04))
    for i in range(8):
        r.cano((vx - .29 + i * .083, y - .03, .09), (vx - .29 + i * .083, y - .03, .35), .009, 8)
    r.crear("Reja sotano", metal_pintado("Reja sotano", (.035, .036, .038), .5), col)
    farol(col, -3.6, .95, noche, potencia=800)
    arbol(col, 3.9, 1.1, 1.15, 5)
    arbol(col, -6.6, 1.2, 1.0, 6)
    if noche:
        luz("Luz ventanita", (vx, y - .06, .24), (vx, 1.2, 0), 7, .5, (1, .52, .22), col)
        for x in (-2.3, 2.3):
            luz("Luz ventana", (x, y - .1, 1.7), (x, .5, 0), 20, 1.0, (1, .66, .34), col)
        luz("Luna", (4, -7, 8), (0, 2, 1), 460, 2.5, (.42, .58, 1), col)
    else:
        bajo = momento == "atardecer"
        sol(col, 3.4 if bajo else 4.0, 62 if bajo else 48, -40, (1, .62, .36) if bajo else (1, .88, .70))
        luz("Cielo", (3, -6, 7), (0, 2, 1.5), 150, 6, (.72, .82, 1), col)
    ficha(col, {"puerta": dict(lugar=(-.05, 2.05, 0), giro=0, pose="parado"), "vereda": dict(lugar=(-1.4, 1.7, 0), giro=0, pose="parado"),
                "vereda_derecha": dict(lugar=(1.2, 1.7, 0), giro=0, pose="parado")},
          dict(desde=(.9, -7.4, 1.5), hasta=(.6, -6.7, 1.5), mira=(0, 3, 2.35), lente=32),
          dict(desde=(.55, -.6, 1.15), hasta=(1.05, .55, .72), mira=(1.65, 3, .75), mira_hasta=(1.75, 3, .30), lente=38),
          exterior=True, patrullero=(-2.7, -.95, 78))
    return cielo(momento)


def pelota(nombre, col, color=(.24, .105, .042)):
    """Pelota de rugby de cuero, acostada a lo largo de X, con el origen en el centro."""
    a = np.linspace(-1, 1, 25)
    p = [(x * .145, 0, 0, max(.004, .095 * (1 - abs(x) ** 2.3) ** .62), max(.004, .095 * (1 - abs(x) ** 2.3) ** .62), 2) for x in a]
    o = malla_de_rejilla(nombre, tubo(p, 28, 40, referencia=(0, 0, 1)), ruidoso(f"Cuero {nombre}", color, .12, 30, .5, .15), col, tapas=(True, True), subdivision=1)
    return o


def camiseta_colgada(nombre, col, lugar, color, franja, giro=0.0):
    """Camiseta de rugby colgada de un gancho. `lugar` es el gancho; cuelga contra una pared que mira a -Y."""
    trapo = tela(f"Tela {nombre}", color, "algodon", .7, (franja, .075))
    cuerpo = tubo([(0, 0, -.015, .075, .020, 2.2), (0, -.004, -.06, .034, .165, 2.3), (0, -.010, -.16, .050, .205, 2.4), (0, -.014, -.42, .060, .195, 2.3),
                   (0, -.012, -.70, .055, .215, 2.2)], 48, 60)
    onda = np.linspace(0, 1, 60)[:, None]
    cuerpo[..., 1] += .012 * onda * np.sin(cuerpo[..., 0] * 48 + onda * 2)
    piezas = [malla_de_rejilla(nombre, cuerpo, trapo, col, tapas=(True, False), grosor=.003, subdivision=1)]
    for lado, m in (("L", 1), ("R", -1)):
        manga = tubo([(m * .105, -.004, -.050, .030, .060, 2.3), (m * .205, -.004, -.15, .034, .062, 2.3), (m * .262, -.010, -.40, .032, .054, 2.3), (m * .275, -.012, -.62, .028, .044, 2.3)], 28, 40)
        piezas.append(malla_de_rejilla(f"{nombre} manga {lado}", manga, trapo, col, tapas=(True, False), grosor=.003, subdivision=1))
    cuello = tubo([(0, -.004, -.045, .036, .078, 2.2), (0, -.002, .012, .028, .062, 2.2)], 32, 8)
    piezas.append(malla_de_rejilla(f"{nombre} cuello", cuello, tela("Cuello blanco", (.55, .54, .50), "algodon", .5), col, grosor=.004, subdivision=1))
    for o in piezas:
        o.location, o.rotation_euler = lugar, (0, 0, np.radians(giro))
    return piezas


def cancha_rugby(col, momento):
    """Cancha de rugby de un club, con la hache, las líneas y una tribuna baja."""
    verde = ruidoso("Cesped", (.060, .105, .026), .45, 1.2, .95, .5)
    suelo(col, "Cancha", verde, -40, 40, -14, 46)
    pasto(col, "Pasto cancha", -4.5, 4.5, -6.5, 8, 90000, .055, (.070, .125, .030), ancho=.32)
    cal = liso("Cal lineas", (.60, .60, .56), .95)
    p = Pieza()
    for y in (2.2, 11):
        p.caja((0, y, .006), (60, .11, .012))
    for x in (-13, 13):
        p.caja((x, 8, .006), (.11, 40, .012))
    p.crear("Lineas", cal, col)
    blanco = liso("Pintura postes", (.62, .62, .59), .45)
    Pieza().cano((-2.8, 11, 0), (-2.8, 11, 9), .07, 16).cano((2.8, 11, 0), (2.8, 11, 9), .07, 16).cano((-2.8, 11, 3), (2.8, 11, 3), .06, 16).crear("Hache", blanco, col)
    Pieza().cano((-2.8, 11, 0), (-2.8, 11, 1.8), .19, 20).cano((2.8, 11, 0), (2.8, 11, 1.8), .19, 20).crear("Protectores", tela("Protector", (.030, .045, .11), "lona"), col)
    g, q = Pieza(), Pieza()
    for i in range(4):
        g.caja((-10, 20 + i * .8, .28 + i * .42), (15, .75, .10))
        q.caja((-10, 20.35 + i * .8, .14 + i * .42), (14.8, .08, .34))
    g.crear("Tribuna", madera("Tribuna", (.22, .18, .13)), col, .01)
    q.crear("Tribuna base", metal_pintado("Tribuna base", (.10, .11, .11), .5), col)
    Pieza().caja((9, 23, 1.7), (9, 4, 3.4)).crear("Club", pared("Pared club", (.16, .07, .05), (.45, .42, .35), 1.0), col)
    Pieza().caja((9, 22.8, 3.5), (9.6, 5, .2)).crear("Club techo", liso("Tejas", (.17, .060, .035), .8), col)
    for i, (x, y, e) in enumerate(((-19, 26, 2.1), (-13, 28, 2.4), (-6, 27, 2.0), (0, 29, 2.5), (4.5, 27, 2.0), (15, 27, 2.3), (20, 25, 2.0))):
        arbol(col, x, y, e, 20 + i, (.038, .070, .020), 3600)
    if momento == "noche":
        for x in (-9, 9):
            foco(f"Reflector {x}", (x, -5, 11), (0, 3, 0), 9000, 60, FRIA, col, .6, .2)
            Pieza().cano((x * 1.6, 14, 0), (x * 1.6, 14, 11), .10).crear(f"Torre {x}", metal_pintado("Torre", (.09, .10, .10), .4), col)
    else:
        bajo = momento == "atardecer"
        sol(col, 3.8 if bajo else 4.0, 66 if bajo else 50, 38, (1, .60, .34) if bajo else (1, .89, .72))
        luz("Cielo", (-4, -7, 7), (0, 0, 1), 140, 6, (.72, .82, 1), col)
    ficha(col, {"centro": dict(lugar=(0, 0, 0), giro=0, pose="parado"), "izquierda": dict(lugar=(-.82, .28, 0), giro=14, pose="parado"), "derecha": dict(lugar=(.82, .28, 0), giro=-14, pose="parado")},
          dict(desde=(1.6, -7.0, 1.0), hasta=(1.1, -6.3, 1.1), mira=(0, 9, 3.0), lente=30),
          dict(desde=(-1.4, -2.6, .35), hasta=(-1.1, -2.3, .38), mira=(0, 1.5, .25), lente=40), exterior=True)
    return cielo(momento)


GANCHOS = (-1.10, -.37, .37, 1.10)


def vestuario(col, momento):
    """Vestuario de club: revestimiento, banco largo, percheros y armarios."""
    muro = baldosas("Revestimiento vestuario", (.36, .38, .34), (.33, .355, .32), .15)
    Pieza().caja((0, -.9, -.05), (4.4, 5.4, .1)).crear("Piso", baldosas("Piso vestuario", (.17, .165, .15), (.12, .115, .105), .20), col)
    Pieza().caja((0, -.9, 2.75), (4.4, 5.4, .1)).crear("Techo", liso("Techo vestuario", (.36, .35, .31), .95), col)
    Pieza().caja((0, 1.75, .95), (4.4, .1, 1.9)).caja((2.15, -.9, .95), (.1, 5.4, 1.9)).caja((-2.15, -.9, .95), (.1, 5.4, 1.9)).crear("Revestimiento", muro, col)
    Pieza().caja((0, 1.75, 2.3), (4.4, .1, .8)).caja((2.15, -.9, 2.3), (.1, 5.4, .8)).caja((-2.15, -.9, 2.3), (.1, 5.4, .8)).caja((0, -3.65, 1.35), (4.4, .1, 2.7)).crear("Paredes", pared("Cal vestuario", (.42, .40, .34), (.42, .40, .34), .1), col)
    tabla, hierro = madera("Banco vestuario", (.22, .125, .060)), metal_pintado("Hierro vestuario", (.040, .055, .060), .5)
    p = Pieza()
    for y in (1.02, 1.22, 1.42):
        p.caja((0, y, .435), (3.3, .17, .035))
    p.caja((0, 1.68, 1.78), (3.3, .035, .13)).crear("Banco", tabla, col, .006)
    p = Pieza()
    for x in (-1.5, 0, 1.5):
        p.caja((x, 1.0, .21), (.05, .05, .42)).caja((x, 1.44, .21), (.05, .05, .42)).caja((x, 1.22, .40), (.05, .5, .03))
    for x in GANCHOS:
        p.cano((x, 1.665, 1.80), (x, 1.60, 1.79), .009).cano((x, 1.60, 1.79), (x, 1.585, 1.83), .009)
    p.crear("Hierros", hierro, col, .002)
    m, r = Pieza(), Pieza()
    for i in range(3):
        y = .95 - i * .50
        m.caja((-1.86, y, .95), (.46, .48, 1.80)).caja((-1.622, y, .95), (.014, .44, 1.74))
        for k in range(4):
            r.caja((-1.612, y, 1.60 - k * .045), (.006, .22, .012))
    m.crear("Armarios", metal_pintado("Armario", (.055, .10, .12), .5), col, .006)
    r.crear("Rejillas", liso("Rejilla", (.012, .014, .015), .8), col)
    Pieza((1.45, .55, 0), 20).caja((0, 0, .15), (.62, .28, .28)).crear("Bolso", tela("Bolso", (.13, .035, .030), "lona"), col, .07)
    Pieza((1.45, .55, 0), 20).cano((-.18, -.10, .28), (-.10, -.06, .42), .010).cano((-.10, -.06, .42), (.10, -.06, .42), .010).cano((.10, -.06, .42), (.18, -.10, .28), .010).crear("Bolso manijas", liso("Manija", (.03, .02, .02), .8), col)
    camiseta_colgada("Camiseta colgada", col, (GANCHOS[3], 1.60, 1.79), (.028, .040, .095), (.50, .49, .45))
    dia = momento == "dia"
    lampara(col, 0, .15, 2.18, 2.7, 125 if dia else 105, (1, .86, .68))
    luz("Luz ventana alta", (1.9, -.8, 2.45), (-.3, 1.0, .9), 60 if dia else 20, 1.1, FRIA, col)
    luz("Rebote", (-1.2, -3.0, 1.9), (0, 1, 1), 16 if dia else 9, 1.6, FRIA, col)
    marcas = {n: dict(lugar=(x, .80, 0), giro=g, pose="sentado", asiento=.455) for n, x, g in (("banco", 0, 0), ("banco_izquierda", -.74, 5), ("banco_derecha", .74, -5))}
    marcas["parado"] = dict(lugar=(-.62, .25, 0), giro=8, pose="parado")
    ficha(col, marcas, dict(desde=(.55, -3.2, 1.45), hasta=(.40, -2.8, 1.38), mira=(0, 1.2, .98), lente=30),
          dict(desde=(.35, -.35, 1.45), hasta=(.55, -.10, 1.45), mira=(1.05, 1.6, 1.38), lente=42))
    return ambiente(momento)


CASA_Y_CLUB = {"casa_corte": casa_corte, "chalet": chalet, "cancha_rugby": cancha_rugby, "vestuario": vestuario}
