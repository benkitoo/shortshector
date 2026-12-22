"""Cabeza: cráneo, rostro, ojos, párpados, cejas, orejas y cuello."""
from collections import defaultdict

import numpy as np

from ..geometria import (angulos, campana, espejo, interpolar, malla_de_rejilla, normales,
                         radio_superelipse, ruido, suave, tubo, vertices_de)

MEDIA_BOCA = .0228
Z_MENTON = 1.545      # altura del mentón; las medidas del rostro parten de acá
OJO, CEJA, NARIZ, BOCA = .128, .1515, .082, .052

# Perfil del cráneo: altura, medio ancho, profundidad de frente, profundidad de nuca
PERFIL = np.array([
    (.000, .034, .076, .004), (.007, .0475, .084, .008), (.025, .0600, .088, .020),
    (.050, .0680, .088, .044), (.080, .0735, .088, .076), (.120, .0775, .088, .104),
    (.160, .0785, .088, .106), (.195, .0770, .086, .103), (.220, .0725, .081, .096),
    (.238, .0620, .069, .083), (.249, .0430, .048, .058), (.254, .0170, .019, .023)])


def _repartir(cantidad, inicio, fin, densidad):
    """Distribuye posiciones con más detalle donde `densidad` es mayor."""
    t = np.linspace(inicio, fin, 4000)
    acum = np.cumsum(densidad(t))
    acum = (acum - acum[0]) / (acum[-1] - acum[0])
    return np.interp(np.linspace(0, 1, cantidad), acum, t)


class Craneo:
    """Superficie de la cabeza. El cabello y las cejas la reutilizan como base."""

    def __init__(self, rostro, gesto=None):
        self.r = rostro
        self.g = defaultdict(float, gesto or {})
        self.h = _repartir(136, 0, .254, lambda h: 1 + 2.6 * campana(h, BOCA, .016)
                           + 9 * campana(h, BOCA, .0022) + .9 * campana(h, .180, .022)
                           + 1.8 * campana(h, NARIZ, .012) + 1.2 * campana(h, OJO, .022)
                           + 1.2 * campana(h, .252, .010))
        lado = _repartir(57, 0, np.pi, lambda t: 1 + 2.4 * campana(t, 0, .75))
        self.theta = np.concatenate([lado, 2 * np.pi - lado[-2:0:-1]])
        self.rejilla = self._superficie(self.h[:, None], self.theta[None, :])
        self.mascara = self.mascaras()
        self.rejilla = self.mover_boca(self.rejilla)
        self.normal = normales(self.rejilla)

    def _con(self, rostro):
        self.r, self.g = rostro, defaultdict(float)
        return self

    def _perfil(self, h):
        w, f, b = (interpolar(h, PERFIL[:, 0], PERFIL[:, k]) for k in (1, 2, 3))
        mandibula = 1 + (self.r["ancho_mandibula"] - 1) * (1 - suave(.04, .11, h))
        return w * mandibula, f, b

    def _superficie(self, h, th):
        w, f, b = self._perfil(h)
        frente = np.cos(th) > 0
        radio = radio_superelipse(th, np.where(frente, f, b), w, self.r["cuadratura"])
        x, y = radio * np.sin(th), -radio * np.cos(th)
        y = y - self.relieve(x, h) * suave(.12, .55, np.cos(th))
        return np.stack(np.broadcast_arrays(x, y, h + Z_MENTON), axis=-1)

    def relieve(self, x, h):
        """Rasgos del rostro: cuánto avanza (+) o se hunde (-) cada punto."""
        r = self.r
        s, g = np.abs(x), self.g
        fino = r["detalle_rasgos"]             # menos = planos más limpios
        d = 0
        # curvatura general para que la cara no quede plana
        d = d - 3.2 * s ** 2 * suave(.02, .06, h)
        # frente, arco de las cejas y cuencas de los ojos
        d = d + .0045 * campana(h, CEJA + .003, .011) * campana(s, .028, .026)
        d = d - .0130 * campana(h, OJO + .001, .0165) * campana(s, r["separacion_ojos"], .0205)
        # pómulos, mejillas y mentón
        d = d + .0045 * (.5 + .5 * fino) * campana(h, OJO - .031, .017) * campana(s, .046, .017)
        d = d - .0035 * fino * campana(h, BOCA + .012, .022) * campana(s, .050, .014)
        d = d + .0075 * campana(h, .014, .014) * campana(s, 0, .023)
        suavidad = r.get("boca_suave", 0.0)      # 0 = labios marcados; 1 = boca joven, sin cortes duros
        d = d - .0040 * (1 - .55 * suavidad) * campana(h, BOCA - .017, .007) * campana(s, 0, .024)
        # nariz: puente, punta, aletas y orificios
        an, punta = r["ancho_nariz"], NARIZ + .0085
        alto = interpolar(h, [0, NARIZ - .004, NARIZ + .003, punta, punta + .010, OJO - .004, OJO + .014, CEJA + .012, .3],
                          [0, 0, .0150, .0250, .0225, .0125, .0085, .0015, 0])
        ancho = interpolar(h, [0, NARIZ, punta, punta + .012, OJO, CEJA + .010, .3],
                           [.0105, .0105, .0112, .0092, .0080, .0115, .012]) * an
        d = d + alto * r["largo_nariz"] * np.exp(-(s / ancho) ** 2.1)
        d = d + (.0105 + .0025 * g["nariz"]) * campana(h, NARIZ + .0068, .0064) * campana(s, (.0138 + .0012 * g["nariz"]) * an, .0056)
        d = d - .0050 * campana(h, NARIZ + .0005, .0026) * campana(s, .0068 * an, .0036)
        # boca: volumen, labios, línea central y comisuras
        ab, gl = MEDIA_BOCA * r["ancho_boca"], r["grosor_labios"]
        dentro = 1 - suave(ab * .55, ab * 1.06, s)
        d = d + .0045 * campana(h, BOCA, .017) * campana(s, 0, .030)
        centro = BOCA + .0012 * campana(s, 0, .006) - .0008 * suave(.01, ab, s)
        d = d + (1 - suavidad) * .0044 * gl * dentro * campana(h, centro + .0046, .0037 * gl)
        d = d + (1 - suavidad) * .0056 * gl * dentro * campana(h, centro - .0056, .0048 * gl)
        d = d - (1 - .5 * suavidad) * .0042 * (1 - suave(ab * .9, ab * 1.15, s)) * campana(h, centro, .0014)
        d = d - (1 - .6 * suavidad) * .0018 * campana(h, BOCA - .0005, .005) * campana(s, ab * 1.08, .0045)
        if suavidad:
            # el volumen se apaga hacia las comisuras y el labio de arriba acompaña a la nariz
            fuga = np.clip(1 - (s / (ab * 1.10)) ** 2, 0, 1) ** .8
            arco = .0042 - .0010 * campana(s, 0, .0030) + .0006 * campana(s, .0055, .0040)
            d = d + suavidad * gl * fuga * (.0021 * campana(h, centro + arco, .0040) + .0031 * campana(h, centro - .0052, .0050))
            d = d + suavidad * .0030 * campana(h, BOCA + .015, .0095) * campana(s, 0, .021)
        # surco entre nariz y labio, y pliegue de la mejilla
        d = d - .0014 * fino * campana(s, 0, .0032) * campana(h, BOCA + .017, .008)
        linea = .0195 + (NARIZ + .006 - h) * .42
        d = d - (.0016 * fino + .0030 * g["surco"]) * campana(s, linea, .0042) * suave(BOCA - .002, BOCA + .012, h) * (1 - suave(NARIZ, NARIZ + .012, h))
        # arrugas de expresión: frente y entrecejo
        ancho_frente = (1 - suave(.030, .056, s)) * fino / .55     # una cara más lisa se arruga menos
        for k in range(3):
            onda = CEJA + .0190 + .0115 * k + .0025 * np.cos(x * 95)
            d = d - .0022 * g["frente"] * ancho_frente * campana(h, onda, .0024)
            d = d + .0012 * g["frente"] * ancho_frente * campana(h, onda + .0055, .0032)
        d = d - .0030 * fino / .55 * g["entrecejo"] * campana(s, .0062, .0021) * campana(h, CEJA + .003, .0100)
        d = d + .0022 * g["entrecejo"] * campana(s, .0125, .0055) * campana(h, CEJA, .0080)
        return d

    def mover_boca(self, rejilla):
        """Mueve labios, comisuras y mandíbula sin cambiar la malla."""
        g, p = self.g, rejilla.copy()
        x, h = p[..., 0].copy(), p[..., 2] - Z_MENTON
        s, frente = np.abs(x), suave(.05, -.03, p[..., 1])
        ab = MEDIA_BOCA * self.r["ancho_boca"]
        linea = BOCA + .0012 * campana(s, 0, .006) - .0008 * suave(.01, ab, s)
        # dentro de la boca la separación es brusca; en las mejillas, gradual
        dentro = np.sqrt(np.clip(1 - (s / (ab * .97)) ** 2, 0, 1))
        baja = dentro * suave(linea + .0006, linea - .0006, h) + (1 - dentro) * suave(BOCA + .020, BOCA - .024, h)
        labio = dentro * suave(linea - .0006, linea + .0006, h) * (1 - suave(.004, .024, h - linea))
        p[..., 2] += frente * g["mandibula"] * (.16 * labio - baja)
        p[..., 1] += frente * g["mandibula"] * .22 * baja * (1 - suave(BOCA - .01, BOCA + .01, h))
        # el tramo entre los labios se hunde y forma el interior
        p[..., 1] += np.minimum(g["mandibula"] * 2.2, .020) * dentro ** .5 * (np.abs(h - linea) < .0011)
        zona = campana(s, ab, .013) * campana(h, BOCA, .015) * frente
        p[..., 2] += g["comisura"] * zona
        p[..., 0] += np.sign(x) * g["boca_ancho"] * suave(0, ab, s) * campana(np.maximum(s, ab), ab, .016) * campana(h, BOCA, .016) * frente
        return p

    def punto_frontal(self, x, h, neutral=False):
        """Punto de la cara en la posición (x, altura sobre el mentón)."""
        if neutral:
            return Craneo.__new__(Craneo)._con(self.r).punto_frontal(x, h)
        x, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(h, float))
        w, f, _ = self._perfil(h)
        n = self.r["cuadratura"]
        y = -f * np.clip(1 - np.abs(x / w) ** n, 0, 1) ** (1 / n) - self.relieve(x, h)
        return np.stack([x, y, h + Z_MENTON], axis=-1)

    def mascaras(self):
        """Zonas de color que lee el material de la piel."""
        x, y, h = self.rejilla[..., 0], self.rejilla[..., 1], self.rejilla[..., 2] - Z_MENTON
        s, frente = np.abs(x), suave(.03, -.03, y)
        ab, gl = MEDIA_BOCA * self.r["ancho_boca"], self.r["grosor_labios"]
        forma = np.sqrt(np.clip(1 - (s / (ab * 1.03)) ** 2, 0, 1))
        arriba = (.0082 - .0014 * campana(s, 0, .0035)) * gl * forma
        abajo = .0100 * gl * forma
        suavidad = self.r.get("boca_suave", 0.0)
        arriba = arriba * (1 - .20 * suavidad)
        abajo = abajo * (1 - .12 * suavidad)
        labios = np.where(h > BOCA, 1 - suave(arriba * .75, arriba + .0012, h - BOCA),
                          1 - suave(abajo * .75, abajo + .0012, BOCA - h)) * (s < ab * 1.05) * frente
        borde = np.interp(s, [0, .030, .045, .062, .080], [.040, .044, .060, .088, .105])
        barba = 1 - suave(borde - .008, borde + .008, h)
        bigote = campana(h, BOCA + .015, .0095) * (1 - suave(.020, .033, s))
        barba = np.clip(np.maximum(barba, bigote), 0, 1) * suave(.065, .035, y) * (1 - labios)
        rubor = .55 * campana(h, NARIZ + .014, .020) * campana(s, .042, .018) + .6 * campana(h, NARIZ + .008, .012) * campana(s, 0, .014)
        rubor = rubor + .55 * campana(h, OJO, .016) * campana(s, self.r["separacion_ojos"], .020)
        linea = (1 - suave(ab * .85, ab * 1.05, s)) * (
            1 - suave(.0009, .0016, np.abs(h - BOCA - .0012 * campana(s, 0, .006) + .0008 * suave(.01, ab, s)))) * .85
        orificios = campana(h, NARIZ + .0008, .0024) * campana(s, .0070 * self.r["ancho_nariz"], .0034)
        return {"labios": labios, "barba": barba, "rubor": rubor * frente,
                "oscuro": np.clip(np.maximum(linea, orificios), 0, 1) * frente}


def _esfera(centro, radio, azimut, elevacion):
    return centro + radio * np.stack([np.cos(elevacion) * np.sin(azimut),
                                      -np.cos(elevacion) * np.cos(azimut), np.sin(elevacion)], axis=-1)


def centro_ojo(craneo):
    """Centro del globo izquierdo, antes de aplicar el tamaño de la cabeza."""
    radio = .0168 * craneo.r["tamano_ojos"]
    return craneo.punto_frontal(craneo.r["separacion_ojos"], OJO, neutral=True) + np.array([0, radio * .70, 0])


def _ojos(craneo):
    """Piezas de los ojos: {nombre: (rejilla, material, atributos, cerrada)}."""
    piezas, r, g = {}, craneo.r, craneo.g
    radio = .0168 * r["tamano_ojos"]
    # el globo no se mueve con los gestos: su posición sale de la cara neutral
    centro = centro_ojo(craneo)
    a = np.linspace(.02, np.pi * .8, 20)[:, None]
    t = angulos(32)[None, :]
    abulta = 1 + .035 * campana(a, 0, .42)
    globo = centro + radio * abulta[..., None] * np.stack(np.broadcast_arrays(
        np.sin(a) * np.cos(t), -np.cos(a), np.sin(a) * np.sin(t)), axis=-1)
    iris = np.broadcast_to(np.sin(a) * (a < 1.57) + 1.0 * (a >= 1.57), globo.shape[:2])
    piezas["Ojo"] = (globo, "ojo", {"radio_iris": iris}, True)
    # párpados: dos cáscaras con apertura almendrada
    az = np.linspace(-1.42, 1.42, 29)[None, :]
    abre = np.clip(1 - np.abs(az / 1.12) ** 2.3, 0, 1) * r["apertura_parpados"]
    for nombre, sentido, margen, gesto in (("Superior", 1, .33, "parpado_sup"), ("Inferior", -1, .37, "parpado_inf")):
        borde = sentido * margen * (1 + g[gesto]) * abre + (.05 + g["parpado_giro"]) * az - .03
        t = np.linspace(0, 1, 12)[:, None]
        el = borde + (sentido * 1.35 - borde) * t
        rad = radio * np.where(t < .01, 1.012, 1.115 + .035 * campana(t, .10, .10) - .02 * t)
        cascara = _esfera(centro, rad[..., None], *np.broadcast_arrays(az, el))
        piezas[f"Parpado{nombre}"] = (cascara, "piel", {"rubor": np.full(cascara.shape[:2], .5)}, False)
        if sentido > 0:
            filas = [_esfera(centro, radio * (1.10 + .10 * k), az, borde + sube - .02)[0]
                     for k, sube in ((0, 0.0), (.5, .035), (1, .10))]
            piezas["Pestanas"] = (np.stack(filas), "cabello", None, False)
    return piezas


def _ceja(craneo, signo):
    r, g = craneo.r, craneo.g
    t = np.linspace(0, 1, 26)[None, :]
    v = np.linspace(-1, 1, 9)[:, None]
    x0 = .0125 + .0415 * t
    x = x0 - g["ceja_junta"] * (1 - t)
    arco = CEJA - .002 + .0062 * np.sin(np.pi * t ** 1.25 * .82) - .0035 * t ** 3
    medio = .0046 * r["grosor_cejas"] * np.clip(1.05 - .72 * t ** 1.6, .1, 1) * suave(-.12, .12, t)
    arco = arco + g["ceja_int"] * (1 - suave(0, .9, t)) + g["ceja_ext"] * suave(0, .9, t)
    arco = arco + g["ceja_arco"] * np.sin(np.pi * t)
    base = craneo.punto_frontal(signo * x, arco + medio * v)
    alto = .0026 * np.clip(1 - v ** 2, 0, 1) * suave(0, .1, t) * suave(1, .85, t) - .0006
    hebras = .0009 * ruido(np.stack(np.broadcast_arrays(t * 26 + v * 2.2, v * .8, t * 0 + signo), axis=-1))
    base[..., 1] -= alto + hebras * (np.abs(v) < .95)
    return base, "cabello", {"hebra": x0 + v * .004, "largo": v * medio + x0 * 0}, False


def _dientes(craneo):
    """Dientes superiores: quedan ocultos hasta que la boca se abre."""
    u = np.linspace(-1, 1, 41)[None, :]
    v = np.linspace(0, 1, 7)[:, None]
    x = u * .0185 * craneo.r["ancho_boca"]
    frente = craneo.punto_frontal(0, BOCA + .004, neutral=True)[1] + .0085
    separacion = .0007 * np.abs(np.sin(u * np.pi * 4)) ** .35
    z = Z_MENTON + BOCA + .0105 - .0115 * v - .0006 * np.abs(np.sin(u * np.pi * 4)) * v
    y = frente + 24 * x ** 2 - separacion + .0012 * v ** 4
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1), "dientes", None, False


def piezas_del_rostro(craneo):
    """Todas las partes que cambian con la expresión, con nombre definitivo."""
    piezas = {"Cabeza": (craneo.rejilla, "piel", craneo.mascara, True), "Dientes": _dientes(craneo)}
    for nombre, (rejilla, mat, atr, cerrada) in _ojos(craneo).items():
        piezas[f"{nombre}.L"] = (rejilla, mat, atr, cerrada)
        piezas[f"{nombre}.R"] = (espejo(rejilla), mat, atr, cerrada)
    piezas["Ceja.L"], piezas["Ceja.R"] = _ceja(craneo, 1), _ceja(craneo, -1)
    return piezas


def _tapas(nombre):
    return (nombre == "Cabeza",) * 2


def vertices_del_rostro(rostro, gesto):
    return {n: vertices_de(p[0], _tapas(n)) for n, p in piezas_del_rostro(Craneo(rostro, gesto)).items()}


def _pliegues_oreja(atras, arriba, rho):
    """Relieve de la oreja: reborde, antihélix, hueco central, trago y lóbulo. Devuelve (relieve, sombra)."""
    dist = lambda a, b, ka=1.0, kb=1.0: np.hypot((atras - a) * ka, (arriba - b) * kb)
    reborde = suave(-.80, -.35, arriba) * (1 - .8 * campana(dist(-.95, -.25), 0, .40))
    hueco = 1 - suave(.24, .50, dist(-.16, -.10, 1, .85))
    d = .0034 * campana(rho, .90, .085) * reborde
    d = d - .0026 * campana(rho, .71, .075) * reborde * suave(-.45, .05, atras)
    d = d + .0030 * campana(dist(-.16, -.10, 1, .85), .60, .085) * suave(-.30, .05, atras)
    d = d - .0085 * hueco
    d = d + .0052 * campana(dist(-.74, -.14, 1, .75), 0, .17)
    d = d + .0022 * campana(dist(.05, -.84), 0, .24)
    return d, np.clip(.55 * hueco + .30 * campana(rho, .71, .07) * reborde, 0, 1)


def crear_orejas(mats, col, detalle=0.0):
    objetos = []
    fina = detalle > 0
    u = angulos(64 if fina else 28)[None, :]
    t = np.linspace(0, 1, 40 if fina else 13)[:, None]          # 0 = borde trasero, 1 = centro de la cara externa
    # contorno en el plano (adelante/atrás, vertical), más ancho arriba
    alto = np.sin(u)
    p = np.cos(u) * (.0165 + .0035 * alto) + .002 * alto
    q = .031 * alto
    escala = np.interp(t, [0, .25, .4, .55, .75, 1], [.55, 1.0, .97, .80, .52, .02])
    fuera = np.interp(t, [0, .25, .4, .55, .75, 1], [-.010, .001, .0045, .0010, -.0035, -.0050])
    fuera = fuera + .0035 * campana(escala, .55, .12) * suave(-.2, .7, -np.cos(u))
    if fina:
        relieve, sombra = _pliegues_oreja(np.cos(u) * escala, np.sin(u) * escala, escala)
        cara = suave(.20, .30, t)               # solo la cara externa
        fuera = np.interp(t, [0, .25, .4, 1], [-.010, .001, .0030, .0010]) + detalle * relieve * cara
        p, q = p * .94, q * .94
    y = p * escala
    z = q * escala - .004 * campana(t, 1, .5) * (not fina)
    abre = .30 if fina else .38                                  # separación de la oreja respecto de la cabeza
    x = fuera * np.cos(abre) + (y + .016) * np.sin(abre)
    y2 = (y + .016) * np.cos(abre) - fuera * np.sin(abre)
    rej = np.stack(np.broadcast_arrays(x + .0785, y2 + .004, z + Z_MENTON + .112 + y2 * .12), axis=-1)
    rubor = np.broadcast_to(np.where(t > .5, .75, .45), rej.shape[:2])
    atributos = {"rubor": rubor}
    if fina:
        atributos = {"rubor": .45 + .35 * sombra * cara, "oscuro": .22 * sombra * cara}
    for lado, g in (("L", rej), ("R", espejo(rej))):
        objetos.append(malla_de_rejilla(f"Oreja.{lado}", g, mats["piel"], col, tapas=(False, True),
                                        atributos=atributos, subdivision=1))
    return objetos


def crear_cuello(mats, col):
    g = tubo([(0, .034, 1.440, .068, .080, 2.4), (0, .028, 1.490, .060, .067, 2.5),
              (0, .018, 1.540, .058, .060, 2.6), (0, .012, 1.600, .061, .061, 2.6)], 40, 22)
    # nuez y músculos laterales
    x, z = g[..., 0], g[..., 2]
    frente = suave(.01, -.03, g[..., 1])
    g[..., 1] -= frente * (.0050 * campana(z, 1.520, .010) * campana(x, 0, .010)
                           + .0030 * campana(np.abs(x), .020 + (z - 1.47) * .35, .008))
    barba = .55 * suave(1.515, 1.550, z) * frente
    return [malla_de_rejilla("Cuello", g, mats["piel"], col, atributos={"barba": barba}, subdivision=1)]


def crear_cabeza(craneo, mats, col):
    """Crea la cabeza. Devuelve {nombre: objeto}."""
    rostro = {n: malla_de_rejilla(n, rejilla, mats[mat], col, cerrada, _tapas(n), atributos=atr, subdivision=1)
              for n, (rejilla, mat, atr, cerrada) in piezas_del_rostro(craneo).items()}
    fijos = [*crear_orejas(mats, col, craneo.r.get("detalle_orejas", 0.0)), *crear_cuello(mats, col)]
    return rostro | {o.name: o for o in fijos}
