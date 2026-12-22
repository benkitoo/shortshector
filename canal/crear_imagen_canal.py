"""Foto de perfil y banner de Caso Reconstruido.
Uso: python crear_imagen_canal.py perfil|banner salida.png [escala] [muestras]
Entregadas: perfil con escala .5 y 128 muestras; banner con escala 1 y 72.
Necesita: pip install bpy==4.5.4 pillow shapely (Python 3.11). 1 unidad de Blender = 100 px."""
import math, os, random, sys, tempfile
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import split

MODO, SALIDA = sys.argv[1], sys.argv[2]
ESCALA = float(sys.argv[3]) if len(sys.argv) > 3 else 1
MUESTRAS = int(sys.argv[4]) if len(sys.argv) > 4 else 64
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # carpeta del proyecto
FUENTES = os.path.join(RAIZ, "recursos", "fuentes")
FONDOS = os.path.join(RAIZ, "biblioteca", "fondos")
TMP = tempfile.mkdtemp()
DORADO, TINTA, PAPEL = (245, 195, 79), (18, 19, 23), (238, 230, 212)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
esc = bpy.context.scene

def lin(c):
    return tuple(((v/255+.055)/1.055)**2.4 if v > 10 else v/255/12.92 for v in c) + (1,)

def material(nombre, color=None, imagen=None, rug=.75, transp=0, alfa=1):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = .5 if rug < .4 else .08
    b.inputs["Alpha"].default_value = alfa
    if color: b.inputs["Base Color"].default_value = lin(color)
    if imagen:
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(imagen)
        l.new(t.outputs["Color"], b.inputs["Base Color"])
    return m

def corcho():
    m = material("corcho", (90, 60, 36), rug=.95)
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    c = n.new("ShaderNodeTexCoord")
    a = n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 22; a.inputs["Detail"].default_value = 8
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .34, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = lin((66, 43, 27)), lin((118, 82, 50))
    p = n.new("ShaderNodeBump"); p.inputs["Strength"].default_value = .5; p.inputs["Distance"].default_value = .06
    l.new(c.outputs["Object"], a.inputs["Vector"]); l.new(a.outputs["Fac"], r.inputs["Fac"])
    l.new(r.outputs["Color"], b.inputs["Base Color"]); l.new(a.outputs["Fac"], p.inputs["Height"])
    l.new(p.outputs["Normal"], b.inputs["Normal"])
    return m

def lamina(nombre, poli, caja, mat, z, giro=0, mover=(0, 0), grosor=.015):
    """Hoja plana con la forma de poli. caja = (x0, y0, x1, y1) que ocupa la imagen."""
    cx, cy = poli.centroid.coords[0]
    pts = list(poli.exterior.coords)[:-1]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([(x-cx, y-cy, 0) for x, y in pts], [], [range(len(pts))])
    uv = me.uv_layers.new()
    x0, y0, x1, y1 = caja
    for lazo in me.loops:
        x, y = pts[lazo.vertex_index]
        uv.data[lazo.index].uv = ((x-x0)/(x1-x0), (y-y0)/(y1-y0))
    if me.polygons[0].normal.z < 0: me.flip_normals()
    o = bpy.data.objects.new(nombre, me); esc.collection.objects.link(o)
    o.location = (cx+mover[0], cy+mover[1], z); o.rotation_euler.z = math.radians(giro)
    s = o.modifiers.new("g", "SOLIDIFY"); s.thickness = grosor
    me.materials.append(mat)
    return o

def quebrada(*pts):
    """Rasgadura que pasa por varios puntos, para no cortar letras."""
    fin = []
    for a, b in zip(pts, pts[1:]): fin += list(corte(a, b, ruido=.035).coords)[:-1]
    return LineString(fin+[pts[-1]])

def corte(a, b, paso=.09, ruido=.05):
    """Linea de rasgadura entre dos puntos."""
    a, b = Vector(a), Vector(b); d = b-a; n = max(3, int(d.length/paso)); t = Vector((-d.y, d.x)).normalized()
    deriva, pts = 0, []
    for i in range(n+1):
        deriva = deriva*.82 + random.uniform(-ruido, ruido)
        pts.append(tuple(a + d*i/n + t*deriva))
    return LineString(pts)

def rasgar(poli, cortes):
    partes = [poli]
    for c in cortes:
        partes = [g for p in partes for g in split(p, c).geoms]
    return [p for p in partes if p.area > .02]

def papel_roto(img, caja, cortes, ajustes, z=.12, borde=.045, giro=0):
    """Imagen rasgada y vuelta a armar: papel claro debajo, impresion encima."""
    blanco = material("papel", (236, 231, 220), rug=.9); foto = material("foto", imagen=img, rug=.6)
    for i, p in enumerate(rasgar(box(*caja), cortes)):
        g, mx, my, dz = ajustes[i % len(ajustes)]
        p = affinity.scale(p, .996, .996)
        lamina("base", p, caja, blanco, z+dz, g, (mx, my))
        q = p.buffer(-borde)
        if q.geom_type != "Polygon": q = max(q.geoms, key=lambda k: k.area)
        # el recorte cambia el centro: compensar el giro alrededor del centro del trozo
        c0, c1 = Vector(p.centroid.coords[0]), Vector(q.centroid.coords[0]); d = c1-c0
        a = math.radians(g); dd = Vector((d.x*math.cos(a)-d.y*math.sin(a), d.x*math.sin(a)+d.y*math.cos(a)))-d
        lamina("imp", q, caja, foto, z+dz+.012, g, (mx+dd.x, my+dd.y), .004)

def cinta(x, y, largo, ancho, giro, z=.24, color=(232, 214, 160)):
    m = material("cinta", color, rug=.3, alfa=.62)
    n = 9; izq = [(-largo/2+(.05 if i % 2 else 0), -ancho/2+ancho*i/n) for i in range(n+1)]
    der = [(largo/2-(.05 if i % 2 else 0), ancho/2-ancho*i/n) for i in range(n+1)]
    p = affinity.translate(Polygon(izq+der), x, y)
    lamina("cinta", p, p.bounds, m, z, giro, grosor=.004)

def chinche(x, y, z=.2, r=.13, color=(200, 24, 24)):
    m = material("chinche", color, rug=.22)
    for rad, alto, zz in ((r, .05, z), (r*.62, .2, z+.1), (r*.95, .06, z+.22)):
        bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=alto, location=(x, y, zz), vertices=40)
        o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle()
        b = o.modifiers.new("b", "BEVEL"); b.width = .018; b.segments = 3

def hilo(pts, r=.028):
    c = bpy.data.curves.new("hilo", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3
    s = c.splines.new("POLY"); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("hilo", c); esc.collection.objects.link(o)
    c.materials.append(material("hilo", (196, 22, 22), rug=.7))

def luz(pos, hacia, energia, color, angulo=50, suave=.6, radio=1.2):
    d = bpy.data.lights.new("l", "SPOT"); d.energy = energia; d.color = color
    d.spot_size = math.radians(angulo); d.spot_blend = suave; d.shadow_soft_size = radio
    o = bpy.data.objects.new("l", d); o.location = pos; esc.collection.objects.link(o)
    o.rotation_euler = (Vector(hacia)-Vector(pos)).to_track_quat("-Z", "Y").to_euler()

def polaroid(nombre, x, y, giro, ancho=2.5, brillo=1.6, recorte=.5):
    im = Image.open(f"{FONDOS}/{nombre}.jpg").convert("RGB"); w, h = im.size
    y0 = int((h-w)*recorte); im = im.crop((0, y0, w, y0+w)).resize((620, 620), Image.LANCZOS)
    im = im.point(lambda v: min(255, int(255*(v/255)**(1/brillo))))
    hoja = Image.new("RGB", (700, 820), (232, 226, 212)); hoja.paste(im, (40, 40))
    f = f"{TMP}/{nombre}.png"; hoja.save(f)
    alto = ancho*820/700; p = box(x-ancho/2, y-alto/2, x+ancho/2, y+alto/2)
    lamina(nombre, p, p.bounds, material(nombre, imagen=f, rug=.45), .07, giro)
    a = math.radians(giro); r = alto/2-.13
    return (x-math.sin(a)*r, y+math.cos(a)*r)

def silueta(lado=1400):
    """Busto anonimo de cabeza algo cuadrada, como los personajes del canal."""
    im = Image.new("RGB", (lado, lado), DORADO)
    halo = Image.new("L", (lado, lado), 0); ImageDraw.Draw(halo).ellipse((150, 60, 1250, 1160), fill=255)
    im = Image.composite(Image.new("RGB", im.size, (255, 217, 118)), Image.new("RGB", im.size, (226, 160, 48)), halo.filter(ImageFilter.GaussianBlur(170)))
    d = ImageDraw.Draw(im); T = TINTA
    d.rounded_rectangle((452, 250, 948, 860), 190, fill=T)          # cabeza
    d.rounded_rectangle((418, 500, 470, 640), 26, fill=T); d.rounded_rectangle((930, 500, 982, 640), 26, fill=T)
    d.rectangle((575, 780, 825, 1010), fill=T)                      # cuello
    d.rounded_rectangle((235, 950, 1165, 1700), 210, fill=T)        # hombros
    f = f"{TMP}/silueta.png"; im.save(f); return f

def titulo():
    W, H = 1480, 392
    im = Image.new("RGB", (W, H), PAPEL); d = ImageDraw.Draw(im)
    g = lambda s, n="SemiBold": ImageFont.truetype(f"{FUENTES}/Oswald-{n}.ttf", s)
    def centrado(txt, y, f, col, sep=0):
        an = [d.textlength(c, font=f) for c in txt]; x = (W-sum(an)-sep*(len(txt)-1))/2
        for c, a in zip(txt, an): d.text((x, y), c, font=f, fill=col, anchor="ls"); x += a+sep
    centrado("CASO", 104, g(76), (176, 24, 24), 26)
    centrado("RECONSTRUIDO", 304, g(214), TINTA, 6)
    centrado("CASOS REALES DE ARGENTINA, EN 3D", 362, g(38, "Medium"), (70, 64, 56), 5)
    f = f"{TMP}/titulo.png"; im.save(f); return f

bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(corcho())
w = bpy.data.worlds.new("w"); esc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .07, .11, 1)

if MODO == "perfil":
    ANCHO, ALTO = 1600, 1600   # con escala .5 sale a 800, como la entregada
    L = 8.4; caja = (-L, -L, L, L)
    cortes = [corte((-9, 2.6), (9, -.9), .2, .13), corte((1.4, 9), (-1.9, -9), .2, .13)]
    papel_roto(silueta(), caja, cortes, [(1.6, -.14, .14, .0), (-1.6, .16, .16, .09), (1.2, -.14, -.12, .05), (-1.0, .14, -.12, .02)], borde=.13)
    cinta(-4.75, 1.8, 1.1, 3.0, -12, z=.36); cinta(4.75, .05, 1.1, 3.0, 8, z=.36)
    chinche(.75, 6.0, .3, .5)
    luz((-7, 9, 17), (0, 0, 0), 9000, (1, .93, .82), 65, .8, 1.0)
else:
    ANCHO, ALTO = 2560, 1440
    P = [("callejon_noche_general", -11.35, -.1, 4, .62), ("ruta_noche_general", -8.75, .1, -5, .62),
         ("sala_interrogatorio_general", 8.75, .05, 5, .6), ("calle_barrio_noche_general", 11.4, -.1, -4, .55)]
    A = [("bosque_atardecer_general", -10.2, 4.6, -6, .5), ("juzgado_noche_general", -5.2, 5.0, 4, .5),
         ("pasillo_edificio_noche_general", .3, 4.9, -3, .6), ("estacion_servicio_noche_general", 5.6, 4.8, 5, .6),
         ("cementerio_noche_general", 10.4, 4.7, -4, .6), ("laboratorio_noche_general", -9.9, -4.8, 5, .55),
         ("interior_auto_noche_general", -4.7, -4.7, -4, .5), ("expediente_general", .4, -4.9, 3, .3),
         ("oficina_policial_noche_general", 5.3, -4.7, -5, .5), ("pasillo_hospital_noche_general", 10.1, -4.8, 4, .5)]
    pines = [polaroid(n, x, y, g, 2.45, 2.5, r) for n, x, y, g, r in P]
    otros = [polaroid(n, x, y, g, 2.9, 2.3, r) for n, x, y, g, r in A]
    for p in pines+otros: chinche(*p, .12)
    z = .27
    v = lambda p: (*p, z)
    hilo([(-13.5, .4, z), v(pines[0]), v(pines[1]), (-6.4, .5, .05), (6.4, .5, .05), v(pines[2]), v(pines[3]), (13.5, .5, z)])
    hilo([v(otros[0]), v(pines[1]), v(otros[1]), v(otros[2]), v(otros[3]), v(pines[2]), v(otros[4])], .024)
    hilo([v(otros[5]), v(otros[6]), v(otros[7]), v(otros[8]), v(otros[9])], .024)
    caja = (-7.4, -1.96, 7.4, 1.96)
    cortes = [corte((-3.5, 3), (-4.1, -3)), quebrada((.05, 3), (.0, .85), (.27, .6), (.27, -1.1), (.0, -1.35), (-.05, -3)), corte((4.75, 3), (4.2, -3))]
    papel_roto(titulo(), caja, cortes, [(.7, -.06, .0, 0), (-.5, -.02, .05, .03), (.5, .03, -.04, .01), (-.8, .08, .03, .04)], borde=.03, z=.16)
    for x, y, g in ((-3.55, 1.72, 4), (-4.12, -1.8, -5), (.05, 1.8, -4), (-.02, -1.84, 5), (4.65, 1.72, 5), (4.22, -1.8, -4)):
        cinta(x, y, 1.15, .4, g, .26)
    luz((0, 9, 17), (0, -.2, 0), 11000, (1, .9, .74), 66, 1, 1.0)
    luz((-14, 5, 12), (-10, 0, 0), 1500, (1, .85, .65), 60, 1, 1.0); luz((14, 5, 12), (10, 0, 0), 1500, (1, .85, .65), 60, 1, 1.0)

cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = max(ANCHO, ALTO)/100
o = bpy.data.objects.new("c", cam); o.location = (0, 0, 30); esc.collection.objects.link(o); esc.camera = o
if MODO == "perfil": cam.ortho_scale = 14.2
r = esc.render; r.engine = "CYCLES"; esc.cycles.device = "CPU"; esc.cycles.samples = MUESTRAS
esc.cycles.use_denoising = True; esc.cycles.max_bounces = 5
r.resolution_x, r.resolution_y, r.resolution_percentage = ANCHO, ALTO, int(100*ESCALA)
esc.view_settings.view_transform = "Standard"
r.image_settings.file_format = "PNG"; r.filepath = os.path.abspath(SALIDA)
bpy.ops.render.render(write_still=True)
