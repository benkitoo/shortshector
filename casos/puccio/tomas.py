"""Las 19 tomas del corto sobre el clan Puccio.

Cada función arma una toma completa. Los segundos salen de la narración (audio/narracion_reynaldo.mp3).
Es una reconstrucción: personajes ficticios, sin violencia en pantalla.
"""
from pathlib import Path

from mathutils import Vector

from estudio3d.animacion import marcar_hueso, parpadear, transicion
from estudio3d.efectos import aplicar
from estudio3d.escena import luz
from estudio3d.escenarios.casa_y_club import GANCHOS, SUBSUELO, camiseta_colgada, pelota
from estudio3d.escenarios.comunes import foco
from estudio3d.escenarios.piezas import Pieza, foto
from estudio3d.materiales import ruidoso
from estudio3d.poses import apoyar_mano, pose, respirar, sentar
from estudio3d.tomas import animar

FOTOS = Path(__file__).resolve().parent / "fotos"
S = SUBSUELO


def _lugar(t, nombre):
    col = t.escenario(nombre)
    t.escena.eevee.shadow_pool_size = "512"
    return col


def _suave(camara):
    """La cámara arranca y frena de a poco, para los recorridos largos."""
    for bloque in (camara, camara.data):
        for f in bloque.animation_data.action.fcurves if bloque.animation_data else ():
            for k in f.keyframe_points:
                k.interpolation, k.easing = "SINE", "EASE_IN_OUT"
    return camara


def _vivo(t, rig, *cabeza, desfase=0, base=(3, 0, 0)):
    """Respiración, parpadeos y giros de cabeza [(cuadro, (x, y, z)), ...]."""
    respirar(rig, t.fin, base, 1.3, 94 + desfase % 13)
    if cabeza:
        pose(rig, "cabeza", *cabeza)
    for c in range(18 + desfase, t.fin - 4, 79 + desfase % 17):
        parpadear(rig, c)


def _familia(t, cautiva=True):
    """Los tres a la mesa, y abajo la mujer secuestrada."""
    padre, madre, hijo = t.ubicar("padre", "cabecera"), t.ubicar("madre", "derecha"), t.ubicar("alejandro", "izquierda")
    _vivo(t, padre[1], (1, (5, -8, 0)), (50, (3, -14, 0)), (t.fin, (4, 10, 0)))
    _vivo(t, madre[1], (1, (4, 6, 0)), (60, (3, 16, 0)), (t.fin, (5, 14, 0)), desfase=23)
    _vivo(t, hijo[1], (1, (7, -4, 0)), (44, (3, -12, 0)), (t.fin, (4, -15, 0)), desfase=41)
    if cautiva:
        raiz, rig = t.ubicar("cautiva", "sotano")
        _vivo(t, rig, (1, (18, 4, 2)), (t.fin, (22, 2, 2)), desfase=9, base=(9, 0, 0))
        pose(rig, "cuello", (1, (10, 0, 0)))
        transicion(raiz, "tristeza", 1, 2, .5)
        _relleno(t, (.55, -1.7, S + .95), (-.62, .7, S + 1.0))


def _relleno(t, desde, hacia, fuerza=22, tono=(.62, .76, 1)):
    """Luz suave para que se lean las caras que el foco de arriba deja en sombra."""
    luz("Relleno cara", desde, hacia, fuerza, .7, tono, t.col)


# ---------------------------------------------------------------- la casa

ARRIBA, ABAJO = ((0, -4.7, 1.30), (0, .1, 1.24)), ((0, -4.6, S + 1.30), (-.25, .5, S + .92))


def toma_01(t):
    """«La familia de tu amigo tiene a una persona secuestrada en el sótano de su casa.»: baja del comedor al sótano."""
    _lugar(t, "casa_corte_noche")
    _familia(t)
    _suave(t.plano(ARRIBA[0], ABAJO[0], ARRIBA[1], ABAJO[1], 40, pulso=.4))


def toma_02(t):
    """«Y lo más perturbador: nadie sospechaba nada.»: desde la calle, la luz de la ventanita."""
    _lugar(t, "chalet_noche")
    _suave(t.plano((.5, -5.6, 1.6), (1.30, -.10, .80), (.3, 3, 2.2), (1.72, 3, .42), 34, pulso=.5))


def toma_03(t):
    """«San Isidro, 1982.»"""
    _lugar(t, "chalet_dia")
    t.plano((-1.5, -7.2, 1.35), (-.7, -6.7, 1.45), (-.3, 3, 2.7), (-.1, 3, 2.5), 32, pulso=.5)


def toma_04(t):
    """«Los Puccio parecían una familia normal.»: a la mesa, de día."""
    _lugar(t, "casa_corte_dia")
    _familia(t, cautiva=False)
    t.plano((.42, -3.0, 1.45), (.25, -2.65, 1.40), (0, .1, 1.04), lente=33, pulso=.6)


def toma_05(t):
    """«Respetados, conocidos…»: los tres posan en la vereda."""
    _lugar(t, "chalet_dia")
    for i, (archivo, x, y, giro) in enumerate((("madre", -.68, 1.75, 7), ("padre", 0, 1.95, 0), ("alejandro", .70, 1.75, -7))):
        t.ficha["marcas"]["foto"] = dict(lugar=(x, y, 0), giro=giro, pose="parado")
        _, rig = t.ubicar(archivo, "foto")
        _vivo(t, rig, (1, (2, (-9, 6, 12)[i], 0)), (26 + 5 * i, (0, 0, 0)), (t.fin, (0, (2, -2, -3)[i], 0)), desfase=i * 7)
    t.plano((.22, -2.75, 1.42), (.10, -2.40, 1.42), (.02, 1.9, 1.20), lente=35, enfoque=5.6, pulso=.6)


def _pelota(t, lugar, giro):
    o = pelota("Pelota", t.col)
    o.location, o.rotation_euler = lugar, (.25, 0, giro)


def toma_06(t):
    """«Y con un hijo, Alejandro, que había llegado a jugar en Los Pumas.»"""
    _lugar(t, "cancha_rugby_atardecer")
    raiz, rig = t.ubicar("alejandro_rugby", "centro")
    a = t.cuadro(19.0)
    _vivo(t, rig, (1, (13, -6, 0)), (a, (13, -6, 0)), (a + 26, (-3, 3, 0)), (t.fin, (-4, 5, 0)), desfase=11)
    _pelota(t, (.44, -.22, .10), .5)
    c = t.plano((.75, -3.3, .75), (.42, -2.25, 1.38), (.08, 0, 1.0), (.02, 0, 1.40), 44, 4, pulso=.6)
    t._al_inicio(c, 1)
    t.luz_de_cara(rig, 3.2)


# ---------------------------------------------------------------- el secreto

def toma_07(t):
    """«El padre dirigía una banda de secuestradores.»: solo en la mesa, con dos hombres atrás, sin cara."""
    _lugar(t, "casa_corte_noche")
    for o in t.objetos_del_escenario:
        if o.name.startswith(("Platos", "Vasos", "Silla 1", "Silla 2")):
            o.hide_render = True
        if o.name.startswith("Relleno comedor"):
            o.data.energy *= .45
    for i, (x, y, tono) in enumerate(((-.66, 1.10, (.045, .050, .060)), (.62, .98, (.085, .055, .032)))):
        t.ficha["marcas"]["atras"] = dict(lugar=(x, y, .016), giro=0, pose="parado")
        raiz, rig = t.ubicar("hombre_base", "atras")
        respirar(rig, t.fin, (2, 0, 0), 1.2, 90 + 9 * i)
        for o in list(raiz.children):
            for ranura in o.material_slots:
                if ranura.material and ranura.material.name.startswith("Ropa Campera"):
                    ranura.material.node_tree.nodes["COLOR"].outputs[0].default_value = (*tono, 1)
    papel = ruidoso("Papel mesa", (.50, .46, .36), .10, 9, .9, .08)
    for i, (x, y, g) in enumerate(((0, -.10, 4), (-.27, -.20, -14), (.26, -.18, 19))):
        Pieza((x, y, .7412 + .0008 * i), g).caja((0, 0, 0), (.21, .29, .0008)).crear(f"Papel {i}", papel, t.col)
    raiz, rig = t.ubicar("padre", "cabecera")
    a = t.cuadro(23.7)
    _vivo(t, rig, (1, (17, 3, 0)), (a, (17, 3, 0)), (a + 24, (1, -3, 0)), (t.fin, (-1, -4, 0)), desfase=17, base=(5, 0, 0))
    for c, z in ((1, -.14), (a - 5, -.14), (a + 4, 0), (t.fin, 0)):
        marcar_hueso(rig, "mirada", c, mundo=(0, 0, z))
    transicion(raiz, "enojo", a, a + 30, .22)
    _relleno(t, (.75, -1.5, 1.25), (0, .5, 1.15), 5, (1, .86, .70))
    t.plano((.30, -1.75, 1.10), (.16, -1.32, 1.13), (0, .5, 1.10), (0, .5, 1.17), 42, 4, pulso=.6)


def toma_08(t):
    """«Y escondían a las víctimas ahí mismo, en su casa.»: del ropero que tapa la entrada a la cama vacía."""
    _lugar(t, "casa_corte_noche")
    foco("Luz del ropero", (-.6, -1.5, S + 2.0), (2.0, .55, S + .9), 150, 62, (.62, .76, 1), t.col, .8, .10)
    _suave(t.plano((.10, -1.75, S + 1.42), (.25, -1.60, S + 1.28), (2.0, .55, S + 1.0), (-.75, 1.2, S + .62), 30, pulso=.5))


def toma_09(t):
    """«Mientras, arriba, la vida seguía como si nada.»: el recorrido inverso, de día."""
    _lugar(t, "casa_corte_dia")
    _familia(t)
    _suave(t.plano(ABAJO[0], ARRIBA[0], ABAJO[1], ARRIBA[1], 40, pulso=.4))


# ---------------------------------------------------------------- el club

def toma_10(t):
    """«Dos de esas víctimas jugaban al rugby, y conocían a Alejandro.»"""
    _lugar(t, "vestuario_dia")
    corte = t.cuadro(38.95)
    (_, uno), (_, dos), (raiz, el) = t.ubicar("rugbier_uno", "banco_izquierda"), t.ubicar("rugbier_dos", "banco"), t.ubicar("alejandro_rugby", "banco_derecha")
    _vivo(t, uno, (1, (6, 4, 0)), (30, (6, 4, 0)), (58, (1, 20, 0)), (t.fin, (2, 17, 0)), desfase=5)
    _vivo(t, dos, (1, (3, -20, 0)), (80, (3, -17, 0)), (106, (2, 6, 0)), (t.fin, (3, 10, 0)), desfase=31)
    _vivo(t, el, (1, (6, -14, 0)), (corte + 8, (5, -16, 0)), (corte + 32, (0, 2, 0)), (t.fin, (0, 3, 0)), desfase=20)
    t.plano((.10, -1.55, 1.34), (-.10, -1.25, 1.30), (-.36, 1.1, 1.05), (-.36, 1.1, 1.10), 36, 5.6, b=corte - 1, pulso=.6)
    t.plano((1.02, -.52, 1.27), (.95, -.36, 1.27), (.74, 1.1, 1.17), (.74, 1.1, 1.20), 52, 3.2, a=corte, pulso=.6)


def toma_11(t):
    """«Compartían el mismo ambiente, los mismos partidos.»"""
    _lugar(t, "cancha_rugby_dia")
    for archivo, marca, i in (("rugbier_uno", "izquierda", 0), ("alejandro_rugby", "centro", 1), ("rugbier_dos", "derecha", 2)):
        _, rig = t.ubicar(archivo, marca)
        _vivo(t, rig, (1, (2, (18, -16, -14)[i], 0)), (38 + 9 * i, (2, (15, -13, -18)[i], 0)), (70 + 6 * i, (0, (4, 12, -5)[i], 0)), (t.fin, (0, (3, 10, -4)[i], 0)), desfase=i * 13)
    _pelota(t, (.34, -.62, .10), -.4)
    t.plano((-1.2, -4.1, 1.0), (-.55, -3.9, 1.15), (0, .2, 1.05), (0, .2, 1.12), 36, pulso=.6)


BANCO = dict(desde=(.35, -1.75, 1.36), hasta=(.18, -1.45, 1.33), mira_desde=(-.50, 1.15, 1.10), mira_hasta=(-.50, 1.15, 1.13))


def _alejandro_en_el_banco(t, *cabeza):
    raiz, rig = t.ubicar("alejandro_rugby", "banco")
    _vivo(t, rig, *cabeza, desfase=26)
    return raiz, rig


def toma_12(t):
    """«¿Cómo podés cruzarte con alguien en una cancha…»: los dos, uno al lado del otro."""
    _lugar(t, "vestuario_dia")
    _, uno = t.ubicar("rugbier_uno", "banco_izquierda")
    _vivo(t, uno, (1, (2, 14, 0)), (t.fin, (3, 18, 0)), desfase=8)
    _alejandro_en_el_banco(t, (1, (2, -14, 0)), (t.fin, (3, -10, 0)))
    t.plano(**BANCO, lente=31, enfoque=5.6, pulso=.5)


def toma_13(t):
    """«…y después tenerlo secuestrado en tu propia casa?»: el mismo cuadro, y su lugar vacío."""
    _lugar(t, "vestuario_noche")
    camiseta_colgada("Camiseta vacia", t.col, (GANCHOS[0], 1.60, 1.79), (.030, .12, .060), (.50, .49, .44))
    foco("Luz de la camiseta", (-.75, .10, 2.35), (GANCHOS[0], 1.60, 1.45), 26, 42, (1, .88, .70), t.col, .8, .06)
    raiz, rig = _alejandro_en_el_banco(t, (1, (3, -10, 0)), (30, (6, -20, 0)), (66, (6, -20, 0)), (100, (15, 2, 0)), (t.fin, (16, 2, 0)))
    transicion(raiz, "preocupacion", 24, 70, .3)
    b = BANCO
    t.plano(b["hasta"], (.02, -1.26, 1.32), b["mira_hasta"], (-.52, 1.15, 1.18), 31, 5.6, pulso=.5)


# ---------------------------------------------------------------- la caída

def toma_14(t):
    """«En agosto de 1985, la policía entró.»"""
    _lugar(t, "chalet_noche")
    t._al_inicio(t.plano((2.3, -8.2, 1.25), (1.5, -7.5, 1.35), (-1.35, 1.6, 1.75), (-1.55, 1.6, 1.65), 30, pulso=1.0), 1)
    aplicar(t, "patrullero")


def toma_15(t):
    """«En el sótano encontró a una mujer, viva, después de treinta y dos días.»: entra luz y levanta la vista."""
    _lugar(t, "casa_corte_noche")
    raiz, rig = t.ubicar("cautiva", "sotano")
    entra, corte = t.cuadro(55.6), t.cuadro(57.25)
    _vivo(t, rig, (1, (20, 2, 2)), (entra + 8, (20, 2, 2)), (entra + 34, (0, 24, 0)), (corte + 60, (-3, 27, 0)), (t.fin, (-3, 24, 0)), desfase=33, base=(8, 0, 0))
    pose(rig, "cuello", (1, (10, 0, 0)), (entra + 6, (10, 0, 0)), (entra + 32, (0, 10, 0)))
    for c, x, z in ((1, 0, -.14), (entra + 4, 0, -.14), (entra + 14, -.04, .01), (t.fin, -.04, .015)):
        marcar_hueso(rig, "mirada", c, mundo=(x, 0, z))
    transicion(raiz, "tristeza", 1, 2, .55)
    transicion(raiz, "sorpresa", entra + 10, entra + 34, .26)
    transicion(raiz, "tristeza", corte + 34, corte + 84, .30)
    cara = Vector((-.60, .72, S + 1.10))
    haz = foco("Luz de la entrada", (1.75, -1.05, S + 1.55), cara, 260, 44, (.86, .93, 1), t.col, .5, .05)
    animar(haz.data, "energy", (1, 0), (entra, 0), (entra + 16, 260), (entra + 30, 210), (t.fin, 230))
    t.plano((.55, -2.25, S + 1.45), (.42, -1.95, S + 1.38), (-.45, .9, S + .86), lente=32, b=corte - 1, pulso=.6)
    t.plano((.42, -.82, S + 1.20), (.30, -.66, S + 1.20), (-.58, .75, S + 1.07), (-.58, .75, S + 1.10), 48, 3.2, a=corte, pulso=.6)


def toma_16(t):
    """«Otras tres víctimas no habían sobrevivido.»: tres siluetas en el expediente."""
    _lugar(t, "expediente")
    for i, (x, y, g) in enumerate(((-.105, .135, 6), (.075, .035, -4), (-.075, -.115, 3))):
        foto(f"Foto {i}", FOTOS / f"victima_{i + 1}.jpg", (x, y, .0135 + .0012 * i), .130, .160, t.col, g)
    t.plano((.05, -.42, .74), (.02, -.30, .66), (-.01, .03, 0), (-.01, .02, 0), 46, 5.6, pulso=.6)


def toma_17(t):
    """«En el club, sus compañeros no podían creer que Alejandro fuera parte de eso.»"""
    _lugar(t, "vestuario_dia")
    raiz, rig = t.ubicar("companero", "banco")
    a = t.cuadro(64.7)
    _vivo(t, rig, (1, (2, 14, 0)), (20, (2, 14, 0)), (46, (3, -4, 0)), (a, (3, -4, 0)), (a + 30, (17, 0, 1)), (t.fin, (18, 1, 1)), desfase=12, base=(5, 0, 0))
    transicion(raiz, "preocupacion", 1, 26, .5)
    transicion(raiz, "tristeza", a, a + 36, .45)
    t.plano((.55, -1.15, 1.32), (.36, -.72, 1.27), (.06, 1.1, 1.08), (.03, 1.1, 1.13), 44, 4, pulso=.6)


def toma_18(t):
    """«Años después, la Justicia lo condenó a prisión perpetua.»"""
    _lugar(t, "celda")
    raiz, rig = t.personaje("alejandro", "Alejandro", (0, -.34, 0))
    sentar(raiz, rig, altura=.40, inclinacion=6)
    pose(rig, "columna1", (1, (13, 0, 0)))
    pose(rig, "pecho", (1, (8, 0, 0)))
    for lado, m in ((".L", 1), (".R", -1)):
        apoyar_mano(rig, lado, 1, (m * .105, -.075, .640), (-m * .62, -1, -.45), .9)
    pose(rig, "cuello", (1, (4, 0, 0)))
    _vivo(t, rig, (1, (-6, 10, 1)), (24, (-6, 10, 1)), (62, (5, 1, 2)), (t.fin, (7, 0, 2)), desfase=15, base=(10, 0, 0))
    transicion(raiz, "tristeza", 1, 2, .4)
    t.plano((-.318, -2.75, 1.36), (-.26, -2.25, 1.30), (0, -.05, .98), (0, -.05, 1.02), 36, 5.6, pulso=.6)


def toma_19(t):
    """«Así cayó el clan Puccio…»: la mesa vacía; se aleja, y se apagan el comedor y el sótano."""
    col = _lugar(t, "casa_corte_noche")
    for grupo, segundo in ((("Luz foco", "Relleno comedor"), 76.9), (("Luz sotano", "Relleno sotano"), 78.95)):
        c = t.cuadro(segundo)
        for o in col.all_objects:
            if o.type == "LIGHT" and o.name.startswith(grupo):
                animar(o.data, "energy", (1, o.data.energy), (c, o.data.energy), (c + 1, o.data.energy * (.10 if "Relleno" in o.name else 0)), interpolacion="CONSTANT")
        brillo = "Foco sotano" if "Luz sotano" in grupo else "Foco"
        o = next(o for o in col.all_objects if o.name.split(".")[0] == brillo and o.type == "MESH")
        fuerza = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        animar(fuerza, "default_value", (1, 16), (c, 16), (c + 1, .2), (c + 12, 0), interpolacion="CONSTANT")
    _suave(t.plano((0, -3.1, 1.30), (0, -7.4, -.10), (0, .1, 1.00), (0, 0, -.12), 38, b=t.cuadro(77.6), pulso=.4))


# número: (segundo inicial, segundo final, función)
TOMAS = {1: (0, 6.0, toma_01), 2: (6.0, 10.05, toma_02), 3: (10.05, 13.3, toma_03), 4: (13.3, 15.95, toma_04),
         5: (15.95, 18.2, toma_05), 6: (18.2, 21.75, toma_06), 7: (21.75, 26.7, toma_07), 8: (26.7, 30.1, toma_08),
         9: (30.1, 33.7, toma_09), 10: (33.7, 40.75, toma_10), 11: (40.75, 44.15, toma_11), 12: (44.15, 47.1, toma_12),
         13: (47.1, 51.0, toma_13), 14: (51.0, 54.9, toma_14), 15: (54.9, 60.1, toma_15), 16: (60.1, 63.05, toma_16),
         17: (63.05, 67.9, toma_17), 18: (67.9, 71.55, toma_18), 19: (71.55, 81.5, toma_19)}
