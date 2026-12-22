"""Prendas. Cada una es una función independiente registrada en PRENDAS."""
import bpy
import numpy as np

from .. import materiales
from ..geometria import (campana, espejo, interpolar, malla_de_rejilla, normales, radio_superelipse,
                         redondear_extremo, ruido, suave, tubo)

# Contorno del torso: altura, medio ancho, frente, espalda, centro en Y
TORSO = np.array([
    (.840, .166, .104, .118, .010), (.930, .168, .106, .118, .010), (1.050, .156, .104, .102, .008),
    (1.180, .168, .114, .108, .008), (1.290, .184, .120, .114, .010), (1.370, .192, .112, .114, .014),
    (1.420, .190, .096, .104, .020), (1.455, .168, .078, .088, .026), (1.482, .118, .067, .076, .030),
    (1.508, .074, .062, .068, .030)])
BRAZO = [(.150, .018, 1.424, .050, .040, 2.6), (.186, .018, 1.388, .060, .050, 2.8),
         (.218, .017, 1.300, .058, .051, 2.8), (.246, .016, 1.170, .050, .046, 2.8),
         (.264, .002, 1.060, .046, .043, 2.8), (.279, -.017, .935, .039, .036, 2.8)]
PIERNA = [(.084, .010, .930, .100, .080, 2.8), (.092, .010, .820, .094, .083, 2.9),
          (.100, .006, .680, .080, .072, 2.9), (.107, .000, .510, .063, .056, 2.9),
          (.111, .012, .380, .063, .055, 2.9), (.115, .020, .200, .054, .049, 2.9),
          (.117, .018, .070, .062, .058, 2.9)]


def torso(z, theta, holgura=0.0, cuadratura=3.0):
    """Superficie del torso agrandada por `holgura`. theta=0 es el frente."""
    w, f, b, yc = (interpolar(z, TORSO[:, 0], TORSO[:, k]) for k in (1, 2, 3, 4))
    r = radio_superelipse(theta, np.where(np.cos(theta) > 0, f, b) + holgura, w + holgura, cuadratura)
    # pectorales y omóplatos muy leves, para que el volumen no parezca un cilindro
    x = r * np.sin(theta)
    y = yc - r * np.cos(theta)
    y = y - np.where(np.cos(theta) > 0, 1, 0) * .008 * campana(z, 1.315, .055) * campana(np.abs(x), .075, .05)
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def arrugas(rejilla, cantidad, cerrada=True, escala=(9, 9, 24), semilla=0):
    """Desplaza la tela formando pliegues; `cantidad` es la altura por punto."""
    n = normales(rejilla, cerrada)
    p = rejilla.copy()
    # inclina el patrón: los pliegues reales cruzan la prenda en diagonal
    p[..., 2] += .55 * np.abs(p[..., 0] - p[..., 0].mean()) - .45 * p[..., 1] + .035 * ruido(rejilla, (7, 7, 7), semilla + 9)
    crestas = np.clip(1 - np.abs(ruido(p, escala, semilla)) * 2.2, 0, 1) ** 2  # crestas finas, valles anchos
    ondas = ruido(p, tuple(e * .45 for e in escala), semilla + 4)
    return rejilla + n * (cantidad * (crestas * .75 + ondas * .8 - .35))[..., None]


def _tira(puntos, afuera, ancho, alto):
    """Tira plana que sigue una serie de puntos (costuras, pasadores, ribetes)."""
    puntos, afuera = np.asarray(puntos, float), np.asarray(afuera, float)
    t = np.gradient(puntos, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    lado = np.cross(t, afuera)
    perfil = [(-1, -.4), (-.92, .8), (0, 1), (.92, .8), (1, -.4)]
    return np.stack([puntos + lado * a * ancho / 2 + afuera * b * alto for a, b in perfil], axis=1)


def _material(nombre, ficha, tela):
    """Material propio de la prenda, según los valores de su ficha."""
    return materiales.tela(f"Ropa {nombre}", ficha["color"], ficha.get("tela", tela), ficha.get("desgaste", 1.0), ficha.get("franjas"))


def camiseta(ficha, col):
    mat = _material("Camiseta", ficha, "algodon")
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False)[None, :]
    z = np.linspace(.92, 1.500, 40)[:, None]
    g = arrugas(torso(z, th, .004), np.full((40, 48), .005), escala=(12, 12, 9))
    # el escote baja un poco en el frente
    baja = suave(1.42, 1.50, g[..., 2]) * suave(.0, 1, np.cos(th))
    g[..., 2] -= .022 * baja
    cuello = np.concatenate([g[-1], g[-1][:1]])
    fuera = cuello - np.array([0, .03, 0])
    fuera[:, 2] = 0
    fuera /= np.linalg.norm(fuera, axis=1, keepdims=True)
    return [malla_de_rejilla("Camiseta", g, mat, col, grosor=.002, subdivision=1),
            malla_de_rejilla("CamisetaCuello", _tira(cuello, fuera, .017, .003), mat, col, False, subdivision=1)]


def _bolsillo(nombre, centro_x, z0, z1, ancho, holgura, mat, col):
    """Bolsillo aplicado con solapa, apoyado sobre la campera."""
    objetos = []
    for parte, (a, b), extra in (("", (z0, z1), .0035), ("Solapa", (z1 - .042, z1 + .006), .0075)):
        u = np.linspace(-1, 1, 15)[None, :]
        v = np.linspace(0, 1, 15)[:, None]
        x = centro_x + u * ancho / 2 * (1.04 if parte else 1)
        zz = a + (b - a) * v + (0.010 * np.abs(u) * (1 - v) if parte else 0)
        th = np.arcsin(np.clip(x / .20, -1, 1))
        for _ in range(12):                                       # busca el ángulo que da esa x
            th = th + (x - torso(zz, th, holgura)[..., 0]) / .20
        p = torso(zz, th, holgura)
        borde = np.minimum(suave(1, .86, np.abs(u)), np.minimum(suave(0, .10, v), suave(1, .92, v)))
        p[..., 1] -= extra * borde + .0015 * campana(np.maximum(np.abs(u), np.abs(2 * v - 1)), .80, .06) - .0035
        objetos.append(malla_de_rejilla(f"Bolsillo{nombre}{parte}", p, mat, col, False, subdivision=1))
        if parte:
            centro = p[4, 7]
            a2 = np.linspace(0, 2 * np.pi, 14, endpoint=False)[None, :]
            r = np.array([.0062, .0062, .0045, .001])[:, None]
            y = np.array([.001, -.0025, -.0032, -.0022])[:, None]
            boton = centro + np.stack(np.broadcast_arrays(r * np.cos(a2), y, r * np.sin(a2)), axis=-1)
            objetos.append(("boton", f"Boton{nombre}", boton))
    return objetos


def campera(ficha, col):
    """Campera de trabajo abierta, con cuello, bolsillos y puños."""
    mat = _material("Campera", ficha, "lona")
    metal = materiales.liso("Metal envejecido", (.10, .085, .065), .45, 1.0)
    objetos, holgura = [], .017

    filas, cols = 64, 88
    z = np.linspace(.862, 1.496, filas)[:, None]
    apertura = np.interp(z, [.86, 1.00, 1.20, 1.38, 1.50], [.30, .24, .26, .40, .78])
    s = np.linspace(0, 1, cols)[None, :]
    th = apertura + (2 * np.pi - 2 * apertura) * s
    cuerpo = torso(z, th, holgura + .006 * suave(1.0, .88, z), 3.1)
    fuerza = .003 + .009 * campana(z, 1.02, .10) + .004 * campana(z, 1.33, .05) * campana(np.abs(np.sin(th)), 1, .4)
    borde = np.minimum(suave(0, .05, s), suave(1, .95, s))
    bolsillos = campana(np.abs(cuerpo[..., 0]), .105, .062) * suave(.02, -.05, cuerpo[..., 1])
    bolsillos = bolsillos * np.maximum(campana(z, .995, .10), campana(z, 1.29, .08))
    fuerza = fuerza * (1 - .85 * bolsillos)                       # la tela queda plana detrás de los bolsillos
    cuerpo = arrugas(cuerpo, fuerza * borde, False, (8, 8, 15))
    cuerpo += normales(cuerpo, False) * (.003 * suave(.895, .890, z) * np.ones_like(th))[..., None]
    objetos.append(malla_de_rejilla("CamperaCuerpo", cuerpo, mat, col, False, grosor=.004, subdivision=1))
    # vistas del frente
    for lado, j in (("L", 1), ("R", cols - 2)):
        p = cuerpo[:, j]
        fuera = np.tile([np.sign(p[0, 0]) * .25, -.968, 0], (filas, 1))
        objetos.append(malla_de_rejilla(f"CamperaVista.{lado}", _tira(p, fuera, .030, .0065), mat, col, False, subdivision=1))
        dientes = cuerpo[:, 0 if j == 1 else cols - 1] + np.array([0, -.002, 0])
        objetos.append(malla_de_rejilla(f"Cierre.{lado}", _tira(dientes, fuera, .008, .004), metal, col, False))

    # cuello doblado: sube pegado a la nuca y cae hacia afuera
    a = np.linspace(.62, 2 * np.pi - .62, 60)[None, :]
    perfil = np.array([(.000, -.022), (.001, .004), (.002, .026), (.006, .040), (.013, .042),
                       (.022, .031), (.031, .008), (.040, -.018), (.044, -.030)])
    fuera, sube = perfil[:, 0:1], perfil[:, 1:2]
    punta = campana(np.minimum(a, 2 * np.pi - a), .62, .42)
    rx, ry = .077 + fuera * 1.15, .076 + fuera
    base = 1.492 - .046 * suave(1.7, .55, np.minimum(a, 2 * np.pi - a))
    cae = suave(.4, 1, np.linspace(0, 1, 9))[:, None]
    g = np.stack(np.broadcast_arrays(rx * np.sin(a) * (1 + .10 * punta * cae), .030 - ry * np.cos(a) - .006 * punta * cae,
                                     base + sube - .034 * punta * cae), axis=-1)
    objetos.append(malla_de_rejilla("CamperaCuello", g, mat, col, False, grosor=.003, subdivision=1))

    # mangas con pliegues en codo y puño
    manga = tubo([(x, y, zz, ra + .006, rb + .006, n) for x, y, zz, ra, rb, n in BRAZO], 36, 76)
    zz = manga[..., 2]
    fuerza = .003 + .010 * campana(zz, 1.165, .075) + .008 * campana(zz, .985, .05) + .005 * campana(zz, 1.34, .05)
    manga = arrugas(manga, fuerza * suave(.935, .965, zz), True, (8, 8, 19), 2)
    manga = redondear_extremo(manga, .035, final=False)
    puno = tubo([(.2765, -.014, .962, .0475, .0440, 2.4), (.279, -.017, .945, .0470, .0435, 2.4),
                 (.2815, -.0195, .912, .0435, .0405, 2.4)], 36, 9)
    for lado, f in (("L", lambda q: q), ("R", espejo)):
        objetos.append(malla_de_rejilla(f"CamperaManga.{lado}", f(manga), mat, col, tapas=(True, False), subdivision=1))
        objetos.append(malla_de_rejilla(f"CamperaPuno.{lado}", f(puno), mat, col, grosor=.003, subdivision=1))

    for nombre, x, z0, z1, ancho in (("Pecho.L", .098, 1.235, 1.345, .098), ("Pecho.R", -.098, 1.235, 1.345, .098),
                                     ("Bajo.L", .106, .925, 1.065, .112), ("Bajo.R", -.106, .925, 1.065, .112)):
        for o in _bolsillo(nombre, x, z0, z1, ancho, holgura + .008, mat, col):
            if isinstance(o, tuple):
                o = malla_de_rejilla(o[1], o[2], metal, col, tapas=(False, True), subdivision=1)
            objetos.append(o)
    return objetos


def jean(ficha, col):
    mat = _material("Jean", ficha, "denim")
    objetos = []
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False)[None, :]
    z = np.linspace(.835, 1.03, 16)[:, None]
    # abajo se angosta para quedar por dentro de las piernas y formar la entrepierna
    cadera = torso(z, th, .003 - .034 * suave(.940, .850, z))
    objetos.append(malla_de_rejilla("JeanCadera", redondear_extremo(cadera, .035, final=False), mat, col,
                                    tapas=(True, False), subdivision=1))
    pierna = tubo(PIERNA, 40, 110)
    zz = pierna[..., 2]
    fuerza = .004 + .009 * campana(zz, .47, .07) + .014 * campana(zz, .14, .08) + .009 * campana(zz, .80, .06)
    pierna = arrugas(pierna, fuerza * suave(.070, .085, zz), True, (6, 6, 17), 6)
    frente = suave(.01, -.05, pierna[..., 1])
    gasto = frente * (.7 * campana(zz, .52, .09) + .8 * campana(zz, .70, .15))
    for lado, f in (("L", lambda q: q), ("R", espejo)):
        objetos.append(malla_de_rejilla(f"JeanPierna.{lado}", f(pierna), mat, col, grosor=.003,
                                        atributos={"desgaste": gasto}, subdivision=1))
        ruedo = tubo([(.117, .018, .088, .0655, .0615, 2.5), (.117, .018, .068, .0665, .0625, 2.5)], 40, 5)
        objetos.append(malla_de_rejilla(f"JeanRuedo.{lado}", f(ruedo), mat, col, grosor=.003, subdivision=1))
    return objetos


def botas(ficha, col):
    cuero = _material("Botas", ficha, "cuero")
    goma = materiales.liso("Goma suela", (.018, .016, .014), .8)
    cordon = materiales.liso("Cordones", (.045, .033, .022), .9)
    objetos = []
    x0 = .117
    # contorno visto desde arriba: posición en Y, medio ancho
    y = np.array([.078, .070, .045, .000, -.060, -.115, -.160, -.188, -.200])
    w = np.array([.012, .027, .036, .037, .043, .051, .047, .031, .012])
    t = np.linspace(0, 1, 40)
    yy = interpolar(t, np.linspace(0, 1, 9), y)
    ww = interpolar(t, np.linspace(0, 1, 9), w)
    contorno = np.concatenate([np.stack([ww, yy], 1), np.stack([-ww, yy], 1)[::-1]])
    anillos = []
    for z, e in ((.001, .97), (.004, 1.03), (.020, 1.05), (.026, 1.03), (.027, .90)):
        c = np.array([0, -.06])
        q = c + (contorno - c) * e
        anillos.append(np.stack([x0 + q[:, 0], q[:, 1], np.full(len(q), z)], 1))
    suela = np.stack(anillos)
    # empeine: se arma a lo largo del pie, de talón a punta
    pie = [(x0, .056, .056, .032, .024, 2.6), (x0, .040, .062, .040, .034, 2.6), (x0, .000, .066, .048, .036, 2.6),
           (x0, -.060, .057, .038, .040, 2.6), (x0, -.115, .047, .029, .047, 2.6), (x0, -.158, .043, .025, .043, 2.6),
           (x0, -.182, .040, .019, .031, 2.5)]
    empeine = tubo(pie, 32, 34, referencia=(0, 0, 1))
    pliegue = campana(empeine[..., 1], -.108, .016) * suave(.05, .065, empeine[..., 2])
    empeine[..., 2] -= .0022 * pliegue * np.sin(empeine[..., 1] * 700)
    empeine = redondear_extremo(redondear_extremo(empeine, .012), .010, final=False)
    empeine[..., 2] = np.maximum(empeine[..., 2], .022)
    cana = tubo([(x0, .018, .055, .050, .040, 2.5), (x0, .020, .100, .044, .039, 2.4), (x0, .020, .135, .042, .038, 2.4)], 32, 10)
    for lado, f in (("L", lambda q: q), ("R", espejo)):
        objetos.append(malla_de_rejilla(f"BotaSuela.{lado}", f(suela), goma, col, tapas=(True, True)))
        objetos.append(malla_de_rejilla(f"BotaEmpeine.{lado}", f(empeine), cuero, col, tapas=(True, True), subdivision=1))
        objetos.append(malla_de_rejilla(f"BotaCana.{lado}", f(cana), cuero, col, subdivision=1))
        for i, yc in enumerate((-.052, -.068, -.084)):
            u = np.linspace(-1, 1, 11)
            x, yl = x0 + u * .023, yc + .005 * u * (-1) ** i
            # apoya el cordón sobre la superficie real de la bota
            cerca = np.exp(-(((empeine[..., 0, None] - x) ** 2 + (empeine[..., 1, None] - yl) ** 2) / .005 ** 2))
            cerca = cerca * (empeine[..., 2, None] > .06)
            alto = (cerca * empeine[..., 2, None]).sum((0, 1)) / cerca.sum((0, 1))
            pts = np.stack([x, yl, alto + .0015], 1)
            objetos.append(malla_de_rejilla(f"Cordon{i + 1}.{lado}", f(_tira(pts, np.tile([0, -.25, .968], (11, 1)), .006, .003)),
                                            cordon, col, False, subdivision=1))
    return objetos


def pulover(ficha, col):
    """Pulóver cerrado, con puños, cintura y cuello elastizados."""
    mat = _material("Pulover", ficha, "algodon")
    th = np.linspace(0, 2 * np.pi, 64, endpoint=False)[None, :]
    z = np.linspace(.885, 1.494, 56)[:, None]
    cuerpo = torso(z, th, .010 + .005 * campana(z, .94, .035), 2.8)
    cuerpo = arrugas(cuerpo, .002 + .008 * campana(z, .97, .06) + .003 * campana(z, 1.33, .05) * np.ones_like(th), True, (8, 8, 15), 11)
    cuerpo[..., 2] -= .020 * suave(1.42, 1.50, cuerpo[..., 2]) * suave(0, 1, np.cos(th))
    objetos = [malla_de_rejilla("PuloverCuerpo", cuerpo, mat, col, grosor=.003, subdivision=1)]
    cintura = torso(np.linspace(.868, .905, 6)[:, None], th, .0125, 2.8)
    objetos.append(malla_de_rejilla("PuloverCintura", cintura, mat, col, grosor=.004, subdivision=1))
    cuello = np.concatenate([cuerpo[-1], cuerpo[-1][:1]])
    fuera = cuello - np.array([0, .03, 0])
    fuera[:, 2] = 0
    fuera /= np.linalg.norm(fuera, axis=1, keepdims=True)
    objetos.append(malla_de_rejilla("PuloverCuello", _tira(cuello, fuera, .024, .004), mat, col, False, subdivision=1))
    manga = tubo([(x, y, zz, ra + .002, rb + .002, n) for x, y, zz, ra, rb, n in BRAZO], 32, 64)
    zz = manga[..., 2]
    fuerza = .002 + .008 * campana(zz, 1.165, .07) + .007 * campana(zz, .985, .05)
    manga = redondear_extremo(arrugas(manga, fuerza * suave(.935, .965, zz), True, (8, 8, 19), 5), .035, final=False)
    puno = tubo([(.2765, -.014, .965, .0420, .0390, 2.4), (.279, -.017, .945, .0410, .0375, 2.4),
                 (.2815, -.0195, .912, .0385, .0355, 2.4)], 32, 8)
    for lado, f in (("L", lambda q: q), ("R", espejo)):
        objetos.append(malla_de_rejilla(f"PuloverManga.{lado}", f(manga), mat, col, tapas=(True, False), subdivision=1))
        objetos.append(malla_de_rejilla(f"PuloverPuno.{lado}", f(puno), mat, col, grosor=.003, subdivision=1))
    return objetos


def camiseta_rugby(ficha, col):
    """Camiseta de rugby de mangas largas, a rayas, con cuello y puños blancos. Sin escudos."""
    objetos = pulover(ficha, col)
    blanco = materiales.tela("Ropa Cuello rugby", ficha.get("cuello", (.55, .54, .50)), "algodon", .5)
    for o in objetos:
        if o.name.startswith("PuloverCuello"):
            o.data.materials[0] = blanco
    a = np.linspace(.20, 2 * np.pi - .20, 60)[None, :]            # cuello doblado, más chico que el de la campera
    perfil = np.array([(.000, -.012), (.002, .010), (.006, .026), (.012, .028), (.020, .016), (.029, -.006), (.033, -.016)])
    fuera, sube = perfil[:, 0:1], perfil[:, 1:2]
    punta = campana(np.minimum(a, 2 * np.pi - a), .20, .42)
    cae = suave(.4, 1, np.linspace(0, 1, 7))[:, None]
    base = 1.490 - .030 * suave(1.6, .2, np.minimum(a, 2 * np.pi - a))
    g = np.stack(np.broadcast_arrays((.076 + fuera * 1.1) * np.sin(a), .030 - (.075 + fuera) * np.cos(a) - .004 * punta * cae,
                                     base + sube - .024 * punta * cae), axis=-1)
    objetos.append(malla_de_rejilla("RugbyCuello", g, blanco, col, False, grosor=.003, subdivision=1))
    return objetos


PRENDAS = {"camiseta_rugby": camiseta_rugby, "pulover": pulover, "camiseta": camiseta, "campera": campera, "jean": jean, "botas": botas}


def vestir(conjunto, col, nombre):
    """Crea cada prenda en su propia colección, para ocultarla o cambiarla por separado."""
    objetos = []
    for ficha in conjunto:
        prenda = ficha["prenda"]
        grupo = bpy.data.collections.new(f"{nombre}_{prenda}")
        col.children.link(grupo)
        objetos += PRENDAS[prenda](ficha, grupo)
    return objetos
