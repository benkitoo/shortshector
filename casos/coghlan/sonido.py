"""Banda de sonido del caso Diego Fernández Lima: música y efectos sintetizados, más la narración.

    python casos/coghlan/sonido.py            (necesita numpy y ffmpeg)

Deja la mezcla en salida/audio/coghlan_mezcla.wav. Los tiempos son los de casos/coghlan/tomas.py.
"""
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent.parent
sys.path.insert(0, str(PROYECTO))

from estudio3d.sonido import (AZAR, HZ, Pista, cuerdas, curva, envolvente, escribir, filtrar, golpe, leer, piano,  # noqa: E402
                              reverberar, ruido, tiempo)

DURACION = 63.0
SILENCIO, HUESOS, REGRESO, FINAL = 26.75, 28.15, 54.2, 58.4


def musica():
    m = Pista(DURACION)
    # sol menor: un recuerdo triste que se va oscureciendo
    for a, b, notas, nivel, brillo in ((0, 5.8, ("G2", "D3", "Bb3"), .50, 900), (4.8, 10.0, ("D#2", "Bb2", "G3"), .56, 520),
                                       (9.0, 13.8, ("G2", "D3", "Bb3", "D4"), .44, 1500), (12.8, 16.6, ("C3", "G3", "D#4"), .42, 1000),
                                       (15.6, 19.6, ("Bb2", "F3", "D4"), .42, 1200), (18.6, 23.2, ("G2", "D3", "A3"), .48, 800),
                                       (22.2, SILENCIO, ("D#2", "Bb2", "G3", "A3"), .58, 900)):
        m.poner(cuerdas(notas, b - a, 1.2, 1.0, brillo), a, nivel)
    for s, n, f in ((.4, "G4", .50), (1.9, "Bb4", .42), (3.3, "A4", .42), (4.4, "D4", .40), (6.3, "D#4", .42), (7.7, "D4", .40),
                    (9.5, "D5", .48), (10.4, "Bb4", .40), (11.4, "G4", .40), (12.3, "A4", .42), (13.7, "C5", .40), (14.9, "G4", .38),
                    (16.1, "Bb4", .42), (17.2, "F4", .38), (18.2, "D4", .40), (19.6, "G4", .36), (21.2, "A4", .36), (23.0, "D#4", .38), (24.6, "D4", .40)):
        m.poner(piano(n, 5, f), s, .60, .40 + .2 * AZAR.random())
    m.poner(golpe(4, 42), 5.0, .60).poner(golpe(3.5), 18.8, .40)
    # sube la tensión y se corta antes de los huesos
    d = SILENCIO - 24.4
    t = tiempo(d)
    m.poner(np.sin(2 * np.pi * np.cumsum(98 * 2 ** (t / d)) / HZ) * (t / d) ** 2.2, 24.4, .09).poner(ruido(d, 500, 5000) * (t / d) ** 2.6, 24.4, .18)
    m.x *= curva(DURACION, (0, 1), (SILENCIO - .05, 1), (SILENCIO + .02, 0), (HUESOS - .03, 0), (HUESOS, 1), (DURACION, 1))
    # la causa: grave, con pulso
    m.poner(golpe(4.5, 40), HUESOS, .80)
    for a, b, notas, nivel, brillo in ((HUESOS, 32.4, ("G2", "D3"), .56, 420), (31.2, 36.9, ("D#2", "Bb2", "G3"), .52, 650),
                                       (35.8, 41.2, ("C3", "G3", "D#4"), .44, 800), (39.9, 45.0, ("G2", "D3", "Bb3"), .52, 700),
                                       (44.2, 48.4, ("F#2", "D3", "A3"), .56, 760), (47.2, 51.4, ("G2", "D3"), .46, 480),
                                       (50.2, 55.0, ("D#2", "Bb2", "G3", "D4"), .52, 900)):
        m.poner(cuerdas(notas, b - a, 1.1, 1.0, brillo), a, nivel)
    t = tiempo(.5)
    latido = np.sin(2 * np.pi * (44 * t + 1.4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11)
    for s in np.arange(31.5, REGRESO - .8, 1.12):
        m.poner(latido, s, .32).poner(latido, s + .28, .19)
    m.poner(golpe(3, 46), 44.45, .50)
    for s, n, f in ((32.6, "D4", .40), (34.6, "Bb3", .40), (36.3, "G4", .38), (38.6, "D#4", .38), (40.3, "Bb3", .38), (42.4, "D4", .38),
                    (44.5, "F#4", .46), (46.0, "D4", .38), (48.0, "G3", .40), (49.6, "A3", .38), (50.6, "D4", .40), (52.4, "D#4", .42)):
        m.poner(piano(n, 5, f), s, .60, .40 + .2 * AZAR.random())
    # Diego vuelve: se abre un momento y queda en suspenso
    for a, b, notas, nivel, brillo in ((REGRESO, 57.2, ("Bb2", "F3", "D4", "F4"), .60, 2300), (56.1, 60.4, ("C3", "G3", "D#4"), .42, 1200),
                                       (59.4, DURACION, ("G2", "D3", "A3"), .44, 700)):
        m.poner(cuerdas(notas, b - a, .9, 1.4, brillo), a, nivel)
    for s, n, f in ((REGRESO, "Bb2", .70), (REGRESO, "D4", .62), (REGRESO + .05, "F4", .62), (55.0, "A4", .46), (55.6, "Bb4", .48),
                    (56.4, "G4", .44), (57.4, "D#4", .40), (FINAL, "D4", .46), (59.8, "A4", .38), (61.0, "G4", .36)):
        m.poner(piano(n, 5, f), s, .62, .42 + .16 * AZAR.random())
    x = reverberar(m.x, 3.0, .42)
    return x * curva(DURACION, (0, 1), (SILENCIO + .10, 1), (SILENCIO + .45, 0), (HUESOS - .05, 0), (HUESOS, 1), (DURACION - 1.6, 1), (DURACION, 0))


def _ambiente(p, a, b, sonido, nivel):
    d, borde = b - a, curva(b - a, (0, 0), (.25, 1), (b - a - .2, 1), (b - a, 0))
    n = min(len(borde), sonido.shape[-1])
    p.poner(sonido[..., :n] * borde[:n], a, nivel)


def _pajaros(p, segundos, tono=3500, nivel=.020):
    for s in segundos:
        t = tiempo(.12)
        p.poner(np.sin(2 * np.pi * np.cumsum(tono + 1000 * np.sin(t * 65 + s)) / HZ) * np.sin(np.pi * t / .12) ** 2, s, nivel, .3 + .4 * AZAR.random())


def _grillos(p, a, b, nivel=.022):
    t = tiempo(b - a)
    x = np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.35 * t) > -.2)
    _ambiente(p, a, b, filtrar(x, 3000, 6000) + .8 * ruido(b - a, 90, 500), nivel)


def efectos():
    p, seco = Pista(DURACION), Pista(DURACION)
    # avenida de día: aire y un colectivo que pasa
    _ambiente(p, 0, 3.4, ruido(3.4, 120, 900), .055)
    t = tiempo(3.6)
    p.poner((ruido(3.6, 50, 500) + .5 * np.sin(2 * np.pi * 62 * t)) * np.exp(-((t - 1.7) / .8) ** 2), .2, .15, .65)
    _pajaros(p, (.5, .8, 2.2))
    _grillos(p, 2.8, 9.3)
    # aula: el murmullo del recreo, muy lejos, y un timbre apagado
    _ambiente(p, 9.3, 13.0, ruido(3.7, 260, 900), .040)
    # comisaría: zumbido del tubo y las últimas teclas
    t = tiempo(2.8)
    _ambiente(p, 13.0, 15.8, sum(np.sin(2 * np.pi * 100 * k * t) / k ** 1.6 for k in (1, 2, 3, 5)) + .5 * ruido(2.8, 60, 320), .026)
    for s in (13.02, 13.17, 13.29, 13.46, 13.58):
        t = tiempo(.05)
        seco.poner(ruido(.05, 900, 6000) * np.exp(-t * 110), s, .20)
    # living: el reloj, mientras el teléfono no suena
    for i, s in enumerate(np.arange(15.95, 18.7, .5)):
        t = tiempo(.03)
        p.poner(np.sin(2 * np.pi * (2100 if i % 2 else 1750) * t) * np.exp(-t * 190), s, .12)
    # la obra: aire, pájaros y golpes de cuchara lejanos
    _ambiente(p, 18.8, 24.4, ruido(5.6, 120, 1000), .050)
    _pajaros(p, (19.4, 19.6, 21.3, 23.1, 23.4, 24.9, 25.2, 26.1))
    for s in (19.9, 20.35, 22.0, 22.4):
        t = tiempo(.22)
        p.poner(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * c) for f, c in ((1240, 26), (2310, 34), (3720, 44))), s, .035, .25)
    _ambiente(p, 24.4, 27.2, ruido(2.8, 120, 800), .050)
    _ambiente(p, 27.2, 31.4, ruido(4.2, 120, 700), .030)
    # la tierra cede: unos terrones primero y después el resto (ver `desmoronar`)
    for s in (27.62, 27.80, 27.95, 28.10):
        t = tiempo(.16)
        seco.poner(ruido(.16, 120, 1500) * np.exp(-t * 32), s, .20, .5)
    t = tiempo(2.2)
    seco.poner(ruido(2.2, 60, 1300) * np.minimum(1, t / .10) * np.exp(-t * 2.3) * (1 + .5 * np.sin(t * 47) * np.sin(t * 13)), 28.12, .55)
    for _ in range(26):
        d = .08 + .12 * AZAR.random()
        t = tiempo(d)
        seco.poner(ruido(d, 90, 1100) * np.exp(-t * 36), 28.2 + 1.5 * AZAR.random() ** 1.4, .10 + .16 * AZAR.random(), .3 + .4 * AZAR.random())
    # laboratorio y aula vacía
    for a, b, f in ((31.4, 36.1, 100), (36.1, 40.2, 50)):
        t = tiempo(b - a)
        _ambiente(p, a, b, sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in (1, 2, 3, 5)) + .5 * ruido(b - a, 60, 320), .024)
    _ambiente(p, 40.2, 47.4, ruido(7.2, 70, 420), .040)
    _ambiente(p, 47.4, 50.4, ruido(3.0, 130, 1000), .050)
    _pajaros(p, (47.7, 48.0, 49.5))
    _ambiente(p, 50.4, 54.2, ruido(3.8, 60, 320), .034)
    # cementerio y jardín: viento suave, pájaros y, al irse la luz, grillos
    _ambiente(p, 54.2, 60.0, ruido(5.8, 150, 1100), .045)
    _pajaros(p, (54.5, 54.75, 55.7, 57.0), 3900)
    _grillos(p, 59.2, 62.9, .020)
    return reverberar(p.x, 1.6, .30) + reverberar(seco.x, .7, .16)


def main():
    voz = np.zeros(int(DURACION * HZ))
    v = leer(AQUI / "audio/narracion_reynaldo.mp3")[:len(voz)]
    voz[:len(v)] = filtrar(v, 70)
    voz *= .80 / np.abs(voz).max()
    hablando = np.clip(envolvente(voz, .16) / .035, 0, 1)
    m, e = musica(), efectos()
    voz = np.tanh(voz * 1.7) * .62                         # empareja la voz
    m *= .045 / np.sqrt((m ** 2).mean())
    mezcla = m * (1 - .55 * hablando) + e * (1 - .25 * hablando) + voz
    salida = PROYECTO / "salida/audio"
    salida.mkdir(parents=True, exist_ok=True)
    h = hablando > .5
    print(f"hablando: voz {20 * np.log10(np.sqrt((voz[h] ** 2).mean())):.1f} dB, fondo {20 * np.log10(np.sqrt(((mezcla - voz)[:, h] ** 2).mean())):.1f} dB, pico {np.abs(mezcla).max():.2f}")
    escribir(salida / "coghlan_mezcla.wav", np.tanh(mezcla * 1.05) / np.tanh(1.05))
    print(f"LISTO: {salida / 'coghlan_mezcla.wav'}")


if __name__ == "__main__":
    main()
