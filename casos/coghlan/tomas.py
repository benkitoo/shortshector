"""Las 16 tomas del corto sobre el caso Diego Fernández Lima.

Los segundos salen de la narración (audio/narracion_reynaldo.mp3). Es una reconstrucción: personajes ficticios,
sin restos ni violencia en pantalla. Ningún personaje representa a Cristian Graf ni a su familia.
"""
import math

import bpy
from mathutils import Matrix, Vector

from estudio3d.animacion import marcar_hueso, parpadear
from estudio3d.efectos import desmoronar
from estudio3d.escenarios.piezas import Pieza, texto
from estudio3d.materiales import liso, tela
from estudio3d.poses import pose, respirar
from estudio3d.tomas import animar


def _luces(t, *nombres):
    return [o.data for o in t.objetos_del_escenario if o.type == "LIGHT" and o.name.startswith(nombres)]


def _quitar(t, *nombres):
    for o in t.objetos_del_escenario:
        if o.name.startswith(nombres):
            o.hide_render = True


def _sombras(t):
    t.escena.eevee.shadow_pool_size = "512"


# ---------------------------------------------------------------- 1984

PARADA = dict(desde=(1.35, -5.3, 1.30), hasta=(1.15, -4.7, 1.30), mira=(.50, .1, 1.28))


def toma_01(t):
    """«En 1984 desapareció…»: Diego espera el colectivo y mira hacia la avenida."""
    t.escenario("parada_colectivo_dia")
    _sombras(t)
    raiz, rig = t.ubicar("diego", "parado")
    t.plano(PARADA["desde"], PARADA["hasta"], PARADA["mira"], lente=38, pulso=.6)
    respirar(rig, t.fin + 40, (2, 0, 0), 1.3, 98)
    pose(rig, "cuello", (1, (2, 6, 0)), (20, (2, 6, 0)), (52, (0, -12, 0)))
    pose(rig, "cabeza", (1, (5, 10, 0)), (22, (5, 10, 0)), (56, (0, -26, 0)), (t.fin + 30, (0, -29, 1)))
    parpadear(rig, 26)


def toma_02(t):
    """«…un chico de 16 años.»: el mismo lugar, de noche y vacío."""
    t.escenario("parada_colectivo_noche")
    _sombras(t)
    d, h = Vector(PARADA["desde"]), Vector(PARADA["hasta"])
    t.plano(h, h + (h - d) * .6, PARADA["mira"], lente=38, pulso=.6)


JARDIN = dict(desde=(-.85, -3.0, .24), hasta=(-.45, -1.75, .30), mira_desde=(.15, 2.2, .72), mira_hasta=(.30, 2.2, .62))


def toma_03(t):
    """«Estaba enterrado en el jardín…»: a ras del pasto, hacia la medianera."""
    t.escenario("jardin_medianera_noche")
    _sombras(t)
    t.plano(**JARDIN, lente=32, pulso=.6)


def toma_04(t):
    """«Se llamaba Diego Fernández Lima.»: en su banco del aula, levanta la vista."""
    t.escenario("aula_dia")
    _sombras(t)
    t.ficha["marcas"]["banco"] = dict(lugar=(0, 1.13, 0), giro=180, pose="mesa", asiento=.415, mesa=.716)
    raiz, rig = t.ubicar("diego", "banco")
    respirar(rig, t.fin, (4, 0, 0), 1.3, 98)
    pose(rig, "cuello", (1, (8, 0, 0)), (16, (8, 0, 0)), (46, (0, 2, 0)))
    pose(rig, "cabeza", (1, (15, 3, 0)), (18, (15, 3, 0)), (50, (-1, 5, 0)), (t.fin, (-2, 7, 1)))
    for c, z in ((1, -.12), (14, -.12), (24, 0), (t.fin, 0)):
        marcar_hueso(rig, "mirada", c, mundo=(0, 0, z))
    for c in (22, 74):
        parpadear(rig, c)
    cuaderno = Pieza((.02, 1.27, .715), 3).caja((0, 0, .006), (.30, .21, .012))
    cuaderno.crear("Cuaderno", liso("Hoja cuaderno", (.55, .53, .46), .9), t.col, .002)
    t.plano((-.42, 2.98, 1.30), (-.34, 2.72, 1.28), (0, 1.0, 1.12), (0, 1.0, 1.15), 50, 3.2, pulso=.6)
    t._al_inicio(t.escena.camera, 1)
    t.luz_de_cara(rig, 3.2)


def toma_05(t):
    """«La policía lo tomó como una fuga de hogar.»: la denuncia, en la máquina de escribir."""
    t.escenario("oficina_policial_noche")
    _sombras(t)
    _quitar(t, "Hoja en la maquina")
    base = bpy.data.objects.new("Hoja denuncia", None)
    t.col.objects.link(base)
    papel, tinta = liso("Papel denuncia", (.60, .57, .49), .9), liso("Tinta", (.035, .035, .045), .8)
    partes = [Pieza().caja((0, 0, 0), (.21, .003, .24)).crear("Papel denuncia", papel, t.col)]
    renglones = Pieza()
    for k, largo in enumerate((.150, .162, .120)):
        renglones.caja((-.080 + largo / 2, -.0020, .046 - k * .014), (largo, .0006, .0028))
    partes.append(renglones.crear("Renglones", tinta, t.col))
    partes.append(texto("Denuncia", "DENUNCIA", (0, -.0022, .092), .021, tinta, t.col, .0003))
    partes.append(texto("Motivo", "Fuga de hogar", (0, -.0022, -.018), .027, tinta, t.col, .0003))
    for o in partes:
        o.parent = base
    # la hoja sale del rodillo, apenas inclinada hacia atrás
    g = math.radians(-12)
    x, y, z = 0, .118, .262
    base.location = (.44 + x * math.cos(g) - y * math.sin(g), -.36 + x * math.sin(g) + y * math.cos(g), .74 + z)
    base.rotation_euler = (math.radians(-10), 0, g)
    t.plano((.20, -1.02, 1.17), (.27, -.86, 1.12), (.46, -.25, .945), (.462, -.25, .985), 46, 5.6, pulso=.5)


def toma_06(t):
    """«Su familia lo buscó más de 40 años.»: el teléfono que no suena, mientras pasan los días."""
    t.escenario("living_dia")
    _sombras(t)
    _quitar(t, "Sillon")                         # el brazo asomaba abajo a la derecha
    fin = t.fin
    # tres días y tres noches: la ventana se apaga y se enciende el velador
    ritmo = [(1, 1), (12, 1), (22, 0), (32, 0), (42, 1), (50, 1), (60, 0), (fin, 0)]
    for d in _luces(t, "Luz por la ventana", "Ventana suave", "Rebote"):
        e = d.energy
        animar(d, "energy", *[(c, e * (.05 + .95 * f)) for c, f in ritmo])
    for d in _luces(t, "Luz velador"):
        animar(d, "energy", *[(c, .2 + 6 * (1 - f)) for c, f in ritmo])
    pantalla = next(o for o in t.objetos_del_escenario if o.name.startswith("Velador pantalla"))
    brillo = next(n for n in pantalla.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    animar(brillo, "default_value", *[(c, .10 + 1.0 * (1 - f)) for c, f in ritmo])
    horquilla = Pieza()                          # el tubo se apoya en la horquilla
    for x in (-1.605, -1.495):
        horquilla.caja((x, 1.48, .738), (.022, .050, .030))
    horquilla.crear("Horquilla", liso("Baquelita horquilla", (.030, .028, .026), .3), t.col, .003)
    t.plano((-.72, .18, 1.10), (-.95, .52, 1.00), (-1.52, 1.48, .80), (-1.55, 1.48, .76), 46, 4, pulso=.4)


# ---------------------------------------------------------------- 2025

def toma_07(t):
    """«En mayo de 2025, unos albañiles trabajaban en una casa de Coghlan…»: de espaldas, frente a la medianera."""
    t.escenario("obra_medianera")
    _sombras(t)
    raiz, rig = t.ubicar("albanil", "frente_al_muro")
    _casco(t, rig)
    respirar(rig, t.fin, (3, 0, 0), 1.5, 90)
    pose(rig, "columna1", (1, (2, 0, 1.2)), (70, (3, 3, 1.2)), (t.fin, (4, 6, 0)))
    pose(rig, "cuello", (1, (3, 8, 0)), (50, (3, 8, 0)), (88, (8, -8, 0)))
    pose(rig, "cabeza", (1, (2, 14, 0)), (52, (2, 14, 0)), (94, (9, -20, 0)), (t.fin, (11, -22, 0)))
    t.plano((-1.25, -3.35, 1.62), (-.95, -2.55, 1.60), (.20, 1.4, 1.12), (.38, 1.5, 1.05), 36, pulso=.8)


def _casco(t, rig):
    """Casco de obra pegado a la cabeza."""
    h = rig.pose.bones["cabeza"]
    bpy.context.view_layer.update()
    malla = [o for o in rig.parent.children if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    grafo = bpy.context.evaluated_depsgraph_get()
    puntos = []
    for o in malla:
        e = o.evaluated_get(grafo)
        puntos += [e.matrix_world @ v.co for v in e.data.vertices]
    alto = max(p.z for p in puntos)
    copa = [p for p in puntos if p.z > alto - .11]
    cx, cy = [(min(p[i] for p in copa) + max(p[i] for p in copa)) / 2 for i in (0, 1)]
    r = max(math.hypot(p.x - cx, p.y - cy) for p in copa) + .012
    base = alto - .135
    perfil = [(r * 1.12, -.006), (r * 1.12, .004), (r * 1.01, .010), (r * 1.0, .07), (r * .90, .112), (r * .66, .145), (r * .34, .162), (0, .167)]
    p = Pieza().torno((cx, cy, base), perfil, 48)
    p.caja((cx, cy, base + .160), (.045, r * 1.15, .022))
    o = p.crear("Casco", liso("Plastico casco", (.62, .40, .035), .38), t.col, .004)
    # calzado hacia la nuca: al bajar la cabeza no se ve el interior desde atrás
    centro = Matrix.Translation((cx, cy, base + .07))
    mundo = centro @ Matrix.Rotation(math.radians(9), 4, "X") @ centro.inverted() @ o.matrix_world
    o.parent, o.parent_type, o.parent_bone = rig, "BONE", h.name
    o.matrix_world = mundo


def toma_08(t):
    """«…donde había vivido Gustavo Cerati.»: una calle de barrio, inventada."""
    t.escenario("calle_barrio_dia")
    _sombras(t)
    t.plano((-2.6, -3.9, 1.25), (-2.1, -3.7, 1.27), (.1, 4.6, 1.95), (.45, 4.6, 1.95), 34, pulso=.6)


def toma_09(t):
    """«Y aparecieron huesos. Venían del terreno de al lado.»: la tierra cede. No se ve ningún resto."""
    t.escenario("obra_medianera")
    _sombras(t)
    desmoronar(t, 6)
    t.plano((.25, -.95, .92), (.52, -.10, .74), (.92, 1.8, .36), (.95, 1.85, .34), 34, pulso=.9)


def toma_10(t):
    """«Eran de Diego. Los peritos confirmaron…»: lo que estaba con él. Reloj con calculadora y corbata del colegio."""
    t.escenario("laboratorio_dia")
    _sombras(t)
    _quitar(t, "Bolsas de evidencia", "Etiquetas", "Tubos de ensayo")
    z = .888
    blanco = liso("Bandeja", (.105, .135, .150), .7)
    Pieza((.32, -.40, z), 3).caja((0, 0, .004), (.62, .40, .008)).crear("Bandeja", blanco, t.col, .003)
    z += .008
    _reloj(t, (.17, -.42, z), 24)
    _corbata(t, (.44, -.38, z))
    numero, amarillo = liso("Numero", (.03, .03, .03), .6), liso("Cartel evidencia", (.62, .44, .04), .5)
    for n, x, y in (("1", .085, -.285), ("2", .535, -.265)):
        Pieza((x, y, z)).caja((0, 0, .030), (.050, .004, .060), -16).crear(f"Cartel {n}", amarillo, t.col, .001)
        o = texto(f"Numero {n}", n, (x, y - .0042, z + .031), .042, numero, t.col, .0004)
        o.rotation_euler.x -= math.radians(16)
    corte = t.cuadro(32.95)
    t.plano((.02, -.90, 1.30), (.05, -.82, 1.24), (.18, -.40, .90), lente=52, enfoque=7, b=corte - 1, pulso=.4)
    t.plano((.45, -1.18, 1.54), (.40, -1.11, 1.48), (.345, -.38, .90), lente=42, enfoque=8, a=corte, pulso=.4)


def _reloj(t, lugar, giro):
    """Reloj digital con teclado de calculadora, gastado."""
    def pieza():
        return Pieza(lugar, giro)
    pieza().caja((0, 0, .006), (.040, .046, .011)).crear("Reloj caja", liso("Acero viejo", (.17, .155, .13), .5, .8), t.col, .003)
    pieza().caja((0, .0125, .0118), (.031, .014, .0015)).crear("Reloj visor", liso("Visor", (.13, .15, .105), .25), t.col, .0005)
    teclas = pieza()
    for f in range(4):
        for c in range(4):
            teclas.caja((-.0123 + c * .0082, .0010 - f * .0060, .0122), (.0060, .0042, .0020))
    teclas.crear("Reloj teclas", liso("Teclas reloj", (.34, .32, .27), .6), t.col, .0004)
    malla = pieza()
    for s in (-1, 1):
        for k in range(13):
            malla.caja((0, s * (.0265 + k * .0066), .0042 - .0002 * k), (.0195 - .0002 * k, .0054, .0036))
    malla.crear("Reloj malla", liso("Malla reloj", (.12, .105, .085), .55, .7), t.col, .0006)


def _corbata(t, lugar):
    """Corbata de colegio, doblada en dos y con el nudo hecho."""
    from estudio3d.geometria import crear_malla
    x0, y0, z0 = lugar
    centro = [(-.075, .125), (-.060, .070), (-.035, .015), (-.022, -.045), (-.030, -.105), (-.045, -.150)]
    otra = [(-.068, .125), (-.020, .085), (.030, .035), (.060, -.025), (.066, -.080), (.058, -.120)]
    for n, (linea, anchos, alto) in enumerate(((otra, (.012, .013, .016, .019, .022, .002), .003), (centro, (.013, .016, .021, .027, .034, .003), .007))):
        v, c, pasos = [], [], 40
        for k in range(pasos + 1):
            u = k / pasos * (len(linea) - 1)
            i = min(int(u), len(linea) - 2)
            f = u - i
            p, q = Vector(linea[i]), Vector(linea[i + 1])
            m, d = p.lerp(q, f), (q - p).normalized()
            w = anchos[i] + (anchos[i + 1] - anchos[i]) * f
            lado = Vector((-d.y, d.x))
            onda = .0022 * math.sin(k * .55 + n)
            for s in (-1, -.5, 0, .5, 1):
                v.append((x0 + m.x + lado.x * w * s, y0 + m.y + lado.y * w * s, z0 + alto + onda + .0022 * (1 - s * s)))
        for k in range(pasos):
            c += [(k * 5 + i, k * 5 + i + 1, (k + 1) * 5 + i + 1, (k + 1) * 5 + i) for i in range(4)]
        o = crear_malla(f"Corbata {n}", v, c, tela("Corbata", (.055, .060, .090), "algodon", 1.8), t.col)
        o.modifiers.new("Grosor", "SOLIDIFY").thickness = .0022
        rayas, r = [], []
        for k in range(4, pasos - 3, 5):
            b = len(rayas)
            for kk, s in ((k, 0), (k, 4), (k + 1, 4), (k + 1, 0)):
                p = Vector(v[kk * 5 + s])
                rayas.append((p.x, p.y, p.z + .0016))
            m1, m2 = Vector(v[k * 5 + 2]), Vector(v[(k + 1) * 5 + 2])
            rayas += [(m1.x, m1.y, m1.z + .0016), (m2.x, m2.y, m2.z + .0016)]
            r += [(b, b + 4, b + 5, b + 3), (b + 4, b + 1, b + 2, b + 5)]
        crear_malla(f"Rayas {n}", rayas, r, tela("Raya corbata", (.22, .19, .13), "algodon", 1.8), t.col)
    Pieza((x0 - .071, y0 + .120, z0 + .010), 12).caja((0, 0, 0), (.044, .040, .019)).crear("Nudo", tela("Corbata nudo", (.055, .060, .090), "algodon", 1.8), t.col, .007)


# ---------------------------------------------------------------- la causa

def toma_11(t):
    """«Ahí vivía la familia de Cristian Graf, su excompañero.»: dos bancos vacíos, uno al lado del otro."""
    t.escenario("aula_noche")
    _sombras(t)
    t.plano((-1.25, 2.75, 1.42), (-1.05, 2.60, 1.36), (.62, 1.02, .72), (.70, 1.02, .72), 32, pulso=.5)


def toma_12(t):
    """«La Justicia lo investigó por encubrimiento y lo sobreseyó, pero la Cámara anuló esa decisión.»"""
    t.escenario("juzgado_dia")
    _sombras(t)
    corte = t.cuadro(44.45)
    t.camara_lista("general", b=corte - 1, pulso=.5)
    t.plano((1.10, .95, 1.72), (.92, 1.16, 1.62), (.55, 2.0, 1.34), lente=46, enfoque=5.6, a=corte, pulso=.5)


def toma_13(t):
    """«Él dice que no sabía que el cuerpo estaba ahí.»: la cámara sube y muestra los dos terrenos."""
    t.escenario("jardin_medianera_dia")
    _sombras(t)
    t.plano((-.30, -3.6, 1.35), (-.10, -3.0, 4.10), (0, 2.2, 1.20), (0, 3.0, .55), 27, pulso=.4)


def toma_14(t):
    """«La causa sigue abierta y no hay ningún condenado.»"""
    t.escenario("pizarra_investigacion")
    _sombras(t)
    t.plano((.30, -2.75, 1.52), (.08, -1.75, 1.54), (.05, 1.78, 1.50), (0, 1.78, 1.54), 34, pulso=.5)


def toma_15(t):
    """«Diego volvió con su familia.»: flores frescas en el cementerio."""
    t.escenario("cementerio_atardecer")
    _sombras(t)
    grafo = bpy.context.evaluated_depsgraph_get()
    # la primera losa de la izquierda, para apoyar el ramo encima
    x, y = -1.75, .72
    toca, punto, *_ = t.escena.ray_cast(grafo, Vector((x, y, 3)), Vector((0, 0, -1)))
    _ramo(t, punto if toca else Vector((x, y, .14)))
    t.plano((-.55, -1.35, .78), (-.72, -.92, .70), (-1.80, .85, .36), (-1.80, .85, .38), 42, 4, pulso=.5)


def _ramo(t, p):
    import numpy as np
    azar, tallos, copas, centros = np.random.default_rng(5), Pieza(), {0: Pieza(), 1: Pieza()}, Pieza()
    for i in range(15):
        a, ancho = (i / 14 - .5) * 1.5, azar.uniform(-.02, .02)
        largo = .33 + azar.uniform(-.05, .05)
        base = Vector((p.x + .16, p.y - .22, p.z + .015 + .003 * (i % 4)))
        punta = base + Vector((-math.sin(.55 + a * .55) * largo, math.cos(.55 + a * .55) * largo, .030 + .045 * azar.random() + ancho))
        tallos.cano(base, punta, .0028, 6)
        r, c = .038 + .010 * azar.random(), copas[i % 3 == 0]
        for k in range(8):                                 # pétalos
            g = k * math.pi / 4
            d, l = Vector((math.cos(g), math.sin(g), .45)), Vector((-math.sin(g), math.cos(g), 0))
            c._sumar([punta, punta + d * r * .6 - l * r * .33, punta + d * r * 1.1, punta + d * r * .6 + l * r * .33], [(0, 1, 2, 3)])
        centros.torno(punta + Vector((0, 0, .002)), [(.0085, 0), (.007, .006), (0, .008)], 10)
    tallos.crear("Tallos", liso("Tallo", (.045, .10, .030), .7), t.col)
    copas[0].crear("Flores blancas", liso("Petalo blanco", (.62, .58, .52), .7), t.col)
    copas[1].crear("Flores lilas", liso("Petalo lila", (.34, .20, .42), .7), t.col)
    centros.crear("Centros", liso("Centro flor", (.55, .34, .05), .8), t.col)
    Pieza((p.x + .125, p.y - .165, p.z + .022), 33).cano((-.024, 0, 0), (.024, 0, 0), .017, 14).crear("Cinta ramo", tela("Cinta", (.45, .42, .36), "algodon"), t.col)


def toma_16(t):
    """«Falta saber quién lo enterró ahí.»: el jardín del comienzo. Se va la luz."""
    t.escenario("jardin_medianera_dia")
    _sombras(t)
    a, b = t.cuadro(57.2), t.cuadro(60.8)
    for d in _luces(t, "Sol", "Cielo"):
        e = d.energy
        animar(d, "energy", (a, e), (b, e * .10))
    fondo = next(n for n in t.escena.world.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"]
    animar(fondo, "default_value", (a, 1), (b, .20))
    j = JARDIN
    t.plano(j["hasta"], (-.75, -2.75, .55), j["mira_hasta"], (.10, 2.2, .95), 32, pulso=.5)


# número: (segundo inicial, segundo final, función)
TOMAS = {1: (0, 2.7, toma_01), 2: (2.7, 5.0, toma_02), 3: (5.0, 9.3, toma_03), 4: (9.3, 13.0, toma_04), 5: (13.0, 15.8, toma_05),
         6: (15.8, 18.8, toma_06), 7: (18.8, 24.4, toma_07), 8: (24.4, 27.2, toma_08), 9: (27.2, 31.4, toma_09),
         10: (31.4, 36.1, toma_10), 11: (36.1, 40.2, toma_11), 12: (40.2, 47.4, toma_12), 13: (47.4, 50.4, toma_13),
         14: (50.4, 54.2, toma_14), 15: (54.2, 56.2, toma_15), 16: (56.2, 63.0, toma_16)}
