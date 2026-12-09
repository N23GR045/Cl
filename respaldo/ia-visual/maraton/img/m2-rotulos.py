# IA Visual · Maratón 2026-12-09 · Bloque 2 — Texto dentro de la imagen.
# Blender 5.x por bpy, Cycles CPU. El texto es geometría: se escribe una vez y sale perfecto.
# Uso: python3 rotulos.py OUTDIR [escena ...]   escenas: neon, placa, cafeteria, gasolinera, taller
import bpy, math, sys, os
from mathutils import Vector

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
QUE = sys.argv[2:] or ['neon', 'placa', 'cafeteria', 'gasolinera', 'taller']
F_SANS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_BLACK = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
F_SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
F_COND = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'


def base(w=960, h=600, samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    return sc


def mat(name, rgb, rough=.6, metal=0.0, emit=None, strength=0.0, noise=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    if noise:  # variación de rugosidad: quita el aspecto plástico
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 18
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['To Min'].default_value = max(0, rough - noise)
        r.inputs['To Max'].default_value = min(1, rough + noise)
        nt.links.new(n.outputs['Fac'], r.inputs['Value'])
        nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
        c = nt.nodes.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value = 6
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        mix.inputs['Factor'].default_value = noise
        mix.inputs['A'].default_value = (*rgb, 1)
        mix.inputs['B'].default_value = (rgb[0] * .55, rgb[1] * .5, rgb[2] * .45, 1)
        nt.links.new(c.outputs['Fac'], mix.inputs['Factor'])
        nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m


def caja(name, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new('bisel', 'BEVEL'); bev.width = .012; bev.segments = 2
    return o


def texto(body, font, size, loc, m, extrude=.01, align='CENTER', rot=(math.pi / 2, 0, 0), spacing=1.0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body
    cu.font = bpy.data.fonts.load(font); cu.size = size
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude
    cu.space_character = spacing; cu.bevel_depth = extrude * .25
    o = bpy.data.objects.new('txt', cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    return o


def camara(loc, mira, lens=35):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens
    c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = c


def mundo(rgb, strength):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*rgb, 1); bg.inputs['Strength'].default_value = strength


def luz(kind, loc, energy, rgb, rot=None, size=1.0):
    ld = bpy.data.lights.new('l', kind); ld.energy = energy; ld.color = rgb
    if kind == 'AREA': ld.size = size
    if kind == 'SUN': ld.angle = math.radians(2)
    o = bpy.data.objects.new('l', ld); bpy.context.collection.objects.link(o)
    o.location = loc
    if rot: o.rotation_euler = [math.radians(a) for a in rot]
    return o


def render(nombre):
    bpy.context.scene.render.filepath = os.path.join(OUT, nombre + '.jpg')
    bpy.ops.render.render(write_still=True); print('OK', nombre)


# ---------- Pieza 1A: neón «ABIERTO 24H» de noche, suelo mojado ----------
def neon():
    base(800, 1000, 48)
    mundo((0.01, 0.012, 0.02), 1)
    pared = mat('pared', (.16, .15, .15), .85, noise=.25)
    caja('pared', (0, .1, 1.6), (6, .2, 4.4), pared)
    suelo = mat('asfalto', (.03, .03, .035), .08, noise=.35)  # rugosidad baja = mojado
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, -4, 0)); bpy.context.object.data.materials.append(suelo)
    marco = mat('marco', (.05, .05, .05), .35, metal=.8)
    caja('puerta', (0, -.02, .95), (1.3, .06, 1.9), mat('vidrio', (.02, .03, .04), .05))
    caja('marcoP', (0, -.01, .95), (1.42, .04, 2.0), marco)
    tubo = mat('neon', (1, .08, .06), .3, emit=(1, .07, .05), strength=28)
    texto('ABIERTO 24H', F_SANS, .42, (0, -.06, 2.55), tubo, extrude=.018, spacing=1.05)
    caja('soporte', (0, -.0, 2.55), (2.9, .03, .62), mat('placa', (.02, .02, .02), .4))
    luz('AREA', (0, -.6, 2.55), 140, (1, .15, .1), rot=(90, 0, 0), size=2.6)
    luz('AREA', (-3, -3, 4), 25, (.4, .55, 1), rot=(55, 0, -40), size=3)  # luz de calle fría
    camara((.9, -6.2, 1.25), (0, 0, 1.9), 40)
    render('m2-neon-abierto24h')


# ---------- Pieza 1B: placa esmaltada SIN texto (plancha para componer después) ----------
def placa():
    base(960, 720, 48)
    mundo((.55, .6, .68), .9)
    ladrillo = mat('ladrillo', (.36, .14, .09), .9, noise=.3)
    caja('muro', (0, .12, 1.5), (5, .2, 3), ladrillo)
    esmalte = mat('esmalte', (.02, .09, .32), .25, noise=.22)
    caja('placa', (0, 0, 1.55), (2.4, .03, 1.2), esmalte)
    tornillo = mat('tornillo', (.35, .2, .1), .5, metal=.9)
    for x in (-1.1, 1.1):
        for z in (1.03, 2.07):
            bpy.ops.mesh.primitive_cylinder_add(radius=.035, depth=.03, location=(x, -.025, z), rotation=(math.pi / 2, 0, 0))
            bpy.context.object.data.materials.append(tornillo)
    luz('SUN', (0, -3, 5), 2.2, (1, .97, .92), rot=(55, 0, 15))
    camara((-.9, -4.2, 1.45), (0, 0, 1.55), 50)
    render('m2-placa-vacia')


# ---------- Pieza 2: serie coherente de rótulos para Natural Life RP ----------
# Style DNA fijo: hora dorada (sol 12° ámbar), cielo turquesa, misma cámara 35 mm a 1,6 m,
# misma fachada base; solo cambian material de fachada, texto y un elemento propio.
def fachada(rgb_fachada, rotulo, font, size, color_txt, fondo_rotulo, extra, nombre, spacing=1.0):
    base(960, 600, 40)
    mundo((.25, .55, .6), .35)
    caja('acera', (0, -1, -.05), (14, 4, .1), mat('acera', (.42, .4, .37), .8, noise=.3))
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, -8, -.1)); bpy.context.object.data.materials.append(mat('asfalto', (.06, .06, .065), .6, noise=.2))
    caja('fachada', (0, .3, 2.2), (7, .6, 4.4), mat('fachada', rgb_fachada, .8, noise=.25))
    caja('escaparate', (-1.2, -.02, 1.25), (3, .05, 1.9), mat('vidrio', (.015, .02, .025), .04, emit=(1, .6, .3), strength=.12))
    caja('puerta', (1.9, -.02, 1.1), (1.1, .05, 2.2), mat('puerta', (.1, .06, .04), .5))
    caja('rotulo', (0, -.05, 3.35), (5.2, .12, .9), mat('fondo', fondo_rotulo, .4, noise=.15))
    texto(rotulo, font, size, (0, -.13, 3.35), mat('letras', color_txt, .35, emit=color_txt, strength=.4), extrude=.025, spacing=spacing)
    caja('vecinoI', (-5.6, .9, 1.7), (4, .6, 3.4), mat('vI', (.6, .5, .42), .85, noise=.25))
    caja('vecinoD', (5.9, 1.2, 2.6), (4, .6, 5.2), mat('vD', (.5, .52, .5), .85, noise=.25))
    extra()
    luz('SUN', (0, -5, 5), 4.5, (1, .66, .38), rot=(76, 0, -62))
    luz('AREA', (0, -6, 3), 14, (.45, .75, .85), rot=(80, 0, 0), size=8)  # relleno frío del cielo
    camara((-3.2, -9.8, 1.6), (.9, 0, 2.2), 30)
    render(nombre)


def cafeteria():
    def extra():
        for i in range(5):  # toldo a rayas
            c = (.75, .12, .1) if i % 2 == 0 else (.92, .88, .8)
            caja('toldo%d' % i, (-2.4 + i * .6 + .3 - .6, -.45, 2.65), (.6, .9, .08), mat('t%d' % i, c, .8))
        texto('DESAYUNOS · MENÚ DEL DÍA', F_COND, .17, (-1.2, -.06, 1.95), mat('vinilo', (.95, .92, .85), .5), extrude=.002)
    fachada((.78, .66, .5), 'CAFETERÍA LA PARADA', F_SERIF, .5, (.97, .9, .75), (.08, .2, .18), extra, 'm2-nlrp-cafeteria')


def gasolinera():
    def extra():
        caja('poste', (3.9, -.6, 1.6), (.18, .18, 3.2), mat('poste', (.25, .25, .27), .4, metal=.7))
        caja('panel', (3.9, -.75, 2.6), (1.5, .1, 1.3), mat('panel', (.015, .015, .015), .3))
        ama = mat('led', (1, .78, .25), .3, emit=(1, .75, .2), strength=6)
        texto('SIN PLOMO  1,59', F_COND, .19, (3.9, -.81, 2.85), ama, extrude=.004)
        texto('DIÉSEL      1,49', F_COND, .19, (3.9, -.81, 2.45), ama, extrude=.004)
    fachada((.86, .84, .8), 'GASOLINERA NORTE', F_BLACK, .52, (.05, .18, .4), (.95, .78, .2), extra, 'm2-nlrp-gasolinera', spacing=1.05)


def taller():
    def extra():
        caja('persiana', (-1.2, -.04, 1.25), (3.05, .04, 1.95), mat('persiana', (.5, .52, .55), .45, metal=.6, noise=.2))
        for i in range(12):
            caja('lama%d' % i, (-1.2, -.07, .35 + i * .16), (3.0, .01, .02), mat('lama', (.3, .31, .33), .5, metal=.6))
        texto('ABIERTO DE 8 A 20 H', F_COND, .095, (1.9, -.08, 1.7), mat('vin', (.95, .95, .95), .5), extrude=.002)
    fachada((.55, .58, .62), 'TALLER MECÁNICO RUBIO', F_COND, .5, (1, 1, 1), (.65, .08, .06), extra, 'm2-nlrp-taller')


for q in QUE:
    globals()[q]()
