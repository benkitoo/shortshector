"""Banda de sonido del caso Madaf: música y efectos sintetizados, más la narración.

    python casos/madaf/sonido.py            (necesita numpy y ffmpeg)

Deja la mezcla en salida/audio/madaf_mezcla.wav. Los tiempos son los de casos/madaf/tomas.py.
"""
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.sonido import (AZAR, HZ, Pista, cuerdas, curva, envolvente, escribir, filtrar, golpe, leer, piano,  # noqa: E402
                              reverberar, ruido, tiempo)

DURACION = 68.5
SILENCIO, REVELACION, APAGON = 44.5, 46.0, 66.3


def musica():
    m = Pista(DURACION)
    # primera parte: re menor, oscuro, con un pulso que casi no se nota
    for a, b, notas, nivel, brillo in ((0, 6.2, ("D2", "A2", "D3"), .55, 500), (4.6, 10.4, ("D3", "F3", "A3", "C4"), .42, 1500),
                                       (9.6, 16.6, ("Bb2", "F3", "A3", "D4"), .42, 1500), (15.7, 21.6, ("D2", "A2", "C#3"), .55, 420),
                                       (20.6, 28.2, ("D2", "A2", "F3"), .55, 650), (27.4, 32.2, ("C#2", "G2", "Bb2"), .60, 480),
                                       (31.4, 36.8, ("D2", "A2", "E3"), .50, 700), (35.8, 39.4, ("Bb2", "F3", "D4"), .42, 1100),
                                       (38.5, SILENCIO, ("D2", "A2", "D3", "E3"), .62, 900)):
        m.poner(cuerdas(notas, b - a, 1.2, 1.0, brillo), a, nivel)
    t = tiempo(.5)
    latido = np.sin(2 * np.pi * (44 * t + 1.4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11)
    for s in np.arange(20.7, SILENCIO - .4, 1.04):
        fuerza = .34 + .30 * (s > 38.5)
        m.poner(latido, s, fuerza).poner(latido, s + .27, fuerza * .6)
    for s, n, f in ((.35, "D4", .5), (1.9, "A3", .4), (3.6, "C#4", .45),                             # apertura
                    (5.0, "F5", .42), (5.7, "A4", .35), (6.4, "C5", .35), (7.4, "D5", .40),           # la heladería, un recuerdo
                    (8.7, "A4", .35), (9.8, "F5", .42), (10.5, "D5", .35), (11.2, "Bb4", .35), (12.2, "A4", .40),
                    (13.2, "D5", .38), (13.9, "F5", .35), (14.8, "E5", .40),
                    (17.6, "D4", .40), (19.3, "C#4", .42), (21.4, "D4", .38), (23.8, "F4", .38), (25.2, "E4", .40),
                    (28.0, "C#4", .42), (30.2, "Bb3", .42), (32.0, "D4", .36), (34.0, "A3", .36),
                    (36.1, "F4", .42), (36.8, "Bb4", .38), (37.6, "D5", .40)):
        m.poner(piano(n, 5, f), s, .60, .40 + .2 * AZAR.random())
    m.poner(golpe(4), 0, .55).poner(golpe(4, 40), 15.7, .75).poner(golpe(3, 44), 27.5, .45)
    # sube la tensión y se corta en seco
    d = SILENCIO - 41.9
    t = tiempo(d)
    m.poner(np.sin(2 * np.pi * np.cumsum(110 * 2 ** (t / d)) / HZ) * (t / d) ** 2.2, 41.9, .10)
    m.poner(ruido(d, 500, 5200) * (t / d) ** 2.6, 41.9, .22)
    m.x *= curva(DURACION, (0, 1), (SILENCIO - .05, 1), (SILENCIO + .02, 0), (REVELACION - .32, 0), (REVELACION - .30, 1), (DURACION, 1))
    # segunda parte: se abre
    for a, b, notas, nivel, brillo in ((REVELACION, 49.6, ("Bb2", "F3", "D4", "F4"), .62, 2400), (48.6, 52.4, ("F2", "C3", "A3", "C4"), .56, 2200),
                                       (51.4, 55.6, ("C3", "G3", "E4", "G4"), .52, 2200), (54.7, 59.2, ("D3", "A3", "F4"), .44, 1300),
                                       (58.4, 62.2, ("Bb2", "F3", "D4"), .36, 900), (61.0, APAGON + .1, ("D2", "A2", "F3"), .40, 700)):
        m.poner(cuerdas(notas, b - a, 1.0 if a == REVELACION else 1.4, 1.2, brillo), a, nivel)
    for n, f in (("Bb2", .8), ("F3", .6), ("D4", .7), ("F4", .7)):
        m.poner(piano(n, 6, f), REVELACION, .60)
    for s, n, f in ((46.8, "A4", .45), (47.4, "Bb4", .5), (48.6, "C5", .55), (48.62, "F3", .5), (49.5, "A4", .42), (50.3, "F4", .42),
                    (51.4, "E5", .50), (51.42, "C3", .5), (52.3, "D5", .42), (53.1, "C5", .42), (53.9, "G4", .42),
                    (54.9, "F4", .50), (54.92, "D3", .45), (56.2, "E4", .40), (57.3, "D4", .42), (58.7, "Bb3", .46), (60.1, "A3", .40),
                    (61.5, "D4", .42), (62.8, "F4", .38), (64.1, "E4", .40), (65.3, "D4", .44)):
        m.poner(piano(n, 5, f), s, .62, .42 + .16 * AZAR.random())
    x = reverberar(m.x, 3.0, .42)
    # la cola de la reverberación también se corta antes de la revelación
    return x * curva(DURACION, (0, 1), (SILENCIO + .10, 1), (SILENCIO + .45, .0), (REVELACION - .3, 0), (REVELACION - .02, 1), (DURACION - 1.2, 1), (DURACION, 0))


def _ambiente(p, a, b, sonido, nivel):
    d = b - a
    p.poner(sonido[..., :int(d * HZ)] * curva(d, (0, 0), (.25, 1), (d - .2, 1), (d, 0))[:int(d * HZ)], a, nivel)


def efectos():
    p, seco = Pista(DURACION), Pista(DURACION)
    # zumbido del tubo de luz en la sala y en la celda
    for a, b, f in ((0, 4.8, 100), (27.5, 31.4, 100), (61.1, APAGON, 100), (31.4, 38.55, 50)):
        t = tiempo(b - a)
        _ambiente(p, a, b, sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in (1, 2, 3, 5)) + .5 * ruido(b - a, 60, 320), .030)
    # calle de barrio: aire, un auto que pasa y pájaros
    d = 15.7 - 4.8
    _ambiente(p, 4.8, 15.7, ruido(d, 120, 900), .055)
    t = tiempo(4.5)
    p.poner(ruido(4.5, 70, 700) * np.exp(-((t - 2.1) / .85) ** 2), 6.0, .16, .7)
    for s in (5.4, 5.75, 8.9, 9.15, 9.4, 12.6, 14.4, 14.62):
        t = tiempo(.13)
        p.poner(np.sin(2 * np.pi * np.cumsum(3300 + 900 * np.sin(t * 60 + s)) / HZ) * np.sin(np.pi * t / .13) ** 2, s, .022, .3)
    # noche: grillos y un perro muy lejos
    t = tiempo(5.0)
    grillos = np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.35 * t) > -.2)
    _ambiente(p, 15.75, 20.7, filtrar(grillos, 3000, 6000) + .8 * ruido(5.0, 90, 500), .024)
    for s in (17.0, 17.42, 19.1):
        t = tiempo(.16)
        p.poner(filtrar(np.sign(np.sin(2 * np.pi * (330 - 500 * t) * t)) * np.sin(np.pi * t / .16), 300, 1100), s, .022, .2)
    # papeles: fotos sobre el expediente y hojas del almanaque
    for s, nivel in ((20.75, .20), (22.88, .22)):
        t = tiempo(.32)
        seco.poner(ruido(.32, 900, 6500) * np.exp(-t * 13) * (1 + .6 * np.sin(t * 90)), s, nivel)
    for s in (38.95, 39.33, 39.70):
        t = tiempo(.42)
        seco.poner(ruido(.42, 700, 7500) * np.sin(np.pi * (t / .42) ** .6) ** 2 * (1 + .5 * np.sin(t * 130)), s, .20)
    for s in np.arange(40.5, SILENCIO - .1, .5):                      # reloj
        t = tiempo(.03)
        p.poner(np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 190), s, .10)
    # reja de la celda
    t = tiempo(1.8)
    reja = sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * c) for f, c in ((187, 3), (311, 4), (523, 5), (842, 7), (1370, 9), (2210, 13)))
    p.poner(reja + 2.5 * ruido(1.8, 80, 1800) * np.exp(-t * 22), 31.38, .085)
    # la puerta: picaporte, bisagra y el aire de afuera
    t = tiempo(.09)
    for s, nivel in ((45.52, .20), (45.63, .28)):
        seco.poner(ruido(.09, 500, 4500) * np.exp(-t * 60), s, nivel)
    t = tiempo(.95)
    crujido = np.sin(2 * np.pi * np.cumsum(330 + 120 * t + 25 * np.sin(2 * np.pi * 7 * t)) / HZ) * (AZAR.random(len(t)) < .35)
    p.poner(filtrar(crujido, 350, 2600) * np.sin(np.pi * t / .95), 45.75, .10)
    _ambiente(p, 45.8, 54.9, ruido(9.1, 150, 1100), .045)
    for s in (47.2, 47.5, 49.4, 49.62, 49.85, 52.0, 52.25, 53.8):
        t = tiempo(.11)
        p.poner(np.sin(2 * np.pi * np.cumsum(3800 + 1100 * np.sin(t * 70 + s)) / HZ) * np.sin(np.pi * t / .11) ** 2, s, .022, .65)
    _ambiente(p, 54.9, 61.1, ruido(6.2, 70, 380), .040)
    # se apaga la lámpara
    t = tiempo(.05)
    for s, nivel in ((APAGON - .03, .45), (APAGON + .02, .25)):
        seco.poner(ruido(.05, 900, 7000) * np.exp(-t * 130), s, nivel)
    p.poner(golpe(2.2, 38), APAGON, .35)
    return reverberar(p.x, 1.6, .30) + reverberar(seco.x, .7, .16)


def main():
    voz = np.zeros(int(DURACION * HZ))
    v = leer(AQUI / "audio/narracion_reynaldo.mp3")[:len(voz)]
    voz[:len(v)] = filtrar(v, 70)
    voz *= .80 / np.abs(voz).max()
    hablando = np.clip(envolvente(voz, .16) / .035, 0, 1)
    m, e = musica(), efectos()
    voz = np.tanh(voz * 1.7) * .62                         # empareja la voz, que tenía picos altos
    m *= .055 / np.sqrt((m ** 2).mean())                   # música unos 15 dB por debajo de la voz cuando habla
    mezcla = m * (1 - .55 * hablando) + e * (1 - .25 * hablando) + voz
    salida = PROYECTO / "salida/audio"
    salida.mkdir(parents=True, exist_ok=True)
    h = hablando > .5
    print(f"hablando: voz {20 * np.log10(np.sqrt((voz[h] ** 2).mean())):.1f} dB, fondo {20 * np.log10(np.sqrt(((mezcla - voz)[:, h] ** 2).mean())):.1f} dB")
    print(f"voz rms {np.sqrt((voz[voz != 0] ** 2).mean()):.3f}  música rms {np.sqrt((m ** 2).mean()):.3f}  efectos rms {np.sqrt((e ** 2).mean()):.3f}  pico {np.abs(mezcla).max():.2f}")
    escribir(salida / "madaf_mezcla.wav", np.tanh(mezcla * 1.05) / np.tanh(1.05))
    print(f"LISTO: {salida / 'madaf_mezcla.wav'}")


if __name__ == "__main__":
    main()
