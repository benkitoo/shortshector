"""Sala de interrogatorio de una comisaría argentina de los años 90.

El detenido se sienta en el origen, mirando hacia -Y. Medidas en metros.
"""
import bpy

from ..escena import luz
from ..materiales import baldosas, liso, luminoso, madera, metal_pintado, pared
from .piezas import Pieza

ANCHO, FONDO, FRENTE, ALTO = 1.75, 1.55, -3.0, 2.75     # paredes: x = ±ANCHO, y = FONDO y FRENTE
MESA = (0, -.22, .74)                                  # centro de la tapa


def _silla(nombre, posicion, giro, metal, tapizado, col):
    """Silla de caño; mira hacia -Y cuando giro es 0."""
    p = Pieza(posicion, giro)
    for x in (-.19, .19):
        p.cano((x, -.19, 0), (x, -.18, .405), .011).cano((x, .23, 0), (x, .19, .42), .011)
        p.cano((x, .19, .42), (x, .27, .86), .011).cano((x, -.18, .40), (x, .19, .40), .009)
        p.cano((x, -.187, .16), (x, .215, .16), .007)
    p.cano((-.19, -.18, .40), (.19, -.18, .40), .009).cano((-.19, .19, .40), (.19, .19, .40), .009)
    p.crear(nombre + " estructura", metal, col)
    p = Pieza(posicion, giro)
    p.caja((0, 0, .415), (.42, .41, .028)).caja((0, .247, .75), (.41, .022, .20), -10)
    p.crear(nombre + " madera", tapizado, col, .008)


def sala_interrogatorio(col):
    verde, crema = (.115, .165, .135), (.44, .40, .30)
    muro = pared("Pared comisaria", verde, crema)
    chapa = metal_pintado("Chapa gris", (.16, .175, .17), .5)
    cano = metal_pintado("Cano negro", (.030, .031, .033), .4)
    tabla = madera("Madera vieja", (.17, .085, .040))
    negro = liso("Plastico negro", (.018, .018, .020), .42)

    # ambiente
    largo, medio = FONDO - FRENTE, (FONDO + FRENTE) / 2
    Pieza().caja((0, medio, -.05), (2 * ANCHO, largo, .10)).crear("Piso", baldosas("Mosaico", (.20, .175, .14), (.13, .11, .092)), col)
    Pieza().caja((0, medio, ALTO + .05), (2 * ANCHO, largo, .10)).crear("Techo", liso("Techo", (.20, .19, .165), .9), col)
    Pieza().caja((0, FONDO + .05, ALTO / 2), (2 * ANCHO + .2, .10, ALTO)).crear("Pared fondo", muro, col)
    Pieza().caja((0, FRENTE - .05, ALTO / 2), (2 * ANCHO + .2, .10, ALTO)).crear("Pared frente", muro, col)
    for s, lado in ((-1, "izquierda"), (1, "derecha")):
        Pieza().caja((s * (ANCHO + .05), medio, ALTO / 2), (.10, largo, ALTO)).crear(f"Pared {lado}", muro, col)
    z = Pieza().caja((0, FONDO - .008, .05), (2 * ANCHO, .016, .10))
    for s in (-1, 1):
        z.caja((s * (ANCHO - .008), medio, .05), (.016, largo, .10))
    z.crear("Zocalo", liso("Zocalo", (.035, .030, .026), .5), col, .003)

    # puerta de chapa con mirilla, en la pared del fondo
    x = .98
    m = Pieza()
    for s in (-1, 1):
        m.caja((x + s * .43, FONDO - .02, 1.03), (.06, .07, 2.06))
    m.caja((x, FONDO - .02, 2.08), (.92, .07, .06)).crear("Marco puerta", cano, col, .004)
    h = Pieza().caja((x, FONDO - .008, 1.03), (.80, .035, 2.04))
    for alto in (.45, 1.05):
        h.caja((x, FONDO - .028, alto), (.62, .012, .42))
    h.crear("Puerta", metal_pintado("Chapa puerta", (.075, .10, .095), .7), col, .005)
    Pieza().caja((x, FONDO - .030, 1.62), (.26, .012, .15)).crear("Mirilla", liso("Vidrio oscuro", (.012, .016, .018), .08), col, .003)
    Pieza().caja((x - .33, FONDO - .035, 1.03), (.045, .02, .16)).cano((x - .33, FONDO - .04, 1.05), (x - .33, FONDO - .085, 1.05), .009)\
        .cano((x - .34, FONDO - .085, 1.05), (x - .22, FONDO - .085, 1.05), .009).crear("Picaporte", liso("Bronce", (.32, .21, .09), .32, 1), col)

    # vidrio espejado en la pared izquierda
    v = Pieza()
    for y in (-1.05, .45):
        v.caja((-ANCHO + .015, y, 1.52), (.05, .06, .90))
    for alto in (1.10, 1.94):
        v.caja((-ANCHO + .015, -.30, alto), (.05, 1.56, .06))
    v.crear("Marco vidrio", cano, col, .004)
    Pieza().caja((-ANCHO + .008, -.30, 1.52), (.012, 1.46, .80)).crear("Vidrio espejado", liso("Vidrio espejado", (.05, .065, .070), .10, .9), col)

    # instalación a la vista: caño de luz, caja, y reloj de pared
    e = Pieza().cano((-.62, FONDO - .015, 1.36), (-.62, FONDO - .015, ALTO), .010).caja((-.62, FONDO - .018, 1.30), (.085, .036, .12))
    e.cano((-.62, FONDO - .02, ALTO - .015), (0, FONDO - .02, ALTO - .015), .010).crear("Instalacion", liso("PVC", (.28, .26, .21), .5), col, .003)
    reloj = (-.10, FONDO - .028, 2.12)
    Pieza().cano((reloj[0], FONDO, reloj[2]), reloj, .150, 40).crear("Reloj aro", negro, col, .006)
    Pieza().cano(reloj, (reloj[0], reloj[1] - .003, reloj[2]), .134, 40).crear("Reloj cuadrante", liso("Cuadrante", (.55, .52, .43), .5), col)
    a = Pieza()
    from math import cos, radians, sin
    for i in range(12):
        t = radians(30 * i)
        a.cano((reloj[0] + .112 * sin(t), reloj[1] - .004, reloj[2] + .112 * cos(t)),
               (reloj[0] + .126 * sin(t), reloj[1] - .004, reloj[2] + .126 * cos(t)), .0025, 6)
    for grados, lg, r in ((97, .065, .0042), (84, .100, .0028)):       # las 3:14 de la madrugada
        t = radians(grados)
        a.cano((reloj[0], reloj[1] - .006, reloj[2]), (reloj[0] + lg * sin(t), reloj[1] - .006, reloj[2] + lg * cos(t)), r, 6)
    a.crear("Reloj agujas", negro, col)

    # mesa y sillas
    mx, my, mz = MESA
    Pieza().caja((mx, my, mz - .016), (1.18, .70, .032)).crear("Mesa tapa", chapa, col, .006)
    p = Pieza().caja((mx, my + .30, mz - .067), (1.06, .02, .07)).caja((mx, my - .30, mz - .067), (1.06, .02, .07))
    for sx in (-1, 1):
        p.caja((mx + sx * .53, my, mz - .067), (.02, .60, .07))
        for sy in (-1, 1):
            p.caja((mx + sx * .53, my + sy * .30, (mz - .03) / 2), (.040, .040, mz - .03))
    p.crear("Mesa patas", cano, col, .004)
    _silla("Silla detenido", (0, .40, 0), 0, cano, tabla, col)
    _silla("Silla vacia", (.30, -.98, 0), 162, cano, tabla, col)

    # utilería: grabador, expediente, vaso y cenicero
    g = (.40, my - .02, mz)
    Pieza(g, -14).caja((0, 0, .024), (.145, .250, .048)).crear("Grabador", negro, col, .005)
    t = Pieza(g, -14).caja((0, .035, .0495), (.105, .125, .004))
    for i in range(5):
        t.caja((-.044 + i * .022, -.095, .052), (.018, .030, .012))
    t.crear("Grabador detalles", liso("Aluminio", (.35, .35, .34), .35, .9), col, .0015)
    Pieza(g, -14).caja((-.055, .112, .050), (.010, .010, .006)).crear("Grabador luz", luminoso("Luz roja", (1, .03, .02), 6), col)
    Pieza((-.36, my - .10, mz), 11).caja((0, 0, .008), (.245, .335, .016)).crear("Expediente tapa", liso("Cartulina", (.40, .27, .13), .85), col, .002)
    Pieza((-.35, my - .105, mz + .0165), 6).caja((0, 0, .0015), (.205, .290, .003)).crear("Expediente hojas", liso("Papel", (.58, .55, .47), .9), col)
    r = Pieza((-.35, my - .105, mz + .0198), 6)
    for i in range(14):
        ancho = (.165, .150, .170, .110)[i % 4]
        r.caja((-.085 + ancho / 2, .115 - i * .017, 0), (ancho, .0035, .0006))
    r.crear("Expediente texto", liso("Tinta", (.05, .05, .055), .8), col)
    Pieza().torno((.21, my - .20, mz), [(0, .006), (.045, .006), (.052, .026), (.056, .026), (.052, 0), (0, 0)]).crear(
        "Cenicero", liso("Vidrio ambar", (.10, .045, .012), .12), col)

    # lámpara colgante
    lx, ly, lz = 0, -.30, 1.98
    Pieza().cano((lx, ly, lz + .13), (lx, ly, ALTO), .004, 8).torno((lx, ly, lz), [(.020, .15), (.026, .14), (.034, .115), (.085, .085), (.165, .012), (.170, 0)])\
        .crear("Lampara", metal_pintado("Esmalte", (.030, .060, .050), .3), col).modifiers.new("Grosor", "SOLIDIFY").thickness = .003
    Pieza().torno((lx, ly, lz), [(.001, -.005), (.020, .002), (.030, .022), (.026, .045), (.014, .068), (.012, .09)], 20).crear(
        "Foco", luminoso("Foco encendido", (1, .72, .42), 22), col).visible_shadow = False

    # luces: el foco manda; las otras imitan el rebote en mesa y paredes
    d = bpy.data.lights.new("Luz foco", "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 95, (1, .80, .56), 2.55, .70, .07
    o = bpy.data.objects.new("Luz foco", d)
    o.location = (lx, ly, lz - .02)
    col.objects.link(o)
    for l in (luz("Luz rebote mesa", (0, my - .1, mz + .05), (0, .15, 1.5), 3.2, .8, (1, .82, .62), col),
              luz("Luz ambiente", (-.9, -2.4, 2.5), (0, .6, 1.1), 26, 2.2, (.62, .78, 1), col),
              luz("Luz contra", (1.45, 1.25, 2.45), (0, .25, 1.2), 16, .45, (.55, .74, 1), col)):
        l.data.specular_factor = .4
    col.objects["Luz rebote mesa"].data.use_shadow = False
