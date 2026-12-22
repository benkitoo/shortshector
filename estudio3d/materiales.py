"""Materiales procedurales para Eevee: no usan imágenes, así que casi no ocupan memoria."""
import bpy


class _Nodos:
    """Atajo para armar materiales por código."""

    def __init__(self, nombre):
        self.mat = bpy.data.materials.new(nombre)
        self.mat.use_nodes = True
        self.arbol = self.mat.node_tree
        self.bsdf = next(n for n in self.arbol.nodes if n.type == "BSDF_PRINCIPLED")

    def nodo(self, tipo, entradas=None, **props):
        n = self.arbol.nodes.new(tipo)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (entradas or {}).items():
            self.poner(n.inputs[k], v)
        return n

    def poner(self, entrada, valor):
        if isinstance(valor, bpy.types.NodeSocket):
            self.arbol.links.new(valor, entrada)
        else:
            entrada.default_value = valor

    def principal(self, **valores):
        for k, v in valores.items():
            self.poner(self.bsdf.inputs[k.replace("_", " ")], v)

    def reposo(self, escala=(1, 1, 1)):
        a = self.nodo("ShaderNodeAttribute", attribute_name="pos_reposo")
        return self.nodo("ShaderNodeMapping", {"Vector": a.outputs["Vector"], "Scale": escala}).outputs[0]

    def atributo(self, nombre):
        return self.nodo("ShaderNodeAttribute", attribute_name=nombre).outputs["Fac"]

    def ruido(self, vector, escala, detalle=3.0):
        return self.nodo("ShaderNodeTexNoise", {"Vector": vector, "Scale": escala, "Detail": detalle}).outputs[0]

    def rango(self, valor, a, b, c=0.0, d=1.0):
        return self.nodo("ShaderNodeMapRange", {"Value": valor, "From Min": a, "From Max": b,
                                                "To Min": c, "To Max": d}).outputs[0]

    def cuenta(self, operacion, a, b):
        n = self.nodo("ShaderNodeMath", operation=operacion)
        self.poner(n.inputs[0], a)
        self.poner(n.inputs[1], b)
        return n.outputs[0]

    def mezclar(self, factor, a, b):
        n = self.nodo("ShaderNodeMix", data_type="RGBA")
        self.poner(n.inputs[0], factor)
        self.poner(n.inputs[6], a)
        self.poner(n.inputs[7], b)
        return n.outputs[2]

    def relieve(self, altura, fuerza, distancia=0.001, previo=None):
        n = self.nodo("ShaderNodeBump", {"Height": altura, "Strength": fuerza, "Distance": distancia})
        if previo is not None:
            self.poner(n.inputs["Normal"], previo)
        return n.outputs[0]


def rgba(color, factor=1.0):
    return tuple(min(1.0, c * factor) for c in color) + (1.0,)


def piel(colores, barba):
    n = _Nodos("Piel")
    p = n.reposo()
    base = n.mezclar(n.rango(n.ruido(p, 45, 4), .35, .65), rgba(colores["piel"], .88), rgba(colores["piel"], 1.08))
    c = colores["piel"]
    base = n.mezclar(n.atributo("rubor"), base, rgba((c[0] * 1.0, c[1] * .68, c[2] * .62)))
    pelos = n.rango(n.ruido(p, 1100, 1), .42, .62)
    sombra = n.cuenta("MULTIPLY", n.atributo("barba"), n.rango(pelos, 0, 1, .55, 1))
    base = n.mezclar(n.cuenta("MULTIPLY", sombra, barba * 1.1), base, rgba(colores["cabello"], 1.6))
    base = n.mezclar(n.atributo("labios"), base, rgba(colores["labios"]))
    base = n.mezclar(n.atributo("oscuro"), base, rgba(colores["labios"], .12))
    poros = n.relieve(n.ruido(p, 900, 2), .22, .0006)
    n.principal(Base_Color=base, Normal=n.relieve(n.ruido(p, 130, 3), .15, .002, poros),
                Roughness=n.rango(n.ruido(p, 70), .3, .7, .46, .62),
                Subsurface_Weight=.12, Subsurface_Scale=.01, Subsurface_Radius=(1, .35, .2))
    return n.mat


def cabello(color):
    n = _Nodos("Cabello")
    # `hebra` y `largo` son coordenadas peinadas que guarda cada peinado
    v = n.nodo("ShaderNodeCombineXYZ", {"X": n.atributo("hebra"), "Y": n.atributo("largo")}).outputs[0]
    hebras = n.ruido(n.nodo("ShaderNodeMapping", {"Vector": v, "Scale": (950, 45, 1)}).outputs[0], 1, 3)
    n.principal(Base_Color=n.mezclar(n.rango(hebras, .35, .7), rgba(color, .5), rgba(color, 2.2)),
                Roughness=.48, Normal=n.relieve(hebras, .7, .0015))
    return n.mat


def ojo(color):
    """El iris se dibuja según la distancia al centro, guardada en `radio_iris`."""
    n = _Nodos("Ojo")
    r = n.atributo("radio_iris")
    fibras = n.ruido(n.reposo((1, .1, 1)), 900, 2)
    iris = n.mezclar(n.rango(fibras, .3, .7), rgba(color, .6), rgba(color, 2.4))
    iris = n.mezclar(n.rango(r, .40, .50), iris, rgba(color, .25))
    c = n.mezclar(n.rango(r, .47, .53), iris, (.62, .57, .52, 1))
    c = n.mezclar(n.rango(r, .20, .23), (.002, .002, .002, 1), c)
    n.principal(Base_Color=c, Roughness=.06, Coat_Weight=.6, Coat_Roughness=.03)
    return n.mat


TELAS = ("lona", "denim", "algodon", "cuero")


def tela(nombre, color, tipo="lona", desgaste=1.0, franjas=None):
    """Material de una prenda. En Blender se ajusta con los nodos COLOR y DESGASTE.

    `franjas` = (otro color, alto en metros) la hace a rayas horizontales.
    """
    if tipo not in TELAS:
        raise ValueError(f"Tela desconocida: {tipo}. Opciones: {', '.join(TELAS)}")
    n = _Nodos(nombre)
    tono = n.nodo("ShaderNodeRGB", name="COLOR", label="COLOR")
    tono.outputs[0].default_value = rgba(color)
    uso = n.nodo("ShaderNodeValue", name="DESGASTE", label="DESGASTE")
    uso.outputs[0].default_value = desgaste
    uso, tono = uso.outputs[0], tono.outputs[0]
    if franjas:
        otro, alto = franjas
        z = n.nodo("ShaderNodeSeparateXYZ", {"Vector": n.reposo()}).outputs[2]
        tono = n.mezclar(n.rango(n.cuenta("PINGPONG", z, alto), alto * .47, alto * .53), tono, rgba(otro))

    def c(factor):
        v = n.nodo("ShaderNodeVectorMath", operation="SCALE")
        n.poner(v.inputs[0], tono)
        v.inputs["Scale"].default_value = factor
        return v.outputs[0]

    p = n.reposo()
    if tipo == "cuero":
        gasto = n.cuenta("MULTIPLY", n.rango(n.ruido(p, 26, 6), .48, .72), uso)
        n.principal(Base_Color=n.mezclar(gasto, c(1), c(2.6)),
                    Roughness=n.rango(n.ruido(p, 40), .3, .7, .38, .62),
                    Normal=n.relieve(n.ruido(p, 260, 4), .4, .001))
        return n.mat

    uv = n.nodo("ShaderNodeTexCoord").outputs["UV"]
    variacion, trama, fuerza = {"lona": (.35, 900, .35), "denim": (.22, 1100, .55),
                                "algodon": (.15, 1300, .12)}[tipo]
    base = n.mezclar(n.rango(n.ruido(p, 14, 6), .3, .7), c(1 - variacion), c(1 + variacion))
    if tipo == "denim":
        # zonas gastadas: muslos y rodillas, marcadas al modelar la prenda
        gasto, claro = n.cuenta("MULTIPLY", n.atributo("desgaste"), n.rango(n.ruido(p, 70, 6), .15, .75)), 2.9
    else:
        gasto, claro = n.rango(n.ruido(p, 38, 6), .52, .72), 1.9
    base = n.mezclar(n.cuenta("MULTIPLY", n.cuenta("MULTIPLY", gasto, fuerza), uso), base, c(claro))
    hilo = n.nodo("ShaderNodeTexWave", {"Vector": uv, "Scale": trama / 6.28, "Distortion": .6},
                  bands_direction="DIAGONAL" if tipo == "denim" else "X").outputs[1]
    hilo2 = n.nodo("ShaderNodeTexWave", {"Vector": uv, "Scale": trama / 6.28, "Distortion": .6},
                   bands_direction="Y").outputs[1]
    normal = n.relieve(n.cuenta("ADD", hilo, hilo2), .35, .0004)
    normal = n.relieve(n.ruido(p, 55, 5), .35, .004, normal)
    n.principal(Base_Color=base, Roughness=.88, Normal=normal, Sheen_Weight=.12, Sheen_Roughness=.5)
    return n.mat


def liso(nombre, color, rugosidad=.6, metal=0.0):
    n = _Nodos(nombre)
    n.principal(Base_Color=rgba(color), Roughness=rugosidad, Metallic=metal)
    return n.mat


def pared(nombre, zocalo, arriba, altura=1.15):
    """Pintura vieja en dos tonos, con franja, manchas de humedad y saltaduras."""
    n = _Nodos(nombre)
    p = n.reposo()
    z = n.nodo("ShaderNodeSeparateXYZ", {"Vector": p}).outputs[2]
    borde = n.cuenta("ADD", z, n.cuenta("MULTIPLY", n.ruido(p, 9), .006))
    c = n.mezclar(n.rango(borde, altura, altura + .004), rgba(zocalo), rgba(arriba))
    c = n.mezclar(n.cuenta("MULTIPLY", n.rango(borde, altura - .022, altura - .018), n.rango(borde, altura + .004, altura)), c, rgba(zocalo, .35))
    c = n.mezclar(n.rango(n.ruido(p, 1.6, 8), .46, .78, 0, .62), c, (.055, .045, .030, 1))
    chorreado = n.ruido(n.reposo((7, 7, .5)), 1.5, 6)
    c = n.mezclar(n.rango(chorreado, .52, .80, 0, .55), c, (.04, .035, .025, 1))
    c = n.mezclar(n.rango(z, .28, 0, 0, .7), c, (.02, .018, .015, 1))
    salto = n.rango(n.ruido(p, 5.5, 9), .665, .675)
    c = n.mezclar(salto, c, (.30, .28, .25, 1))
    normal = n.relieve(n.ruido(p, 60, 5), .25, .003)
    n.principal(Base_Color=c, Normal=n.relieve(salto, .6, -.002, normal),
                Roughness=n.rango(n.ruido(p, 4, 5), .3, .7, .48, .80))
    return n.mat


def baldosas(nombre, claro, oscuro, lado=.30):
    """Piso de mosaico con juntas y desgaste."""
    n = _Nodos(nombre)
    p = n.reposo()
    ladrillo = n.nodo("ShaderNodeTexBrick", {"Vector": p, "Color1": rgba(claro), "Color2": rgba(oscuro), "Mortar": (.012, .011, .010, 1),
                                             "Scale": 1.0, "Mortar Size": .003, "Brick Width": lado, "Row Height": lado}, offset=0.0)
    grano = n.rango(n.ruido(p, 160, 2), .56, .62, 0, .45)
    c = n.mezclar(grano, ladrillo.outputs[0], rgba(oscuro, .4))
    c = n.mezclar(n.rango(n.ruido(p, 2.2, 7), .42, .75, 0, .7), c, (.02, .018, .015, 1))
    n.principal(Base_Color=c, Roughness=n.rango(n.ruido(p, 3, 6), .3, .7, .22, .60),
                Normal=n.relieve(ladrillo.outputs[1], .5, -.002))
    return n.mat


def metal_pintado(nombre, color, gasto=.5):
    """Chapa pintada con óxido y raspones."""
    n = _Nodos(nombre)
    p = n.reposo()
    raspon = n.rango(n.ruido(p, 22, 8), .72 - gasto * .16, .76 - gasto * .16)
    c = n.mezclar(n.rango(n.ruido(p, 6, 5), .3, .7), rgba(color, .75), rgba(color, 1.2))
    n.principal(Base_Color=n.mezclar(raspon, c, (.10, .052, .028, 1)), Metallic=n.rango(raspon, 0, 1, .25, .6),
                Roughness=n.rango(n.ruido(p, 40, 4), .3, .7, .34, .58), Normal=n.relieve(raspon, .3, -.0006))
    return n.mat


def madera(nombre, color, vertical=False):
    n = _Nodos(nombre)
    veta = n.ruido(n.reposo((40, 40, 3) if vertical else (3, 40, 40)), 1.4, 6)
    c = n.mezclar(n.rango(veta, .3, .7), rgba(color, .55), rgba(color, 1.35))
    c = n.mezclar(n.rango(n.ruido(n.reposo(), 9, 7), .55, .75, 0, .6), c, rgba(color, .3))
    n.principal(Base_Color=c, Roughness=n.rango(veta, .3, .7, .38, .6), Normal=n.relieve(veta, .15, .001))
    return n.mat


def luminoso(nombre, color, fuerza):
    n = _Nodos(nombre)
    n.principal(Base_Color=rgba(color), Emission_Color=rgba(color), Emission_Strength=fuerza)
    return n.mat


def imagen_impresa(nombre, ruta):
    n = _Nodos(nombre)
    im = bpy.data.images.load(str(ruta), check_existing=True)
    im.pack()
    n.principal(Base_Color=n.nodo("ShaderNodeTexImage", image=im).outputs[0], Roughness=.32)
    return n.mat


def ruidoso(nombre, color, contraste=.35, escala=8, rugosidad=.85, relieve=.4):
    """Superficie simple con variación: cemento, revoque, tierra, corteza u hojas."""
    n = _Nodos(nombre)
    p = n.reposo()
    c = n.mezclar(n.rango(n.ruido(p, escala, 7), .3, .7), rgba(color, 1 - contraste), rgba(color, 1 + contraste))
    c = n.mezclar(n.rango(n.ruido(p, escala * .22, 6), .50, .75, 0, .45), c, rgba(color, .35))
    n.principal(Base_Color=c, Roughness=rugosidad, Normal=n.relieve(n.ruido(p, escala * 6, 6), relieve, .004))
    return n.mat


def franjas(nombre, uno, otro, ancho=.18):
    """Franjas verticales a lo largo de X, para toldos y cortinas."""
    n = _Nodos(nombre)
    x = n.nodo("ShaderNodeSeparateXYZ", {"Vector": n.reposo()}).outputs[0]
    par = n.cuenta("GREATER_THAN", n.cuenta("PINGPONG", x, ancho), ancho / 2)
    c = n.mezclar(par, rgba(uno), rgba(otro))
    n.principal(Base_Color=n.mezclar(n.rango(n.ruido(n.reposo(), 5, 6), .45, .8, 0, .5), c, (.05, .045, .04, 1)), Roughness=.85)
    return n.mat


def vidrio_calido(nombre, color, fuerza):
    """Vidriera vista desde afuera: brillo cálido, más fuerte arriba."""
    n = _Nodos(nombre)
    z = n.nodo("ShaderNodeSeparateXYZ", {"Vector": n.reposo()}).outputs[2]
    luz = n.cuenta("MULTIPLY", n.rango(z, .6, 2.3, .25, 1), n.rango(n.ruido(n.reposo((3, 3, .8)), 1.5, 3), .3, .7, .6, 1))
    n.principal(Base_Color=(.01, .01, .012, 1), Roughness=.08, Emission_Color=rgba(color),
                Emission_Strength=n.cuenta("MULTIPLY", luz, fuerza))
    return n.mat
