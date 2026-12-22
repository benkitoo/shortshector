"""Poses reutilizables: sentarse, apoyar las manos y sostener objetos."""
import math

import bpy
from mathutils import Matrix, Vector

from .animacion import marcar_hueso

DEDOS = ("indice", "medio", "anular", "menique")
LADOS = ((".L", 1), (".R", -1))


def _base(a, b):
    b = (b - a * a.dot(b)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def pose(rig, hueso, *claves):
    """Marca varios giros: pose(rig, "cabeza", (1, (0, 0, 0)), (20, (10, 0, 0)))."""
    for cuadro, giro in claves:
        marcar_hueso(rig, hueso, cuadro, giro=giro)


def orientar_mano(rig, lado, cuadro, muneca, dedos, palma):
    """Lleva la muñeca a un punto con los dedos y la palma en las direcciones pedidas."""
    signo = 1 if lado == ".L" else -1
    h = rig.pose.bones["mano_ik" + lado]
    # en reposo los dedos apuntan al piso y la palma mira al cuerpo
    antes = (h.bone.tail_local - h.bone.head_local).normalized()
    giro = _base(Vector(dedos).normalized(), Vector(palma).normalized()) @ _base(antes, Vector((-signo, 0, 0))).transposed()
    h.matrix = Matrix.Translation(muneca) @ (giro @ h.bone.matrix_local.to_3x3()).to_4x4()
    h.keyframe_insert("location", frame=cuadro)
    h.keyframe_insert("rotation_euler", frame=cuadro)


def apoyar_mano(rig, lado, cuadro, muneca, hacia, de_canto=.45):
    """Mano apoyada, con la palma hacia abajo y los dedos apuntando a `hacia`."""
    signo = 1 if lado == ".L" else -1
    orientar_mano(rig, lado, cuadro, muneca, hacia, (-signo * de_canto, 0, -1))


def cerrar_dedos(rig, lado, cuadro, grados, separacion=2):
    """`grados` es la flexión de cada falange, del nudillo a la punta."""
    for i, dedo in enumerate(DEDOS):
        for f, g in enumerate(grados, 1):
            marcar_hueso(rig, f"{dedo}{f}{lado}", cuadro, giro=(-g - (separacion * i if f == 1 else 0), 0, 0))


def sentar(raiz, rig, altura=.415, atras=.37, inclinacion=3, pies=-.02):
    """Sienta al personaje. `altura` es la del asiento; los brazos quedan en modo IK."""
    marcar_hueso(rig, "pelvis", 1, giro=(inclinacion, 0, 0), mundo=(0, atras, altura - .80))
    raiz["ik_brazo_L"] = raiz["ik_brazo_R"] = 1.0
    raiz.update_tag()
    for s, m in LADOS:
        marcar_hueso(rig, "pie_ik" + s, 1, mundo=(.02 * m, pies, 0))
        rig.pose.bones["antebrazo" + s].rotation_mode = "YXZ"
        marcar_hueso(rig, "antebrazo" + s, 1, giro=(0, 40 * m, 0))   # reparte el giro de la palma
        marcar_hueso(rig, "codo_polo" + s, 1, mundo=(.25 * m, .30, -.40))
        cerrar_dedos(rig, s, 1, (5, 13, 8))
    bpy.context.view_layer.update()


def respirar(rig, fin, base=(0, 0, 0), amplitud=1.5, periodo=92):
    """Respiración lenta en el pecho hasta el cuadro `fin`."""
    c, k = 1, 0
    while c < fin + periodo:
        marcar_hueso(rig, "columna2", c, giro=(base[0] - amplitud * (k % 2), base[1], base[2]))
        c, k = c + periodo // 2, k + 1


def sostener(rig, lado, objeto, lugar=(0, .078, .030), giro=(0, 0, 0)):
    """Pega un objeto a la mano, tal como está en el cuadro actual.

    `lugar` va en ejes de la mano: Y hacia los dedos y Z hacia donde mira la palma. El objeto queda
    vertical, con el `giro` en grados que se le sume.
    """
    bpy.context.view_layer.update()
    h = rig.pose.bones["mano" + lado]
    mano = rig.matrix_world @ h.matrix
    palma = h.bone.matrix_local.to_3x3().inverted() @ Vector((-1 if lado == ".L" else 1, 0, 0))
    dedos = Vector((0, 1, 0))
    punto = mano @ (dedos * lugar[1] + palma.normalized() * lugar[2] + dedos.cross(palma).normalized() * lugar[0])
    objeto.parent, objeto.parent_type, objeto.parent_bone = rig, "BONE", h.name
    objeto.matrix_parent_inverse = (mano @ Matrix.Translation((0, h.length, 0))).inverted()
    objeto.location, objeto.rotation_euler = punto, [math.radians(g) for g in giro]


# ---------------------------------------------------------------- poses completas para las marcas de un escenario

def _parado(raiz, rig, marca):
    """De pie y quieto, con el peso apenas cargado en una pierna y los brazos sueltos."""
    marcar_hueso(rig, "columna1", 1, giro=(1, 0, 1.2))
    for s, m in LADOS:
        marcar_hueso(rig, "brazo" + s, 1, giro=(3 + 2 * m, 0, 0))
        marcar_hueso(rig, "antebrazo" + s, 1, giro=(13 - 3 * m, 0, 0))
        cerrar_dedos(rig, s, 1, (12, 20, 11))


def _sentado(raiz, rig, marca):
    """Sentado, con las manos sobre los muslos."""
    asiento = marca["asiento"] / raiz.scale[2]
    sentar(raiz, rig, asiento, inclinacion=4)
    for s, m in LADOS:
        apoyar_mano(rig, s, 1, (m * .115, -.055, asiento + .222), (-m * .30, -1, -.18), .35)
        cerrar_dedos(rig, s, 1, (10, 18, 10))
    marcar_hueso(rig, "columna1", 1, giro=(6, 0, 0))
    marcar_hueso(rig, "pecho", 1, giro=(3, 0, 0))


def _en_la_mesa(raiz, rig, marca):
    """Sentado a una mesa, con las manos apoyadas."""
    e = raiz.scale[2]
    sentar(raiz, rig, marca["asiento"] / e)
    alto = marca["mesa"] / e + .062
    apoyar_mano(rig, ".L", 1, (.140, .050, alto), (-.62, -1, -.02))
    apoyar_mano(rig, ".R", 1, (-.128, .040, alto + .004), (.62, -1, -.02))
    marcar_hueso(rig, "columna1", 1, giro=(5, 0, 0))
    marcar_hueso(rig, "pecho", 1, giro=(4, 0, 0))


def _al_volante(raiz, rig, marca):
    """Sentado, con las dos manos en un volante centrado en (0, -.20, .80) y 18,5 cm de radio."""
    e = raiz.scale[2]
    sentar(raiz, rig, marca["asiento"] / e, inclinacion=-4)
    for s, m in LADOS:
        orientar_mano(rig, s, 1, Vector((m * .200, -.095, .835)) / e, (-m * .30, -1, .42), (-m, -.30, -.45))
        cerrar_dedos(rig, s, 1, (38, 58, 34), 1)
    marcar_hueso(rig, "columna1", 1, giro=(1, 0, 0))


POSES = {"parado": _parado, "sentado": _sentado, "mesa": _en_la_mesa, "volante": _al_volante}


def colocar(raiz, rig, marca):
    """Pone al personaje en la pose que pide la marca del escenario."""
    POSES[marca["pose"]](raiz, rig, marca)
    bpy.context.view_layer.update()
