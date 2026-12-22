"""Ayudas para animar: poses con curvas suaves, parpadeos y transiciones de expresión."""
import math

from mathutils import Vector

from .personaje.expresiones import EXPRESIONES


def _suavizar(id_datos, camino):
    """Curvas con entrada y salida suaves que nunca se pasan del valor marcado."""
    accion = id_datos.animation_data.action
    for curva in accion.fcurves:
        if curva.data_path == camino:
            for k in curva.keyframe_points:
                k.interpolation = "BEZIER"
                k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
            curva.update()


def marcar_hueso(rig, hueso, cuadro, giro=None, lugar=None, mundo=None):
    """Marca la pose de un hueso. `giro` en grados y `lugar` en metros (ejes del hueso).

    `mundo` es un desplazamiento en ejes del personaje: X izquierda, -Y adelante, Z arriba.
    """
    h = rig.pose.bones[hueso]
    if mundo is not None:
        lugar = h.bone.matrix_local.to_3x3().inverted() @ Vector(mundo)
    if giro is not None:
        h.rotation_euler = [math.radians(g) for g in giro]
        h.keyframe_insert("rotation_euler", frame=cuadro)
        _suavizar(rig, h.path_from_id("rotation_euler"))
    if lugar is not None:
        h.location = lugar
        h.keyframe_insert("location", frame=cuadro)
        _suavizar(rig, h.path_from_id("location"))


def parpadear(rig, cuadro):
    """Parpadeo natural de unos 0,25 segundos a 30 fps."""
    for lado in (".L", ".R"):
        for c, y in ((cuadro - 3, 0), (cuadro, -.010), (cuadro + 1, -.010), (cuadro + 6, 0)):
            marcar_hueso(rig, "parpado_sup" + lado, c, lugar=(0, y, 0))


def transicion(raiz, expresion, inicio, fin, intensidad=1.0):
    """Pasa de la expresión actual a otra entre dos cuadros.

    `expresion` es un nombre de EXPRESIONES o "neutral". Lo que estaba activo
    baja mientras lo nuevo sube, así la mezcla no se exagera.
    """
    if expresion != "neutral" and expresion not in EXPRESIONES:
        raise ValueError(f"Expresión desconocida: {expresion}. Opciones: neutral, {', '.join(EXPRESIONES)}")
    for e in EXPRESIONES:
        raiz.keyframe_insert(f'["{e}"]', frame=inicio)
        raiz[e] = float(intensidad) if e == expresion else 0.0
        raiz.keyframe_insert(f'["{e}"]', frame=fin)
        _suavizar(raiz, f'["{e}"]')
