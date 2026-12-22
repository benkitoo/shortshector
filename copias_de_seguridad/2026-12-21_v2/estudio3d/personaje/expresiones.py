"""Expresiones faciales y sus controles.

Cada expresión es un conjunto de gestos. La cara se vuelve a calcular con esos
gestos y el resultado se guarda como shape key, así que la malla neutral no
cambia y las expresiones se pueden mezclar y animar.

Gestos (distancias en metros; el resto son intensidades):
    ceja_int, ceja_ext   sube (+) o baja (-) cada extremo de la ceja
    ceja_arco            curva el centro de la ceja
    ceja_junta           acerca las cejas entre sí
    frente, entrecejo    arrugas horizontales y verticales
    parpado_sup          abre (+) o cierra (-) el párpado superior
    parpado_inf          baja (+) o sube (-) el párpado inferior
    parpado_giro         levanta (+) o deja caer (-) el lado externo del ojo
    mandibula            abre la boca
    comisura, boca_ancho sube y separa las comisuras
    surco, nariz         pliegue de la mejilla y apertura de las aletas
"""
import numpy as np

EXPRESIONES = {
    "miedo": dict(ceja_int=.0085, ceja_ext=.0025, ceja_junta=.0030, frente=.8, entrecejo=.35, parpado_sup=.60,
                  parpado_inf=.05, parpado_giro=-.04, mandibula=.0095, comisura=-.0022, boca_ancho=.0040, surco=.3),
    "sorpresa": dict(ceja_int=.0090, ceja_ext=.0080, ceja_arco=.0035, frente=1.0, parpado_sup=.70, parpado_inf=.12,
                     mandibula=.0190, boca_ancho=-.0045),
    "tristeza": dict(ceja_int=.0085, ceja_ext=-.0045, ceja_junta=.0020, frente=.35, entrecejo=.3, parpado_sup=-.50,
                     parpado_inf=-.12, parpado_giro=-.13, comisura=-.0042, boca_ancho=-.0010, surco=.5),
    "enojo": dict(ceja_int=-.0075, ceja_ext=.0035, ceja_junta=.0045, entrecejo=1.0, parpado_sup=-.22,
                  parpado_inf=-.40, parpado_giro=.12, comisura=-.0024, boca_ancho=-.0015, surco=1.0, nariz=1.0),
    "preocupacion": dict(ceja_int=.0045, ceja_ext=-.0020, ceja_junta=.0040, frente=.55, entrecejo=.75,
                         parpado_sup=.08, parpado_inf=-.18, parpado_giro=-.06, comisura=-.0018, boca_ancho=-.0025),
}


def agregar_expresiones(objetos, calcular_piezas):
    """Agrega las shape keys. `calcular_piezas(gesto)` devuelve {nombre: vértices}."""
    neutral = calcular_piezas({})
    for expresion, gesto in EXPRESIONES.items():
        for nombre, vertices in calcular_piezas(gesto).items():
            if np.abs(vertices - neutral[nombre]).max() < 1e-6:
                continue
            objeto = objetos[nombre]
            if objeto.data.shape_keys is None:
                objeto.shape_key_add(name="Neutral", from_mix=False)
            clave = objeto.shape_key_add(name=expresion, from_mix=False)
            clave.data.foreach_set("co", vertices.astype(np.float32).ravel())


def crear_controles(raiz, objetos):
    """Un control de 0 a 1 por expresión, en las propiedades de la raíz."""
    for expresion in EXPRESIONES:
        raiz[expresion] = 0.0
        raiz.id_properties_ui(expresion).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0,
                                                description=f"Intensidad de la expresión: {expresion}")
        for o in objetos:
            claves = o.data.shape_keys
            if claves is None or expresion not in claves.key_blocks:
                continue
            driver = claves.key_blocks[expresion].driver_add("value").driver
            driver.type = "SUM"                       # no necesita permiso para ejecutar Python
            variable = driver.variables.new()
            variable.targets[0].id = raiz
            variable.targets[0].data_path = f'["{expresion}"]'


def poner_expresion(raiz, nombre=None, intensidad=1.0):
    """Deja una sola expresión activa; sin nombre, vuelve a la cara neutral."""
    for expresion in EXPRESIONES:
        raiz[expresion] = float(intensidad) if expresion == nombre else 0.0
    raiz.update_tag()
