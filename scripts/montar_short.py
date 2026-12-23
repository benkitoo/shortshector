"""Une las tomas de un corto con textos y sonido. No necesita Blender: Python y ffmpeg.

    python scripts/montar_short.py --caso madaf

Antes: las tomas en salida/videos/CASO/ y la mezcla en salida/audio/CASO_mezcla.wav (casos/CASO/sonido.py).
Deja el video en salida/videos/CASO_final.mp4. Con --tomas CARPETA y --salida ARCHIVO se usan otros lugares.
"""
import argparse
import ast
import importlib.util
import re
import subprocess
from pathlib import Path

PROYECTO = Path(__file__).resolve().parent.parent
FUENTES = PROYECTO / "recursos/fuentes"
DORADO = r"\1c&H4FC3F5&"           # en ASS los colores van azul, verde, rojo

ENCABEZADO = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Oswald SemiBold,104,&H00F4F4F4,&H00FFFFFF,&H00080808,&H00000000,0,0,0,0,100,100,1,0,1,5,0,5,90,90,0,1
Style: Grande,Oswald SemiBold,196,&H00F4F4F4,&H00FFFFFF,&H40080808,&H00000000,0,0,0,0,100,100,6,0,1,3,0,5,60,60,0,1
Style: Chico,Oswald Medium,52,&H00E4E4E4,&H00FFFFFF,&H40080808,&H00000000,0,0,0,0,100,100,9,0,1,2,0,5,60,60,0,1
Style: Aviso,Oswald Medium,30,&H50F0F0F0,&H00FFFFFF,&H90080808,&H00000000,0,0,0,0,100,100,6,0,1,2,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def cargar_textos(caso):
    ficha = importlib.util.spec_from_file_location("textos", PROYECTO / f"casos/{caso}/textos.py")
    m = importlib.util.module_from_spec(ficha)
    ficha.loader.exec_module(m)
    return m


def tiempos_de_tomas(caso):
    """Lee la tabla TOMAS sin importar el archivo, que necesita Blender."""
    texto = (PROYECTO / f"casos/{caso}/tomas.py").read_text(encoding="utf-8")
    tabla = next(n for n in ast.parse(texto).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TOMAS").value
    return {k.value: tuple(e.value for e in v.elts[:2]) for k, v in zip(tabla.keys, tabla.values)}


def _t(s):
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def _linea(desde, hasta, estilo, texto, capa=1):
    return f"Dialogue: {capa},{_t(desde)},{_t(hasta)},{estilo},,0,0,0,,{texto}\n"


def entrada(m):
    """Segundos del fundido desde negro al empezar. Con 0, el primer cuadro ya muestra la imagen y el texto."""
    return getattr(m, "ENTRADA", .35)


def subtitulos(m, total):
    s = ENCABEZADO
    for desde, hasta, frase, *alto in m.SUBTITULOS:
        partes = [p.strip() for p in frase.split("|")]
        largos = [len(p) + 3 for p in partes]
        t = desde
        for p, n in zip(partes, largos):
            fin = t + (hasta - desde) * n / sum(largos)
            p = re.sub(r"\*(.+?)\*", lambda x: "{" + DORADO + "}" + x[1] + r"{\1c&HF4F4F4&}", p)
            aparece = r"\fad(0,40)}" if t == 0 and not entrada(m) else r"\fad(50,40)\fscx90\fscy90\t(0,110,\fscx100\fscy100)}"
            s += _linea(t, fin, "Sub", r"{\pos(540," + str(alto[0] if alto else 1335) + r")\blur1.2" + aparece + p)
            t = fin
    for desde, hasta, chico, grande in m.TITULOS:
        s += _linea(desde, hasta, "Grande", r"{\pos(540,305)\blur1\fad(350,350)\fsp0\t(0,3000,\fsp10)}" + grande)
        if chico:
            s += _linea(desde + .15, hasta, "Chico", r"{\pos(540,168)\blur.8\fad(350,350)}" + chico)
        s += _linea(desde + .1, hasta, "Chico", r"{\pos(540,424)\an5\bord0\fad(350,350)" + DORADO + r"\fscx0\t(0,450,\fscx100)\p1}m 0 0 l 150 0 l 150 6 l 0 6{\p0}")
    desde, hasta, uno, dos = m.CIERRE
    s += _linea(0, desde - .4, "Aviso", r"{\pos(64,236)\fad(600,300)}" + m.AVISO, 0)
    s += _linea(desde, hasta, "Sub", r"{\pos(540,900)\fs84\fad(300,250)}" + uno)
    palabras = dos.split()
    medio = len(palabras) // 2
    s += _linea(desde + .1, hasta, "Aviso", r"{\pos(540,1010)\an8\fs36\fsp2\1a&H20&\fad(300,250)}" + " ".join(palabras[:medio]) + r"\N" + " ".join(palabras[medio:]))
    return s


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--caso", default="madaf")
    p.add_argument("--tomas", type=Path)
    p.add_argument("--salida", type=Path)
    p.add_argument("--calidad", type=int, default=20, help="crf de x264: menos es mejor")
    p.add_argument("--rapido", action="store_true", help="codifica rápido, para pruebas")
    op = p.parse_args()
    carpeta = (op.tomas or PROYECTO / f"salida/videos/{op.caso}").resolve()
    salida = (op.salida or PROYECTO / f"salida/videos/{op.caso}_final.mp4").resolve()
    mezcla = PROYECTO / f"salida/audio/{op.caso}_mezcla.wav"
    m, tiempos = cargar_textos(op.caso), tiempos_de_tomas(op.caso)
    faltan = [n for n in tiempos if not (carpeta / f"toma_{n:02d}.mp4").exists()]
    if faltan:
        raise SystemExit(f"Faltan tomas: {faltan}")
    total = max(b for _, b in tiempos.values())
    ass = salida.with_suffix(".ass")
    ass.write_text(subtitulos(m, total), encoding="utf-8")

    entradas, filtros, tramos = [], [], []
    for i, (n, (a, b)) in enumerate(tiempos.items()):
        entradas += ["-i", str(carpeta / f"toma_{n:02d}.mp4")]
        cuadros = round(b * 30) - round(a * 30)
        cola = m.FUNDIDOS.get(n, 0)
        filtros.append(f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=2,"
                       f"trim=end_frame={cuadros + round(cola * 30)},setpts=PTS-STARTPTS,settb=1/30[v{i}]")
        previa = tramos[-1] if tramos else None
        if previa and previa[2]:                       # la anterior termina en fundido
            filtros.append(f"[{previa[0]}][v{i}]xfade=transition=fade:duration={previa[2]}:offset={previa[1] / 30:.5f},settb=1/30[x{i}]")
            tramos[-1] = (f"x{i}", previa[1] + cuadros, cola)
        else:
            tramos.append((f"v{i}", cuadros, cola))
    filtros.append("".join(f"[{t[0]}]" for t in tramos) + f"concat=n={len(tramos)}:v=1[todo]")
    abre = f"fade=in:st=0:d={entrada(m)}," if entrada(m) else ""
    filtros.append(f"[todo]eq=gamma=1.13:saturation=1.04,vignette=angle=PI/7,noise=alls=3:allf=t,{abre}ass=filename={ass.name}:fontsdir=fuentes,"
                   f"fade=out:st={total - .35}:d=0.35[video]")
    filtros.append(f"[{len(tiempos)}:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[audio]")
    # ffmpeg corre en la carpeta de salida para no tener que escapar rutas de Windows en los filtros
    fuentes = salida.parent / "fuentes"
    fuentes.mkdir(exist_ok=True)
    for f in FUENTES.glob("*.ttf"):
        (fuentes / f.name).write_bytes(f.read_bytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entradas, "-i", str(mezcla), "-filter_complex", ";".join(filtros),
                    "-map", "[video]", "-map", "[audio]", "-t", str(total), "-c:v", "libx264", "-crf", str(op.calidad),
                    "-maxrate", "12M", "-bufsize", "24M", "-preset", "ultrafast" if op.rapido else "medium", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart", str(salida)], cwd=salida.parent, check=True)
    for f in fuentes.iterdir():
        f.unlink()
    fuentes.rmdir()
    ass.unlink()
    print(f"LISTO: {salida} ({total} segundos)")


if __name__ == "__main__":
    main()
