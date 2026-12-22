"""Banda de sonido del caso Puccio: música y efectos sintetizados, más la narración.

    python casos/puccio/sonido.py            (necesita numpy y ffmpeg)

Deja la mezcla en salida/audio/puccio_mezcla.wav. Los tiempos son los de casos/puccio/tomas.py.
"""
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.sonido import (AZAR, HZ, Pista, cuerdas, curva, envolvente, escribir, filtrar, golpe, leer, piano,  # noqa: E402
                              reverberar, ruido, tiempo)

DURACION = 81.5
SILENCIO, POLICIA, COMEDOR, SOTANO = 49.9, 51.0, 76.9, 78.95


def musica():
    m = Pista(DURACION)
    # la casa: do menor, con una nota grave que aparece al bajar al sótano
    for a, b, notas, nivel, brillo in ((0, 4.0, ("C3", "G3", "D#4"), .46, 1200), (2.8, 10.6, ("C2", "G2", "C3"), .62, 480),
                                       (9.8, 16.2, ("G#2", "D#3", "C4"), .44, 1600), (15.6, 22.2, ("D#3", "G3", "Bb3"), .44, 1900),
                                       (21.4, 27.2, ("C2", "G2", "F#3"), .62, 560), (26.5, 30.8, ("B2", "F3", "G#3"), .56, 620),
                                       (30.0, 34.2, ("G#2", "D#3", "C4"), .46, 1400), (33.6, 41.2, ("F2", "C3", "G#3"), .52, 900),
                                       (40.5, 44.8, ("D#3", "Bb3", "G3"), .44, 1700), (44.1, 47.6, ("F2", "C3", "G3"), .52, 900),
                                       (46.9, SILENCIO, ("C2", "G2", "C#3"), .66, 700)):
        m.poner(cuerdas(notas, b - a, 1.1, 1.0, brillo), a, nivel)
    t = tiempo(.5)
    latido = np.sin(2 * np.pi * (44 * t + 1.4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11)
    for s in np.arange(21.75, SILENCIO - .4, 1.04):
        fuerza = .32 + .28 * (s > 44)
        m.poner(latido, s, fuerza).poner(latido, s + .27, fuerza * .6)
    for s, n, f in ((.3, "G4", .45), (1.5, "D#4", .40), (2.7, "D4", .40), (4.3, "C4", .50), (7.7, "F#4", .42), (9.0, "G3", .40),
                    (10.4, "C5", .42), (11.3, "G4", .36), (12.2, "D#5", .38), (13.4, "C5", .36), (14.6, "G#4", .36), (16.0, "Bb4", .38),
                    (17.1, "G4", .34), (18.2, "D#5", .42), (19.4, "F5", .38), (20.7, "G5", .42),
                    (23.7, "F#3", .46), (25.5, "C4", .44), (28.2, "G#3", .44), (29.4, "B3", .42), (30.3, "D#5", .38), (31.8, "C5", .36),
                    (33.8, "G#4", .40), (35.4, "C4", .42), (36.6, "F4", .40), (38.4, "G#4", .40), (39.3, "C5", .44),
                    (40.9, "Bb4", .38), (42.0, "G4", .36), (42.9, "D#5", .38), (44.3, "G#4", .42), (45.9, "G4", .40), (47.1, "C#4", .50), (48.6, "C4", .48)):
        m.poner(piano(n, 5, f), s, .60, .40 + .2 * AZAR.random())
    m.poner(golpe(4), 0, .45).poner(golpe(4, 40), 4.4, .70).poner(golpe(4, 40), 21.75, .60).poner(golpe(3, 42), 47.1, .70)
    # sube la tensión y se corta en seco
    d = SILENCIO - 47.3
    t = tiempo(d)
    m.poner(np.sin(2 * np.pi * np.cumsum(104 * 2 ** (t / d)) / HZ) * (t / d) ** 2.2, 47.3, .10)
    m.poner(ruido(d, 500, 5200) * (t / d) ** 2.6, 47.3, .20)
    m.x *= curva(DURACION, (0, 1), (SILENCIO - .05, 1), (SILENCIO + .02, 0), (POLICIA - .12, 0), (POLICIA - .10, 1), (DURACION, 1))
    # la policía entra, la encuentran viva, y el final vuelve a la oscuridad
    m.poner(golpe(4, 42), POLICIA, .85)
    for a, b, notas, nivel, brillo in ((POLICIA, 55.4, ("C2", "G2", "D#3"), .60, 900), (54.8, 58.2, ("G#2", "D#3", "C4"), .46, 1500),
                                       (57.36, 60.6, ("D#3", "Bb3", "G4"), .60, 2300), (59.9, 63.6, ("F2", "C3", "G#3"), .48, 850),
                                       (62.9, 68.3, ("G#2", "D#3", "G3"), .46, 1200), (67.7, 72.0, ("G2", "D3", "B3"), .50, 900),
                                       (71.4, COMEDOR + .1, ("C3", "G3", "D#4"), .50, 1300), (COMEDOR - .1, SOTANO + .1, ("C2", "G2", "C3"), .62, 460)):
        m.poner(cuerdas(notas, b - a, 1.0, 1.3, brillo), a, nivel)
    for s in np.arange(51.0, 55.0, .52):
        m.poner(latido, s, .42)
    for s, n, f in ((51.0, "C3", .6), (53.7, "G3", .42), (55.0, "C4", .40), (56.2, "D#4", .42), (57.36, "G4", .55), (57.38, "D#3", .5), (58.2, "Bb4", .46),
                    (59.1, "D#5", .44), (60.2, "C4", .44), (61.3, "G#3", .44), (62.2, "F3", .46), (63.2, "D#4", .40), (64.8, "G4", .42),
                    (66.0, "C4", .38), (68.1, "D4", .42), (69.7, "B3", .46), (71.6, "G4", .46), (72.7, "D#4", .42), (73.7, "D4", .40),
                    (75.1, "C4", .44), (76.0, "G3", .42), (78.95, "C3", .6)):
        m.poner(piano(n, 5, f), s, .62, .42 + .16 * AZAR.random())
    x = reverberar(m.x, 3.0, .42)
    # la cola de la reverberación también se corta antes de que entre la policía
    return x * curva(DURACION, (0, 1), (SILENCIO + .10, 1), (SILENCIO + .40, 0), (POLICIA - .1, 0), (POLICIA, 1), (DURACION - 1.2, 1), (DURACION, 0))


def _ambiente(p, a, b, sonido, nivel):
    d = b - a
    p.poner(sonido[..., :int(d * HZ)] * curva(d, (0, 0), (.25, 1), (d - .2, 1), (d, 0))[:int(d * HZ)], a, nivel)


def _pajaros(p, *segundos):
    for s in segundos:
        t = tiempo(.12)
        p.poner(np.sin(2 * np.pi * np.cumsum(3500 + 1000 * np.sin(t * 65 + s)) / HZ) * np.sin(np.pi * t / .12) ** 2, s, .022, .2 + .6 * AZAR.random())


def _cubiertos(p, *segundos):
    for s in segundos:
        t = tiempo(.5)
        p.poner(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * c) for f, c in ((2350, 16), (3720, 20), (5480, 26))), s, .016, .3 + .4 * AZAR.random())


def _sotano(p, a, b):
    """Ventilador, zumbido y una gota."""
    d = b - a
    t = tiempo(d)
    _ambiente(p, a, b, ruido(d, 90, 700) * (.75 + .25 * np.sin(2 * np.pi * 7.5 * t)) + .35 * np.sin(2 * np.pi * 50 * t) + .2 * np.sin(2 * np.pi * 100 * t), .055)
    for s in np.arange(a + .9, b - .4, 1.9):
        t = tiempo(.2)
        p.poner(np.sin(2 * np.pi * np.cumsum(900 + 700 * t / .2) / HZ) * np.exp(-t * 30), s, .05, .7)


def efectos():
    p, seco = Pista(DURACION), Pista(DURACION)
    # la cena arriba y el ventilador abajo
    _cubiertos(p, .5, .95, 1.8, 2.3, 13.5, 14.0, 14.9, 15.5, 31.9, 32.4, 32.9, 33.3)
    _sotano(p, 3.6, 6.0)
    _sotano(p, 26.7, 32.0)
    _sotano(p, 54.9, 60.1)
    _sotano(p, 74.0, SOTANO)
    # noche en la calle
    t = tiempo(4.2)
    grillos = filtrar(np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.35 * t) > -.2), 3000, 6000)
    _ambiente(p, 6.0, 10.05, grillos + .8 * ruido(4.2, 90, 500), .024)
    # de día: aire, pájaros y un auto que pasa
    _ambiente(p, 10.05, 13.3, ruido(3.4, 120, 900), .050)
    _ambiente(p, 15.95, 21.75, ruido(5.9, 120, 1000), .050)
    _ambiente(p, 40.75, 44.15, ruido(3.5, 120, 1000), .050)
    t = tiempo(3.0)
    p.poner(ruido(3.0, 70, 700) * np.exp(-((t - 1.4) / .7) ** 2), 10.3, .14, .7)
    _pajaros(p, 10.5, 10.8, 12.4, 16.3, 16.6, 17.7, 19.0, 19.25, 20.8, 41.0, 41.3, 42.5, 43.6)
    # tribuna lejana en la cancha
    for a, b in ((18.2, 21.75), (40.75, 44.15)):
        d = b - a
        _ambiente(p, a, b, ruido(d, 350, 1500) * (.7 + .3 * np.sin(2 * np.pi * .5 * tiempo(d))), .035)
    # papeles en la mesa del padre y fotos sobre el expediente
    for s, nivel in ((22.3, .14), (60.15, .22), (60.5, .16)):
        t = tiempo(.32)
        seco.poner(ruido(.32, 900, 6500) * np.exp(-t * 13) * (1 + .6 * np.sin(t * 90)), s, nivel)
    # chapa del ropero
    t = tiempo(1.4)
    chapa = sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * c) for f, c in ((96, 5), (173, 6), (291, 8), (467, 10)))
    for s, nivel in ((26.75, .07), (55.55, .13)):
        p.poner(chapa + 2 * ruido(1.4, 80, 1500) * np.exp(-t * 18), s, nivel)
    # vestuario: un tubo que gotea y aire
    for a, b in ((33.7, 40.75), (44.15, SILENCIO), (63.05, 67.9)):
        _ambiente(p, a, b, ruido(b - a, 80, 420), .040)
    # la policía: dos sirenas lejos, frenada, puertas y radio
    d = 4.6
    t = tiempo(d)
    tono = 760 + 260 * np.sin(2 * np.pi * .62 * t - 1.2)
    sirena = filtrar(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(tono) / HZ)), 500, 2600) * curva(d, (0, 0), (.5, .7), (2.5, 1), (3.7, .7), (d, 0))
    p.poner(sirena, 50.55, .070, .35)
    t = tiempo(.4)
    for s in (52.6, 52.85, 53.5):
        p.poner(ruido(.4, 60, 1100) * np.exp(-t * 20), s, .30, .35)
    for s in (52.1, 53.95):
        t = tiempo(.45)
        p.poner(ruido(.45, 900, 2800) * (np.sin(2 * np.pi * 9 * t) > -.2), s, .040, .3)
    for i, s in enumerate(np.arange(54.0, 55.6, .30)):                # pasos que bajan
        t = tiempo(.12)
        p.poner(ruido(.12, 60, 800) * np.exp(-t * 45), s, .13 + .02 * i, .6)
    # reja de la celda
    t = tiempo(1.8)
    reja = sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * c) for f, c in ((187, 3), (311, 4), (523, 5), (842, 7), (1370, 9), (2210, 13)))
    p.poner(reja + 2.5 * ruido(1.8, 80, 1800) * np.exp(-t * 22), 67.86, .085)
    t = tiempo(3.7)
    _ambiente(p, 67.9, 71.55, sum(np.sin(2 * np.pi * 50 * k * t) / k ** 1.6 for k in (1, 2, 3, 5)), .028)
    # se apagan las dos luces
    t = tiempo(.05)
    for c in (COMEDOR, SOTANO):
        for s, nivel in ((c - .03, .45), (c + .02, .25)):
            seco.poner(ruido(.05, 900, 7000) * np.exp(-t * 130), s, nivel)
    p.poner(golpe(2.4, 38), SOTANO, .40)
    return reverberar(p.x, 1.6, .30) + reverberar(seco.x, .7, .16)


def main():
    voz = np.zeros(int(DURACION * HZ))
    v = leer(AQUI / "audio/narracion_reynaldo.mp3")[:len(voz)]
    voz[:len(v)] = filtrar(v, 70)
    voz *= .80 / np.abs(voz).max()
    hablando = np.clip(envolvente(voz, .16) / .035, 0, 1)
    m, e = musica(), efectos()
    voz = np.tanh(voz * 2.3) * .66                         # empareja la voz, que tenía picos altos
    m *= .055 / np.sqrt((m ** 2).mean())                   # música unos 15 dB por debajo de la voz cuando habla
    mezcla = m * (1 - .55 * hablando) + e * (1 - .25 * hablando) + voz
    salida = PROYECTO / "salida/audio"
    salida.mkdir(parents=True, exist_ok=True)
    h = hablando > .5
    print(f"hablando: voz {20 * np.log10(np.sqrt((voz[h] ** 2).mean())):.1f} dB, fondo {20 * np.log10(np.sqrt(((mezcla - voz)[:, h] ** 2).mean())):.1f} dB")
    print(f"voz rms {np.sqrt((voz[voz != 0] ** 2).mean()):.3f}  música rms {np.sqrt((m ** 2).mean()):.3f}  efectos rms {np.sqrt((e ** 2).mean()):.3f}  pico {np.abs(mezcla).max():.2f}")
    escribir(salida / "puccio_mezcla.wav", np.tanh(mezcla * 1.05) / np.tanh(1.05))
    print(f"LISTO: {salida / 'puccio_mezcla.wav'}")


if __name__ == "__main__":
    main()
