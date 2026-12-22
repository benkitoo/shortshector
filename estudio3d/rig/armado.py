"""Agrega el rig a un personaje ya creado, sin cambiar su malla ni sus materiales."""
import bpy

from ..personaje.cabeza import Craneo
from . import esqueleto, pesos, rostro


def riggear(config):
    """Riggea el personaje del archivo abierto. Devuelve (raíz, rig)."""
    nombre = config["nombre"]
    raiz = bpy.data.objects[f"{nombre}_Raiz"]
    if f"{nombre}_Rig" in bpy.data.objects:
        raise ValueError("Este personaje ya tiene rig: partí del archivo sin rig")
    piezas = {o.name: o for o in raiz.children if o.type == "MESH"}
    craneo = Craneo(config["rostro"])

    rig = esqueleto.crear_esqueleto(config, craneo, raiz, bpy.data.collections[nombre], rostro.posiciones(craneo))
    art = esqueleto.articulaciones(config)
    for o in piezas.values():
        pesos.aplicar_pesos(o, art)
        m = o.modifiers.new("Rig", "ARMATURE")
        m.object, m.use_deform_preserve_volume = rig, True
        o.modifiers.move(len(o.modifiers) - 1, 0)      # antes del suavizado: mucho más liviano
    rostro.agregar_gestos(config, piezas)
    rostro.conectar(rig, piezas)
    bpy.context.view_layer.update()
    return raiz, rig
