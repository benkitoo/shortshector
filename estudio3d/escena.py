"""Escena de presentación: Eevee liviano, formato 9:16, luces y cámaras."""
import bpy
from mathutils import Vector


def escena_vacia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = bpy.context.scene
    e.unit_settings.system = "METRIC"
    return e


def configurar_eevee(escena, ancho=1080, alto=1920, muestras=32):
    """Ajustes pensados para una notebook con 8 GB de RAM."""
    escena.render.engine = "BLENDER_EEVEE_NEXT"
    r = escena.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = ancho, alto, 100, 30
    r.image_settings.file_format = "PNG"
    ee = escena.eevee
    ee.taa_render_samples, ee.taa_samples = muestras, 8
    ee.shadow_pool_size, ee.gi_irradiance_pool_size = "256", "16"
    ee.use_raytracing = False
    escena.view_settings.view_transform = "AgX"
    escena.view_settings.look = "AgX - Medium High Contrast"


def poner_cielo(escena, color, alto=None):
    """Color del ambiente, que también rellena las sombras. Con `alto`, degradé del horizonte hacia arriba."""
    if escena.world is None:
        escena.world = bpy.data.worlds.new("Mundo")
    escena.world.use_nodes = True
    nodos, unir = escena.world.node_tree.nodes, escena.world.node_tree.links.new
    fondo = nodos["Background"].inputs[0]
    fondo.default_value = color
    if alto:
        mezcla = nodos.new("ShaderNodeValToRGB")
        mezcla.color_ramp.elements[0].color, mezcla.color_ramp.elements[1].color = color, alto
        mezcla.color_ramp.elements[1].position = .45
        separar = nodos.new("ShaderNodeSeparateXYZ")
        unir(nodos.new("ShaderNodeTexCoord").outputs["Generated"], separar.inputs[0])
        unir(separar.outputs["Z"], mezcla.inputs[0])
        unir(mezcla.outputs[0], fondo)


def _apuntar(objeto, destino):
    objeto.rotation_euler = (Vector(destino) - objeto.location).to_track_quat("-Z", "Y").to_euler()


def luz(nombre, posicion, destino, potencia, tamano, color, col):
    d = bpy.data.lights.new(nombre, "AREA")
    d.energy, d.size, d.color = potencia, tamano, color
    o = bpy.data.objects.new(nombre, d)
    o.location = posicion
    _apuntar(o, destino)
    col.objects.link(o)
    return o


def camara(nombre, posicion, destino, lente, col, enfoque=None):
    d = bpy.data.cameras.new(nombre)
    d.lens, d.sensor_fit, d.sensor_height = lente, "VERTICAL", 36
    if enfoque:
        d.dof.use_dof, d.dof.aperture_fstop = True, enfoque
        d.dof.focus_distance = (Vector(destino) - Vector(posicion)).length - .09
    o = bpy.data.objects.new(nombre, d)
    o.location = posicion
    _apuntar(o, destino)
    col.objects.link(o)
    return o


def estudio_de_presentacion(escena):
    """Fondo oscuro neutro con luz lateral cálida y contraluz frío."""
    col = bpy.data.collections.new("Estudio")
    escena.collection.children.link(col)

    mundo = bpy.data.worlds.new("Mundo")
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs[0].default_value = (.030, .036, .046, 1)
    escena.world = mundo

    import numpy as np
    from .geometria import malla_de_rejilla
    from .materiales import liso
    perfil = [(-6, 0), (1.2, 0), (1.9, .06), (2.4, .28), (2.7, .75), (2.8, 1.5), (2.8, 5)]
    fondo = np.array([[(x, y, z) for x in np.linspace(-6, 6, 7)] for y, z in perfil])
    malla_de_rejilla("Fondo", fondo, liso("Fondo estudio", (.085, .09, .098), .8), col, False, subdivision=2)

    luz("Luz principal", (-1.7, -2.3, 2.7), (0, 0, 1.25), 125, .9, (1, .86, .70), col)
    luz("Luz relleno", (2.4, -2.4, 1.5), (0, 0, 1.1), 26, 2.0, (.68, .80, 1), col)
    luz("Contraluz", (1.5, 1.9, 2.6), (0, 0, 1.35), 130, .7, (.62, .77, 1), col)

    camaras = {
        "cuerpo": camara("Camara cuerpo", (0, -5.2, 1.05), (0, 0, .92), 85, col),
        "tres_cuartos": camara("Camara tres cuartos", (2.6, -4.4, 1.25), (0, 0, .92), 85, col),
        "retrato": camara("Camara retrato", (-.42, -1.95, 1.65), (0, 0, 1.63), 100, col, 4.0),
    }
    escena.camera = camaras["cuerpo"]
    return camaras


def renderizar(escena, camara_objeto, ruta):
    escena.camera = camara_objeto
    escena.render.filepath = str(ruta)
    bpy.ops.render.render(write_still=True)


def aligerar(escena, raiz, planos_sin_piernas=()):
    """Ajustes para renderizar animaciones más rápido, sin cambio visible en video.

    Lo más caro es subdividir al personaje en cada cuadro; sus mallas ya tienen detalle
    de sobra. En `planos_sin_piernas`, [(primer cuadro, último), ...], oculta lo que tapa el encuadre.
    """
    for o in raiz.children:
        for m in getattr(o, "modifiers", ()):
            if m.type == "SUBSURF":
                m.show_render = False
        if o.name.startswith(("Jean", "Bota", "Cordon")):
            for a, b in planos_sin_piernas:
                for cuadro, oculto in ((a - 1, False), (a, True), (b, True), (b + 1, False)):
                    o.hide_render = oculto
                    o.keyframe_insert("hide_render", frame=cuadro)
