"""Cabeza: cráneo, rostro, ojos, párpados, cejas, orejas y cuello."""
import numpy as np

from ..geometria import (angulos, campana, espejo, interpolar, malla_de_rejilla, normales,
                         radio_superelipse, redondear_extremo, ruido, suave, tubo)

Z_MENTON = 1.545      # altura del mentón; las medidas del rostro parten de acá
OJO, CEJA, NARIZ, BOCA = .128, .1515, .082, .052

# Perfil del cráneo: altura, medio ancho, profundidad de frente, profundidad de nuca
PERFIL = np.array([
    (.000, .026, .073, .004), (.008, .040, .083, .008), (.025, .055, .088, .020),
    (.050, .066, .088, .044), (.080, .073, .088, .076), (.120, .0775, .088, .104),
    (.160, .0785, .088, .106), (.195, .0755, .085, .102), (.220, .068, .077, .092),
    (.238, .055, .062, .074), (.249, .036, .041, .049), (.254, .014, .016, .019)])


def _repartir(cantidad, inicio, fin, densidad):
    """Distribuye posiciones con más detalle donde `densidad` es mayor."""
    t = np.linspace(inicio, fin, 4000)
    acum = np.cumsum(densidad(t))
    acum = (acum - acum[0]) / (acum[-1] - acum[0])
    return np.interp(np.linspace(0, 1, cantidad), acum, t)


class Craneo:
    """Superficie de la cabeza. El cabello y las cejas la reutilizan como base."""

    def __init__(self, rostro):
        self.r = rostro
        self.h = _repartir(104, 0, .254, lambda h: 1 + 2.6 * campana(h, BOCA, .016)
                           + 1.8 * campana(h, NARIZ, .012) + 1.2 * campana(h, OJO, .022)
                           + 1.2 * campana(h, .252, .010))
        lado = _repartir(57, 0, np.pi, lambda t: 1 + 2.4 * campana(t, 0, .75))
        self.theta = np.concatenate([lado, 2 * np.pi - lado[-2:0:-1]])
        self.rejilla = self._superficie(self.h[:, None], self.theta[None, :])
        self.normal = normales(self.rejilla)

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
        s = np.abs(x)
        d = 0
        # curvatura general para que la cara no quede plana
        d = d - 3.2 * s ** 2 * suave(.02, .06, h)
        # frente, arco de las cejas y cuencas de los ojos
        d = d + .0045 * campana(h, CEJA + .003, .011) * campana(s, .028, .026)
        d = d - .0130 * campana(h, OJO + .001, .0165) * campana(s, r["separacion_ojos"], .0205)
        # pómulos, mejillas y mentón
        d = d + .0045 * campana(h, OJO - .031, .017) * campana(s, .046, .017)
        d = d - .0035 * campana(h, BOCA + .012, .022) * campana(s, .050, .014)
        d = d + .0075 * campana(h, .014, .014) * campana(s, 0, .023)
        d = d - .0040 * campana(h, BOCA - .017, .007) * campana(s, 0, .024)
        # nariz: puente, punta, aletas y orificios
        an, punta = r["ancho_nariz"], NARIZ + .0085
        alto = interpolar(h, [0, NARIZ - .004, NARIZ + .003, punta, punta + .010, OJO - .004, OJO + .014, CEJA + .012, .3],
                          [0, 0, .0150, .0250, .0225, .0125, .0085, .0015, 0])
        ancho = interpolar(h, [0, NARIZ, punta, punta + .012, OJO, CEJA + .010, .3],
                           [.0105, .0105, .0112, .0092, .0080, .0115, .012]) * an
        d = d + alto * r["largo_nariz"] * np.exp(-(s / ancho) ** 2.1)
        d = d + .0105 * campana(h, NARIZ + .0068, .0064) * campana(s, .0138 * an, .0056)
        d = d - .0050 * campana(h, NARIZ + .0005, .0026) * campana(s, .0068 * an, .0036)
        # boca: volumen, labios, línea central y comisuras
        ab, gl = .0228 * r["ancho_boca"], r["grosor_labios"]
        dentro = 1 - suave(ab * .55, ab * 1.06, s)
        d = d + .0045 * campana(h, BOCA, .017) * campana(s, 0, .030)
        centro = BOCA + .0012 * campana(s, 0, .006) - .0008 * suave(.01, ab, s)
        d = d + .0044 * gl * dentro * campana(h, centro + .0046, .0037 * gl)
        d = d + .0056 * gl * dentro * campana(h, centro - .0056, .0048 * gl)
        d = d - .0042 * (1 - suave(ab * .9, ab * 1.15, s)) * campana(h, centro, .0014)
        d = d - .0018 * campana(h, BOCA - .0005, .005) * campana(s, ab * 1.08, .0045)
        # surco entre nariz y labio, y pliegue de la mejilla
        d = d - .0014 * campana(s, 0, .0032) * campana(h, BOCA + .017, .008)
        linea = .0195 + (NARIZ + .006 - h) * .42
        d = d - .0016 * campana(s, linea, .0042) * suave(BOCA - .002, BOCA + .012, h) * (1 - suave(NARIZ, NARIZ + .012, h))
        return d

    def punto_frontal(self, x, h):
        """Punto de la cara en la posición (x, altura sobre el mentón)."""
        x, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(h, float))
        w, f, _ = self._perfil(h)
        n = self.r["cuadratura"]
        y = -f * np.clip(1 - np.abs(x / w) ** n, 0, 1) ** (1 / n) - self.relieve(x, h)
        return np.stack([x, y, h + Z_MENTON], axis=-1)

    def mascaras(self):
        """Zonas de color que lee el material de la piel."""
        x, y, h = self.rejilla[..., 0], self.rejilla[..., 1], self.rejilla[..., 2] - Z_MENTON
        s, frente = np.abs(x), suave(.03, -.03, y)
        ab, gl = .0228 * self.r["ancho_boca"], self.r["grosor_labios"]
        forma = np.sqrt(np.clip(1 - (s / (ab * 1.03)) ** 2, 0, 1))
        arriba = (.0082 - .0014 * campana(s, 0, .0035)) * gl * forma
        abajo = .0100 * gl * forma
        labios = np.where(h > BOCA, 1 - suave(arriba * .75, arriba + .0012, h - BOCA),
                          1 - suave(abajo * .75, abajo + .0012, BOCA - h)) * (s < ab * 1.05) * frente
        borde = np.interp(s, [0, .030, .045, .062, .080], [.040, .044, .060, .088, .105])
        barba = 1 - suave(borde - .008, borde + .008, h)
        bigote = campana(h, BOCA + .015, .0095) * (1 - suave(.020, .033, s))
        barba = np.clip(np.maximum(barba, bigote), 0, 1) * suave(.065, .035, y) * (1 - labios)
        rubor = .55 * campana(h, NARIZ + .014, .020) * campana(s, .042, .018) + .6 * campana(h, NARIZ + .008, .012) * campana(s, 0, .014)
        rubor = rubor + .55 * campana(h, OJO, .016) * campana(s, self.r["separacion_ojos"], .020)
        linea = (1 - suave(ab * .85, ab * 1.05, s)) * campana(h, BOCA + .0008 * campana(s, 0, .006), .0011) * .8
        orificios = campana(h, NARIZ + .0008, .0024) * campana(s, .0070 * self.r["ancho_nariz"], .0034)
        return {"labios": labios, "barba": barba, "rubor": rubor * frente,
                "oscuro": np.clip(np.maximum(linea, orificios), 0, 1) * frente}


def _esfera(centro, radio, azimut, elevacion):
    return centro + radio * np.stack([np.cos(elevacion) * np.sin(azimut),
                                      -np.cos(elevacion) * np.cos(azimut), np.sin(elevacion)], axis=-1)


def crear_ojos(craneo, mats, col):
    objetos, r = [], craneo.r
    radio = .0168 * r["tamano_ojos"]
    for lado, signo in (("L", 1), ("R", -1)):
        x = r["separacion_ojos"]
        centro = craneo.punto_frontal(x, OJO) + np.array([0, radio * .70, 0])
        # globo ocular, con el polo hacia adelante para dibujar iris y pupila
        a = np.linspace(.02, np.pi * .8, 20)[:, None]
        g = angulos(32)[None, :]
        abulta = 1 + .035 * campana(a, 0, .42)
        globo = centro + radio * abulta[..., None] * np.stack(np.broadcast_arrays(
            np.sin(a) * np.cos(g), -np.cos(a), np.sin(a) * np.sin(g)), axis=-1)
        iris = np.broadcast_to(np.sin(a) * (a < 1.57) + 1.0 * (a >= 1.57), globo.shape[:2])
        # párpados: dos cáscaras con apertura almendrada
        az = np.linspace(-1.42, 1.42, 29)[None, :]
        abre = np.clip(1 - np.abs(az / 1.12) ** 2.3, 0, 1) * r["apertura_parpados"]
        inclina = .05 * az
        partes = []
        for nombre, sentido, margen in (("Superior", 1, .33), ("Inferior", -1, .37)):
            borde = sentido * margen * abre + inclina - .03
            t = np.linspace(0, 1, 12)[:, None]
            el = borde + (sentido * 1.35 - borde) * t
            rad = radio * np.where(t < .01, 1.012, 1.115 + .035 * campana(t, .10, .10) - .02 * t)
            partes.append((nombre, sentido, borde, _esfera(centro, rad[..., None], *np.broadcast_arrays(az, el))))
        pest = []
        borde = partes[0][2]
        for t, sube in ((0, 0.0), (.5, .035), (1, .10)):
            pest.append(_esfera(centro, radio * (1.10 + .10 * t), az, borde + sube - .02)[0])
        for nombre, rejilla, mat, atr, cerrada in (
                [("Ojo", globo, mats["ojo"], {"radio_iris": iris}, True),
                 ("Pestanas", np.stack(pest), mats["cabello"], None, False)]
                + [(f"Parpado{p[0]}", p[3], mats["piel"], {"rubor": np.full(p[3].shape[:2], .5)}, False) for p in partes]):
            if signo < 0:
                rejilla = espejo(rejilla)
            objetos.append(malla_de_rejilla(f"{nombre}.{lado}", rejilla, mat, col, cerrada,
                                            atributos=atr, subdivision=1))
    return objetos


def crear_cejas(craneo, mats, col):
    objetos = []
    grosor = craneo.r["grosor_cejas"]
    for lado, signo in (("L", 1), ("R", -1)):
        t = np.linspace(0, 1, 26)[None, :]
        v = np.linspace(-1, 1, 9)[:, None]
        x = .0125 + .0415 * t
        arco = CEJA - .002 + .0062 * np.sin(np.pi * t ** 1.25 * .82) - .0035 * t ** 3
        medio = .0046 * grosor * np.clip(1.05 - .72 * t ** 1.6, .1, 1) * suave(-.12, .12, t)
        base = craneo.punto_frontal(signo * x, arco + medio * v)
        alto = .0026 * np.clip(1 - v ** 2, 0, 1) * suave(0, .1, t) * suave(1, .85, t) - .0006
        hebras = .0009 * ruido(np.stack(np.broadcast_arrays(t * 26 + v * 2.2, v * .8, t * 0 + signo), axis=-1))
        base[..., 1] -= alto + hebras * (np.abs(v) < .95)
        objetos.append(malla_de_rejilla(f"Ceja.{lado}", base, mats["cabello"], col, False, subdivision=1,
                                        atributos={"hebra": x + v * .004, "largo": v * medio + x * 0}))
    return objetos


def crear_orejas(mats, col):
    objetos = []
    u = angulos(28)[None, :]
    t = np.linspace(0, 1, 13)[:, None]          # 0 = borde trasero, 1 = centro de la cara externa
    # contorno en el plano (adelante/atrás, vertical), más ancho arriba
    alto = np.sin(u)
    p = np.cos(u) * (.0165 + .0035 * alto) + .002 * alto
    q = .031 * alto
    escala = np.interp(t, [0, .25, .4, .55, .75, 1], [.55, 1.0, .97, .80, .52, .02])
    fuera = np.interp(t, [0, .25, .4, .55, .75, 1], [-.010, .001, .0045, .0010, -.0035, -.0050])
    fuera = fuera + .0035 * campana(escala, .55, .12) * suave(-.2, .7, -np.cos(u))
    y = p * escala
    z = q * escala - .004 * campana(t, 1, .5)
    abre = .38                                  # separación de la oreja respecto de la cabeza
    x = fuera * np.cos(abre) + (y + .016) * np.sin(abre)
    y2 = (y + .016) * np.cos(abre) - fuera * np.sin(abre)
    rej = np.stack(np.broadcast_arrays(x + .0755, y2 + .004, z + Z_MENTON + .112 + y2 * .12), axis=-1)
    rubor = np.broadcast_to(np.where(t > .5, .75, .45), rej.shape[:2])
    for lado, g in (("L", rej), ("R", espejo(rej))):
        objetos.append(malla_de_rejilla(f"Oreja.{lado}", g, mats["piel"], col, tapas=(False, True),
                                        atributos={"rubor": rubor}, subdivision=1))
    return objetos


def crear_cuello(mats, col):
    g = tubo([(0, .034, 1.440, .066, .078, 2.2), (0, .028, 1.490, .058, .064, 2.2),
              (0, .018, 1.540, .056, .057, 2.3), (0, .012, 1.600, .060, .058, 2.3)], 40, 22)
    # nuez y músculos laterales
    x, z = g[..., 0], g[..., 2]
    frente = suave(.01, -.03, g[..., 1])
    g[..., 1] -= frente * (.0050 * campana(z, 1.520, .010) * campana(x, 0, .010)
                           + .0030 * campana(np.abs(x), .020 + (z - 1.47) * .35, .008))
    barba = .55 * suave(1.515, 1.550, z) * frente
    return [malla_de_rejilla("Cuello", g, mats["piel"], col, atributos={"barba": barba}, subdivision=1)]


def crear_cabeza(craneo, mats, col):
    cabeza = malla_de_rejilla("Cabeza", craneo.rejilla, mats["piel"], col, tapas=(True, True),
                              atributos=craneo.mascaras(), subdivision=1)
    return [cabeza, *crear_ojos(craneo, mats, col), *crear_cejas(craneo, mats, col),
            *crear_orejas(mats, col), *crear_cuello(mats, col)]
