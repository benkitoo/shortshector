"""Sintetizador mínimo en numpy: música y efectos originales, sin derechos de terceros."""
import subprocess

import numpy as np

HZ = 44100
AZAR = np.random.default_rng(7)
NOTAS = {n: i for i, n in enumerate(("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "Bb", "B"))}


def frecuencia(nota):
    """"A4" es 440."""
    return 440 * 2 ** ((NOTAS[nota[:-1]] + 12 * int(nota[-1]) - 57) / 12)


def tiempo(segundos):
    return np.arange(int(segundos * HZ)) / HZ


def filtrar(x, desde=0, hasta=HZ / 2, suavidad=.35):
    """Pasa banda en frecuencia, con bordes suaves (en octavas)."""
    f = np.fft.rfftfreq(len(x), 1 / HZ)
    lf = np.log2(np.maximum(f, 1e-3))
    g = np.ones_like(f)
    if desde > 0:
        g /= 1 + np.exp(-(lf - np.log2(desde)) / (suavidad / 3))
    if hasta < HZ / 2:
        g /= 1 + np.exp((lf - np.log2(hasta)) / (suavidad / 3))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def ruido(segundos, desde=0, hasta=HZ / 2):
    x = filtrar(AZAR.normal(size=int(segundos * HZ)), desde, hasta)
    return x / (np.abs(x).max() + 1e-9)


def curva(segundos, *puntos):
    """Envolvente por puntos (segundo, nivel)."""
    return np.interp(tiempo(segundos), *zip(*puntos))


def piano(nota, segundos=5.0, fuerza=.7):
    f, t = frecuencia(nota), tiempo(segundos)
    x = np.zeros_like(t)
    for k in range(1, 13):
        fk = f * k * np.sqrt(1 + .00035 * k * k)
        if fk > 9000:
            break
        peso = np.exp(-k * (.62 - .30 * fuerza)) * (1 if k % 7 else .3)
        x += peso * np.sin(2 * np.pi * fk * t + k) * (.75 * np.exp(-t * (.9 + .35 * k) * (f / 260) ** .35) + .25 * np.exp(-t * .45 * (1 + .12 * k)))
    martillo = ruido(.05, 300, 2400) * np.exp(-tiempo(.05) * 90) * .10
    x[:len(martillo)] += martillo
    return x * np.minimum(1, t / .004) * np.minimum(1, (segundos - t) / .3) * fuerza


def cuerdas(notas, segundos, ataque=1.6, soltar=2.0, brillo=1400):
    """Colchón de cuerdas, en estéreo."""
    t = tiempo(segundos)
    lados = np.zeros((2, len(t)))
    for n in notas:
        for voz in range(5):
            f = frecuencia(n) * 2 ** (AZAR.uniform(-9, 9) / 1200)
            vibrato = .0022 * np.sin(2 * np.pi * AZAR.uniform(4.2, 5.6) * t + voz) * np.minimum(1, t / 1.5)
            fase = 2 * np.pi * np.cumsum(f * (1 + vibrato)) / HZ + AZAR.uniform(0, 6)
            onda = sum(np.sin(k * fase) / k for k in range(1, 9) if f * k < 6000)
            pan = AZAR.uniform(.25, .75)
            lados += onda * np.array([[np.sqrt(1 - pan)], [np.sqrt(pan)]])
    lados = np.array([filtrar(l, 40, brillo, .8) for l in lados]) / (len(notas) * 5)
    return lados * np.minimum(1, t / ataque) ** 1.5 * np.minimum(1, (segundos - t) / soltar)


def golpe(segundos=3.0, grave=46):
    """Impacto grave."""
    t = tiempo(segundos)
    x = np.sin(2 * np.pi * (grave * t + 26 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 1.9)
    return x + .35 * ruido(segundos, 30, 260) * np.exp(-t * 5)


def reverberar(estereo, segundos=2.8, mezcla=.3, hasta=4200):
    t = tiempo(segundos)
    n = 2 ** int(np.ceil(np.log2(estereo.shape[1] + len(t))))
    salida = []
    for canal in estereo:
        cola = filtrar(AZAR.normal(size=len(t)), 160, hasta, .8) * np.exp(-t * 6.9 / segundos) * np.minimum(1, t / .012)
        cola /= np.sqrt((cola ** 2).sum())
        mojado = np.fft.irfft(np.fft.rfft(canal, n) * np.fft.rfft(cola, n), n)[:estereo.shape[1]]
        salida.append(canal * (1 - mezcla * .4) + mojado * mezcla)
    return np.array(salida)


class Pista:
    """Una pista estéreo donde se van apoyando los sonidos."""

    def __init__(self, segundos):
        self.x = np.zeros((2, int(segundos * HZ)))

    def poner(self, sonido, segundo, nivel=1.0, pan=.5):
        s = np.atleast_2d(sonido)
        if len(s) == 1:
            s = np.array([s[0] * np.sqrt(2 * (1 - pan)), s[0] * np.sqrt(2 * pan)])
        i = int(segundo * HZ)
        n = min(s.shape[1], self.x.shape[1] - i)
        self.x[:, i:i + n] += s[:, :n] * nivel
        return self


def leer(ruta):
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "f32le", "-ac", "1", "-ar", str(HZ), "-"], check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(d, np.float32).astype(float)


def escribir(ruta, estereo):
    d = (np.clip(estereo, -1, 1).T * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ac", "2", "-ar", str(HZ), "-i", "-", str(ruta)], input=d, check=True)


def envolvente(x, segundos=.12):
    """Nivel suavizado de una señal, para bajar la música cuando habla el narrador."""
    n = int(segundos * HZ)
    c = np.cumsum(np.concatenate([np.zeros(n), np.abs(x), np.zeros(n)]))
    return ((c[2 * n:] - c[:-2 * n]) / (2 * n))[:len(x)]
