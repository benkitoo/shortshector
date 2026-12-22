"""Las 13 tomas del corto sobre el caso Nelson Madaf.

Cada función arma una toma completa. Los segundos salen de la narración (audio/narracion_reynaldo.mp3).
Es una reconstrucción: personajes ficticios, sin violencia en pantalla.
"""
from pathlib import Path

from estudio3d.animacion import marcar_hueso, parpadear, transicion
from estudio3d.escenarios.heladeria import helado
from estudio3d.escenarios.piezas import Pieza, foto
from estudio3d.materiales import liso
from estudio3d.poses import apoyar_mano, cerrar_dedos, orientar_mano, pose, respirar, sentar, sostener
from estudio3d.tomas import animar

FOTOS = Path(__file__).resolve().parent / "fotos"


def _parpadeos(rig, *cuadros):
    for c in cuadros:
        parpadear(rig, c)


# ---------------------------------------------------------------- interrogatorio

def _detenido(t):
    t.escenario("sala_interrogatorio")
    raiz, rig = t.personaje("joven", "Joven")
    sentar(raiz, rig)
    apoyar_mano(rig, ".L", 1, (.118, .055, .802), (-.75, -1, -.02))
    apoyar_mano(rig, ".R", 1, (-.112, .035, .807), (.62, -1, -.02))
    pose(rig, "columna1", (1, (5, 0, 0)))
    pose(rig, "pecho", (1, (4, 0, 0)))
    respirar(rig, t.fin, (6, 0, 0))
    return raiz, rig


def toma_01(t):
    """«Lo acusaron de matar a una chica. Pero la chica…»: Nelson levanta la vista."""
    raiz, rig = _detenido(t)
    a, b = t.cuadro(.5), t.cuadro(2.6)
    pose(rig, "cuello", (1, (10, 0, 0)), (a, (10, 0, 0)), (b - 14, (1, -3, 0)))
    pose(rig, "cabeza", (1, (15, 3, 2)), (a, (15, 3, 2)), (b - 10, (-2, -4, 0)), (t.fin, (-3, -5, -1)))
    for c, x, z in ((1, 0, -.15), (a, 0, -.15), (a + 16, .02, .02), (b, .02, .02), (b + 6, 0, 0), (t.fin, 0, .005)):
        marcar_hueso(rig, "mirada", c, mundo=(x, 0, z))
    transicion(raiz, "tristeza", 1, 2, .32)
    transicion(raiz, "miedo", a + 8, b, .36)
    _parpadeos(rig, a + 6, b + 10, b + 48)
    t.plano((.23, -1.22, 1.24), (.17, -.98, 1.25), (0, .20, 1.19), (0, .20, 1.23), 60, 2.8, pulso=.7)


def toma_06(t):
    """«Según su abogado, confesó el crimen bajo tortura.»: solo se lo ve quieto y cabizbajo."""
    raiz, rig = _detenido(t)
    pose(rig, "cuello", (1, (9, 0, 0)), (t.fin, (12, 0, 0)))
    pose(rig, "cabeza", (1, (12, 3, 2)), (60, (15, 2, 2)), (t.fin, (19, -2, 2)))
    marcar_hueso(rig, "mirada", 1, mundo=(0, 0, -.16))
    transicion(raiz, "tristeza", 1, 2, .55)
    _parpadeos(rig, 30, 76, 84)
    corte = t.cuadro(29.2)
    t.plano((.95, -2.70, 1.72), (.86, -2.52, 1.68), (.02, .10, 1.06), lente=33, b=corte - 1)
    t.plano((-.62, -1.45, 1.20), (-.52, -1.28, 1.20), (0, .16, 1.10), lente=52, enfoque=3.2, a=corte)


def toma_13(t):
    """«¿Cuántos años puede perder una persona…?»: la sala vacía, y se apaga la lámpara."""
    col = t.escenario("sala_interrogatorio")
    apagon = t.cuadro(66.3)
    nombres = {o.name.split(".")[0]: o for o in col.all_objects}
    for nombre, resto in (("Luz foco", 0), ("Luz rebote mesa", 0), ("Luz ambiente", .16), ("Luz contra", .55)):
        luz = nombres[nombre].data
        animar(luz, "energy", (apagon - 1, luz.energy), (apagon, luz.energy * resto), interpolacion="CONSTANT")
    nodos = nombres["Foco"].data.materials[0].node_tree.nodes
    fuerza = next(n for n in nodos if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    animar(fuerza, "default_value", (apagon - 1, 22), (apagon, .25), (apagon + 14, 0))
    t.plano((.40, -2.62, 1.52), (.20, -2.10, 1.42), (0, .15, 1.12), (0, .15, 1.05), 34, pulso=.6)


# ---------------------------------------------------------------- heladería

BANCO_FINAL = dict(desde=(.10, -3.30, 1.02), hasta=(.04, -3.72, 1.10), mira_desde=(0, .10, .92), mira_hasta=(0, .10, 1.02))


def _en_el_banco(t):
    t.escenario("heladeria")
    nelson = t.personaje("joven", "Joven", (-.38, -.30, 0), 6)
    claudia = t.personaje("claudia", "Claudia", (.40, -.27, 0), -6, .93)
    for (raiz, rig), lado, m, crema in ((nelson, ".R", -1, (.30, .15, .065)), (claudia, ".L", 1, (.55, .20, .22))):
        sentar(raiz, rig, altura=.43 if m < 0 else .465)
        otra = ".L" if lado == ".R" else ".R"
        apoyar_mano(rig, otra, 1, (-m * .125, .10, .625), (m * .15, -1, -.10), .15)
        cerrar_dedos(rig, otra, 1, (12, 22, 12))
        cerrar_dedos(rig, lado, 1, (42, 55, 30), 1)
        orientar_mano(rig, lado, 1, (m * .185, -.05, .865), (-m * .35, -1, .20), (-m, -.25, .05))
        cono = helado(f"Helado{lado}", crema, t.col)
        sostener(rig, lado, cono, (0, .062, .034))
        cono.location.z -= .055
        pose(rig, "columna1", (1, (4, 0, 0)))
        respirar(rig, t.fin, (4, 0, 0), 1.2, 96 + 6 * m)
        marcar_hueso(rig, "mirada", 1, mundo=(0, 0, -.02))
    return nelson, claudia


def _probar_helado(rig, lado, inicio):
    """Lleva el helado cerca de la boca y lo baja."""
    m = 1 if lado == ".L" else -1
    for c, muneca, dedos in ((inicio, (m * .185, -.05, .865), (-m * .35, -1, .20)), (inicio + 24, (m * .165, .045, 1.035), (-m * .75, -.80, .22)),
                             (inicio + 40, (m * .165, .045, 1.037), (-m * .75, -.80, .22)), (inicio + 68, (m * .185, -.05, .870), (-m * .35, -1, .20))):
        orientar_mano(rig, lado, c, muneca, dedos, (-m, -.25, .05))
    pose(rig, "cabeza", (inicio + 6, (3, 0, 0)), (inicio + 26, (13, -5 * m, 0)), (inicio + 42, (12, -5 * m, 0)))


def toma_02(t):
    """«San Luis, mil novecientos ochenta y nueve.»: la heladería al atardecer."""
    _, claudia = _en_el_banco(t)
    pose(claudia[1], "cabeza", (1, (2, -10, 0)), (t.fin, (2, -16, 0)))
    t.plano((1.25, -5.75, 1.05), (.75, -5.15, 1.30), (-.05, 1.6, 2.35), (-.02, .8, 1.35), 36, pulso=.5)


def toma_03(t):
    """«Nelson Madaf, de diecinueve años, sale a tomar un helado con Claudia Díaz, de quince.»"""
    (_, nelson), (_, claudia) = _en_el_banco(t)
    corte = t.cuadro(12.95)
    _probar_helado(nelson, ".R", 14)
    pose(nelson, "cabeza", (74, (2, 0, 0)), (92, (0, -9, 1)), (corte + 10, (0, -7, 1)), (corte + 34, (1, 20, 0)), (t.fin, (2, 17, 0)))
    pose(claudia, "cabeza", (1, (2, -4, 0)), (corte - 4, (2, -2, 0)), (corte + 26, (3, -17, 0)), (t.fin, (3, -13, 0)))
    _parpadeos(nelson, 10, 52, 88, corte + 28)
    _parpadeos(claudia, 30, corte + 20, corte + 62)
    t.plano((-.62, -1.95, 1.14), (-.55, -1.72, 1.15), (-.34, .05, 1.13), (-.34, .05, 1.16), 50, 2.8, b=corte - 1)
    t.plano(**BANCO_FINAL, lente=42, enfoque=4, a=corte)


def toma_04(t):
    """«Después de ese encuentro, Claudia desaparece sin dejar rastro.»: el mismo banco, vacío, de noche."""
    t.escenario("heladeria_noche")
    cono = helado("Helado caido", (.55, .20, .22), t.col)
    cono.location, cono.rotation_euler = (.40, -.13, .462), (1.45, .15, .9)
    charco = Pieza().torno((0, 0, 0), [(.085, 0), (.078, .004), (0, .0055)], 26)
    charco.crear("Crema derretida", liso("Crema derretida", (.42, .15, .16), .18), t.col).location = (.33, -.035, .4315)
    b = BANCO_FINAL
    t.plano(b["hasta"], (.16, -2.45, .92), b["mira_hasta"], (.20, .10, .66), 42, 4)


# ---------------------------------------------------------------- expediente y almanaque

def toma_05(t):
    """«Las sospechas caen sobre Nelson. Lo detuvieron recién en 1993.»: el expediente."""
    t.escenario("expediente")
    foto("Foto Claudia", FOTOS / "claudia.jpg", (-.090, .085, .0135), .135, .170, t.col, 7)
    foto("Foto Nelson", FOTOS / "joven.jpg", (.085, -.045, .0150), .150, .188, t.col, -5)
    medio = t.cuadro(22.9)
    t.plano((-.10, -.22, .50), (-.06, -.17, .47), (-.075, .075, 0), (-.04, .06, 0), 50, 5.6, b=medio - 1, pulso=.6)
    t.plano((.02, -.36, .52), (.07, -.24, .36), (.06, -.045, 0), (.083, -.035, 0), 50, 4, a=medio, pulso=.6)


def toma_08(t):
    """«Tres años después, en 1998, se confirmó algo que nadie esperaba.»: pasan las hojas y se va la luz."""
    col = t.escenario("almanaque")
    hojas = {o.name: o for o in col.all_objects if o.name.startswith("Hoja")}
    for k, segundo in enumerate((38.95, 39.33, 39.70)):
        c, h = t.cuadro(segundo), hojas[f"Hoja {k}"]
        animar(h, "rotation_euler", (c, 0), (c + 13, -2.75), indice=0)
        animar(h, "location", (c + 5, h.location.z), (c + 17, .75), indice=2)
        for o in (h, *h.children):
            animar(o, "hide_render", (c, False), (c + 17, True), interpolacion="CONSTANT")
    a, b = t.cuadro(42.9), t.cuadro(44.7)
    for o in col.all_objects:
        if o.type == "LIGHT":
            animar(o.data, "energy", (a, o.data.energy), (b, 0))
    t.plano((-.16, -1.20, .02), (-.04, -1.02, .06), (0, 0, .03), (0, 0, .07), 60, 4, pulso=.7)


# ---------------------------------------------------------------- celda

def toma_07(t):
    """«Estuvo preso hasta 1995, cuando lo liberaron por falta de pruebas.»"""
    t.escenario("celda")
    raiz, rig = t.personaje("joven", "Joven", (0, -.34, 0))
    sentar(raiz, rig, altura=.40, inclinacion=6)
    pose(rig, "columna1", (1, (13, 0, 0)))
    pose(rig, "pecho", (1, (8, 0, 0)))
    respirar(rig, t.fin, (10, 0, 0), 1.4, 100)
    apoyar_mano(rig, ".L", 1, (.105, -.075, .640), (-.62, -1, -.45), .9)
    apoyar_mano(rig, ".R", 1, (-.105, -.075, .640), (.62, -1, -.45), .9)
    corte, sale = t.cuadro(35.3), t.cuadro(36.1)
    pose(rig, "cuello", (1, (8, 0, 0)), (sale, (8, 0, 0)), (sale + 26, (-4, -6, 0)))
    pose(rig, "cabeza", (1, (12, 0, 2)), (corte, (13, 2, 2)), (sale, (13, 2, 2)), (sale + 30, (-9, -17, 0)), (t.fin, (-10, -19, 0)))
    for c, x, z in ((1, 0, -.15), (sale - 6, 0, -.15), (sale + 10, -.06, .02), (t.fin, -.06, .03)):
        marcar_hueso(rig, "mirada", c, mundo=(x, 0, z))
    transicion(raiz, "tristeza", 1, 2, .50)
    transicion(raiz, "preocupacion", sale, sale + 40, .40)
    _parpadeos(rig, 40, 96, sale + 4, sale + 48)
    t.plano((.55, -3.35, 1.42), (.34, -2.95, 1.36), (0, -.05, .98), lente=33, enfoque=5.6, b=corte - 1)
    t.plano((.42, -1.52, 1.05), (.32, -1.32, 1.06), (-.02, -.14, 1.05), (-.02, -.12, 1.11), 52, 2.8, a=corte)


# ---------------------------------------------------------------- la verdad

def toma_09(t):
    """«Claudia Díaz estaba viva.»: abre la puerta y sale a la luz."""
    col = t.escenario("casa_frente")
    raiz, rig = t.personaje("claudia_adulta", "ClaudiaAdulta", (.02, .66, .07), 0, .95)
    hoja = next(o for o in col.all_objects if o.name.startswith("Puerta casa"))
    animar(hoja, "rotation_euler", (1, .06), (6, .10), (34, 1.75), indice=2)
    animar(raiz, "location", (16, .66), (62, .12), indice=1)
    # el paso apenas se nota: sube, baja y se inclina
    for c, z in ((16, 0), (27, -.014), (38, 0), (50, -.014), (62, 0)):
        marcar_hueso(rig, "pelvis", c, mundo=(0, 0, z), giro=(0, 0, 0))
    pose(rig, "columna1", (16, (0, 0, 0)), (27, (3, 0, 1.2)), (50, (3, 0, -1.2)), (64, (0, 0, 0)))
    pose(rig, "cabeza", (1, (12, 0, 0)), (26, (12, 0, 0)), (58, (-2, 9, 0)), (t.fin, (-3, 12, 0)))
    for s, m in ((".L", 1), (".R", -1)):
        pose(rig, "brazo" + s, (1, (4, 0, 0)), (27, (4 + 6 * m, 0, 0)), (50, (4 - 6 * m, 0, 0)), (66, (3, 0, 0)))
        pose(rig, "antebrazo" + s, (1, (14, 0, 0)))
        cerrar_dedos(rig, s, 1, (12, 18, 10))
    transicion(raiz, "preocupacion", 1, 2, .25)
    transicion(raiz, "neutral", 40, 70)
    _parpadeos(rig, 34, 42, 72)
    t.plano((.42, -2.75, 1.50), (.20, -1.32, 1.56), (0, .2, 1.36), (.01, .12, 1.53), 50, 4)


def toma_10(t):
    """«Se había ido de su casa por violencia familiar y vivía en San Juan, con su propia familia.»"""
    col = t.escenario("casa_frente")
    for i, o in enumerate(sorted((o for o in col.all_objects if o.name.startswith("Ropa tendida")), key=lambda o: o.name)):
        m = o.modifiers.new("Viento", "WAVE")
        m.use_x, m.use_y, m.use_normal, m.height, m.width, m.narrowness, m.speed = False, True, False, .030, .55, 2.2, .010
        m.time_offset = -200 - 23 * i
        g = o.vertex_groups.new(name="Suelto")
        techo = max(v.co.z for v in o.data.vertices)
        for v in o.data.vertices:
            g.add([v.index], min(1, (techo - v.co.z) * 3), "REPLACE")
        m.vertex_group = g.name
    corte = t.cuadro(51.65)
    t.plano((-5.6, -7.6, 1.35), (-5.1, -7.5, 1.35), (-3.3, 0, 1.95), (-2.9, 0, 1.90), 34, b=corte - 1, pulso=.5)
    t.plano((-4.3, -4.3, 1.15), (-3.9, -4.1, 1.20), (-3.45, -1.4, 1.52), (-3.15, -1.4, 1.52), 44, 4, a=corte, pulso=.6)


COCINA = dict(desde=(.62, -1.95, 1.38), hasta=(.50, -1.68, 1.34), mira_desde=(-.06, .15, 1.05), mira_hasta=(-.06, .15, 1.06))


def toma_11(t):
    """«Nelson nunca recibió una reparación a la altura de lo que sufrió.»"""
    t.escenario("cocina")
    raiz, rig = t.personaje("mayor", "Mayor")
    sentar(raiz, rig)
    apoyar_mano(rig, ".L", 1, (.150, .035, .800), (-.55, -1, -.02))
    apoyar_mano(rig, ".R", 1, (-.120, .045, .803), (.62, -1, -.02))
    pose(rig, "columna1", (1, (8, 0, 0)))
    pose(rig, "pecho", (1, (6, 0, 0)))
    respirar(rig, t.fin, (6, 0, 0), 1.6, 104)
    pose(rig, "cuello", (1, (7, 0, 0)))
    pose(rig, "cabeza", (1, (8, 4, 1)), (30, (8, 4, 1)), (70, (-3, -20, 0)), (t.fin, (-3, -23, 0)))
    for c, x, z in ((1, 0, -.12), (30, 0, -.12), (54, -.05, .01), (t.fin, -.05, .01)):
        marcar_hueso(rig, "mirada", c, mundo=(x, 0, z))
    transicion(raiz, "tristeza", 1, 2, .45)
    _parpadeos(rig, 32, 78, 100)
    t.plano(**COCINA, lente=42, enfoque=4)


def toma_12(t):
    """«Murió en 2025.»: el mismo cuadro, con la silla vacía."""
    t.escenario("cocina")
    c = COCINA
    t.plano(c["hasta"], (.46, -1.58, 1.33), c["mira_hasta"], (-.06, .15, 1.04), 42, 4)


# número: (segundo inicial, segundo final, función)
TOMAS = {1: (0, 4.8, toma_01), 2: (4.8, 8.5, toma_02), 3: (8.5, 15.7, toma_03), 4: (15.7, 20.7, toma_04),
         5: (20.7, 27.5, toma_05), 6: (27.5, 31.4, toma_06), 7: (31.4, 38.55, toma_07), 8: (38.55, 45.5, toma_08),
         9: (45.5, 48.3, toma_09), 10: (48.3, 54.9, toma_10), 11: (54.9, 58.7, toma_11), 12: (58.7, 61.1, toma_12),
         13: (61.1, 68.5, toma_13)}
