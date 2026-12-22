"""Arma el personaje completo a partir de un archivo de configuración."""
import bpy
from mathutils import Matrix, Vector

from .. import materiales
from .cabello import crear_cabello
from .cabeza import Z_MENTON, Craneo, crear_cabeza, vertices_del_rostro
from .expresiones import agregar_expresiones, crear_controles
from .manos import crear_manos
from .ropa import vestir


def matriz_cabeza(escala):
    """Cambio de tamaño de la cabeza y el pelo, sin separarlos del cuello."""
    pivote = Vector((0, .015, Z_MENTON))
    return (Matrix.Translation(pivote - Vector((0, 0, .10 * (escala - 1))))
            @ Matrix.Scale(escala, 4) @ Matrix.Translation(-pivote))


def agrandar_cabeza(objetos, escala):
    m = matriz_cabeza(escala)
    for o in objetos:
        o.data.transform(m, shape_keys=True)


def construir_personaje(config):
    """Crea el personaje dentro de su propia colección y devuelve su raíz.

    La colección se marca como recurso (asset), así otras escenas pueden
    reutilizarla. Mover o girar la raíz mueve el personaje entero.
    """
    nombre = config["nombre"]
    principal = bpy.data.collections.new(nombre)
    bpy.context.scene.collection.children.link(principal)
    grupos = {}
    for g in ("Cabeza", "Cabello", "Manos", "Ropa"):
        grupos[g] = bpy.data.collections.new(f"{nombre}_{g}")
        principal.children.link(grupos[g])

    c = config["colores"]
    mats = {"piel": materiales.piel(c, config["rostro"]["barba_corta"]),
            "cabello": materiales.cabello(c["cabello"]), "ojo": materiales.ojo(c["iris"]),
            "una": materiales.liso("Unas", [min(1, v * f) for v, f in zip(c["piel"], (1.15, 1.12, 1.1))], .35),
            "dientes": materiales.liso("Dientes", (.55, .50, .41), .3)}
    craneo = Craneo(config["rostro"])
    partes = crear_cabeza(craneo, mats, grupos["Cabeza"])
    agregar_expresiones(partes, lambda gesto: vertices_del_rostro(config["rostro"], gesto))
    objetos = list(partes.values())
    objetos += crear_cabello(craneo, config["cabello"], mats, grupos["Cabello"])
    agrandar_cabeza([o for o in objetos if o.name != "Cuello"], config.get("escala_cabeza", 1.0))
    objetos += crear_manos(mats, grupos["Manos"], config.get("robustez_manos", 1.0))
    objetos += vestir(config["ropa"], grupos["Ropa"], nombre)

    raiz = bpy.data.objects.new(f"{nombre}_Raiz", None)
    raiz.empty_display_type, raiz.empty_display_size = "CIRCLE", .35
    principal.objects.link(raiz)
    for o in objetos:
        o.parent = raiz
    crear_controles(raiz, partes.values())
    principal.asset_mark()
    return raiz
