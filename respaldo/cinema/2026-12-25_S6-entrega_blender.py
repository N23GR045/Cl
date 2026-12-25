# CINEMA S6 Entrega (desde el Laboratorio) · · Portal scroll · Blender 5.3 (bpy)
# Dos escenas con luz horneada en colores de vértice (sin texturas):
#   cuarto.glb  · el cuarto del jugador, de noche, con el monitor encendido
#   ciudad.glb  · la calle de Natural Life con dos capas de luz: «base» y «neon»
# Uso: python3 portal.py cuarto|ciudad|poster  [muestras]
# Ejes Blender: X derecha, Y hacia dentro (la cámara avanza en +Y), Z arriba.
import bpy, bmesh, math, sys, random, os
OUT=os.getcwd()+'/'
from mathutils import Vector
MODE = sys.argv[1]; SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 48
random.seed(18)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; R = sc.render
R.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2
sc.view_settings.view_transform = 'Standard'
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True
bgn = W.node_tree.nodes['Background']

def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

MATS = {}
def mat(n, c, r=.8, e=None, s=0.0):
    M = bpy.data.materials.new(n); M.use_nodes = True
    b = M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    if e:
        b.inputs['Emission Color'].default_value = (*e, 1); b.inputs['Emission Strength'].default_value = s
    M['s'] = s; MATS[n] = M; return M

def set_emit(names, on):
    for n, M in MATS.items():
        if n in names:
            M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = M['s'] if on else 0.0

# --- geometría: rejillas densas (la luz vive en los vértices) ---
BM = bmesh.new(); MATI = {}
def mi(M):
    if M.name not in MATI: MATI[M.name] = len(MATI)
    return MATI[M.name]
def grid(o, u, v, M, step):
    """cuadrilátero o + s*u + t*v, subdividido a 'step' metros"""
    o, u, v = Vector(o), Vector(u), Vector(v)
    nu = max(1, round(u.length / step)); nv = max(1, round(v.length / step))
    vs = [[BM.verts.new(o + u * (i / nu) + v * (j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    k = mi(M)
    for i in range(nu):
        for j in range(nv):
            f = BM.faces.new((vs[i][j], vs[i+1][j], vs[i+1][j+1], vs[i][j+1])); f.material_index = k
def box(x0, x1, y0, y1, z0, z1, M, step=.25, skip=()):
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    F = {'-y': ((x0, y0, z0), (dx, 0, 0), (0, 0, dz)), '+y': ((x1, y1, z0), (-dx, 0, 0), (0, 0, dz)),
         '-x': ((x0, y1, z0), (0, -dy, 0), (0, 0, dz)), '+x': ((x1, y0, z0), (0, dy, 0), (0, 0, dz)),
         '+z': ((x0, y0, z1), (dx, 0, 0), (0, dy, 0)), '-z': ((x0, y1, z0), (dx, 0, 0), (0, -dy, 0))}
    for k, (o, u, v) in F.items():
        if k not in skip: grid(o, u, v, M, step)

def finish(name):
    me = bpy.data.meshes.new(name); BM.normal_update(); BM.to_mesh(me)
    for n, i in sorted(MATI.items(), key=lambda t: t[1]): me.materials.append(bpy.data.materials[n])
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

SEP = []  # objetos que three.js trata aparte (pantalla, neones, cartel)
def plane_obj(name, o, u, v, M):
    me = bpy.data.meshes.new(name); o, u, v = Vector(o), Vector(u), Vector(v)
    me.from_pydata([o, o + u, o + u + v, o + v], [], [(0, 1, 2, 3)]); me.materials.append(M)
    uvl = me.uv_layers.new(name='UVMap')
    for li, c in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uvl.data[li].uv = c
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); SEP.append(ob); return ob

def bake(ob, layer):
    if layer not in ob.data.color_attributes:
        ob.data.color_attributes.new(layer, 'FLOAT_COLOR', 'POINT')
    ob.data.color_attributes.active_color = ob.data.color_attributes[layer]
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='COMBINED')

def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_normals=False,
                              export_texcoords=False, export_materials='NONE', export_vertex_color='ACTIVE',
                              export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True,
                              export_yup=True)

def normalize(ob, layers, p=.985, target=1.0):
    """escala todas las capas con el mismo factor para que el percentil p de la capa 0 valga 'target'"""
    import numpy as np
    A = ob.data.color_attributes[layers[0]]; n = len(A.data)
    a = np.zeros(n * 4, dtype=np.float32); A.data.foreach_get('color', a); a = a.reshape(-1, 4)
    L = (a[:, 0] * .2126 + a[:, 1] * .7152 + a[:, 2] * .0722)
    em = {i for n, i in MATI.items() if MATS[n]['s'] > 0}
    mask = np.ones(n, bool)
    for poly in ob.data.polygons:
        if poly.material_index in em:
            for vi in poly.vertices: mask[vi] = False
    L = L[mask]
    f = target / max(1e-4, float(np.quantile(L, p)))
    for ly in layers:
        C = ob.data.color_attributes[ly]; b = np.zeros(n * 4, dtype=np.float32); C.data.foreach_get('color', b)
        b = b.reshape(-1, 4); b[:, :3] = np.clip(b[:, :3] * f, 0, 1); b[:, 3] = 1; C.data.foreach_set('color', b.ravel())
    print('escala', f)
    return f

def cam(name, loc, look, lens=24):
    cd = bpy.data.cameras.new(name); cd.lens = lens; c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    c.location = loc; d = Vector(look) - Vector(loc); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return c

# =====================================================================
if MODE in ('cuarto', 'poster'):
    bgn.inputs[0].default_value = (.05, .03, .11, 1); bgn.inputs[1].default_value = .6
    pared = mat('pared', lin('3a3150'), .9); suelo = mat('suelo', lin('2a2238'), .7)
    techo = mat('techo', lin('1e1830'), .95); mesa = mat('mesa', lin('4a3a55'), .55)
    negro = mat('negro', lin('120e18'), .4); gris = mat('gris', lin('5d5470'), .6)
    tela = mat('tela', lin('2c2140'), .95); taza = mat('taza', lin('d8ccff'), .5)
    pantalla = mat('pantalla', (0, 0, 0), e=lin('b9a2ff'), s=5.5)
    led = mat('led', (0, 0, 0), e=lin('8b3dff'), s=40); teclas = mat('teclas', (0, 0, 0), e=lin('9b6bff'), s=3)
    lampara = mat('lampara', (0, 0, 0), e=lin('ffc46b'), s=9); ventana = mat('ventana', (0, 0, 0), e=lin('4a36a8'), s=5)
    marco = mat('marco', lin('6d28d9'), .5)
    S = .12
    # la pantalla emite solo hacia delante (por detrás quemaba el marco)
    nt = pantalla.node_tree; bsdf = nt.nodes['Principled BSDF']; out = nt.nodes['Material Output']
    geo = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(bsdf.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    grid((-2.2, -2.6, 0), (4.4, 0, 0), (0, 3.6, 0), suelo, .1)                     # suelo
    grid((2.2, 1.0, 0), (-4.4, 0, 0), (0, 0, 2.6), pared, .08)                     # pared del fondo (mira a -Y)
    grid((-2.2, 1.0, 0), (0, -3.6, 0), (0, 0, 2.6), pared, .12)                    # izquierda
    grid((2.2, -2.6, 0), (0, 3.6, 0), (0, 0, 2.6), pared, .12)                     # derecha
    grid((-2.2, 1.0, 2.6), (4.4, 0, 0), (0, -3.6, 0), techo, .15)                  # techo
    # escritorio
    box(-.75, .75, .12, .88, .72, .76, mesa, .05)
    for x in (-.71, .67):
        box(x, x + .04, .16, .84, 0, .72, negro, .1)
    # monitor (pantalla centrada en x=0, z=1.12, cara frontal en y=.598)
    box(-.335, .335, .60, .64, .925, 1.315, negro, .04)
    box(-.04, .04, .64, .68, .78, .95, negro, .04); box(-.16, .16, .55, .72, .76, .775, negro, .04)
    plane_obj('pantalla', (-.31, .598, .945), (.62, 0, 0), (0, 0, .35), pantalla)
    # teclado, ratón, taza, lámpara
    box(-.23, .23, .26, .41, .76, .785, gris, .03); box(-.235, .235, .255, .415, .755, .758, teclas, .03)
    box(.34, .40, .30, .40, .76, .79, gris, .02)
    box(-.52, -.44, .30, .38, .76, .87, taza, .02)
    box(.56, .58, .62, .64, .76, 1.22, negro, .04); box(.50, .64, .55, .70, 1.20, 1.24, negro, .03)
    box(.52, .62, .57, .68, 1.19, 1.20, lampara, .03)
    # tira LED detrás del monitor y estantería
    box(-.6, .6, .97, .99, 1.02, 1.04, led, .05)
    # póster en la pared izquierda del fondo
    box(-1.55, -.95, .975, .995, 1.75, 2.35, marco, .05)
    # ventana a la derecha con la noche de fuera
    grid((2.19, -1.4, .9), (0, 1.3, 0), (0, 0, 1.2), ventana, .1)
    for t in (.0, .65, 1.3):
        box(2.15, 2.2, -1.4 + t - .02, -1.4 + t + .02, .9, 2.1, negro, .05)
    # silla en primer plano
    box(-.42, .02, -.66, -.56, .55, .98, tela, .05); box(-.42, .02, -.66, -.12, .45, .52, tela, .06)
    box(-.23, -.17, -.44, -.34, 0, .45, negro, .08)
    room = finish('cuarto')
    if MODE == 'poster':
        img = bpy.data.images.load(OUT + 'pantalla_tex.png'); nt = pantalla.node_tree; b = nt.nodes['Principled BSDF']
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img; tc = nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(tc.outputs['UV'], ti.inputs['Vector']); nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 2.2
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.3
        c = cam('c', (.42, -1.75, 1.42), (0, .6, 1.08), 26)
        R.resolution_x, R.resolution_y = 864, 1080; sc.cycles.use_denoising = True
        R.filepath = OUT+'poster_cuarto.png'; R.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
    else:
        bake(room, 'base'); normalize(room, ['base'], .97, .30)
        bpy.data.meshes['pantalla'].materials.clear()
        export(OUT+'cuarto.glb', [room] + SEP)

# =====================================================================
if MODE in ('ciudad', 'poster_ciudad'):
    bgn.inputs[0].default_value = (.05, .03, .14, 1); bgn.inputs[1].default_value = .14
    asf = mat('asfalto', lin('16131d'), .3); acera = mat('acera', lin('4a4458'), .8)
    fach = [mat('f%d' % i, lin(h), .85) for i, h in enumerate(('3b3350', '2f2a40', '463c5c', '332b48'))]
    tejado = mat('tejado', lin('1a1626'), .9); negro = mat('negro', lin('0f0c16'), .5)
    linea = mat('linea', lin('c8c0dc'), .5)
    win = [mat('w%d' % i, (0, 0, 0), e=lin(h), s=s) for i, (h, s) in enumerate((('ffc46b', 2.2), ('cfc2ff', 1.8), ('ff9a5c', 1.6), ('9b6bff', 2.4)))]
    farola = mat('farola', (0, 0, 0), e=lin('e6dcff'), s=30)
    neonc = ['9b5cff', 'ffc46b', 'ff5cc8', '7c3aed', 'ffc46b', 'b69cff']
    NEON = [mat('n%d' % i, (0, 0, 0), e=lin(h), s=22) for i, h in enumerate(neonc)]
    cartelM = mat('cartel', (0, 0, 0), e=lin('8b5cf6'), s=2.2)
    WINDOWS = ['w0', 'w1', 'w2', 'w3', 'farola', 'cartel']
    L = 92
    grid((-4, -2, 0), (8, 0, 0), (0, L, 0), asf, .25)                                   # calzada
    for s in (-1, 1):                                                                    # aceras
        x0, x1 = (4, 7.5) if s > 0 else (-7.5, -4)
        box(x0, x1, -2, L - 2, 0, .15, acera, .35, skip=('-z',))
    for y in range(4, 66, 6):                                                            # líneas discontinuas
        grid((-.08, y, .005), (.16, 0, 0), (0, 2.4, 0), linea, .2)
    # edificios a los dos lados (fachada hacia la calle)
    rnd = random.Random(7)
    for s in (-1, 1):
        y = -2
        while y < 70:
            w = rnd.uniform(7, 12); h = rnd.choice((8, 11, 14, 18, 22)); M = rnd.choice(fach)
            xf = 7.5 * s; xb = 19 * s
            front = '-x' if s > 0 else '+x'; back = '+x' if s > 0 else '-x'
            box(min(xf, xb), max(xf, xb), y, y + w - .3, 0, h, M, .45, skip=(back, '-z', '-y', '+y', '+z'))
            box(min(xf, xb), max(xf, xb), y, y + w - .3, 0, h, M, 1.4, skip=(back, '-z', front))
            box(min(xf, xb), max(xf, xb), y - .1, y + w - .2, h, h + .5, tejado, .6, skip=('-z',))
            # ventanas
            for fz in range(1, int(h / 3.2)):
                z = fz * 3.2 + .3
                for wy in range(int((w - 1.5) / 2.3)):
                    yy = y + .9 + wy * 2.3
                    lit = rnd.random() < .42
                    Mw = rnd.choice(win) if lit else negro
                    xw = xf - .02 * s
                    grid((xw, yy, z), (0, 1.3, 0), (0, 0, 1.7), Mw, .45) if s > 0 else grid((xw, yy + 1.3, z), (0, -1.3, 0), (0, 0, 1.7), Mw, .45)
            y += w
    # fondo de la plaza y skyline
    box(-22, 22, 92, 96, 0, 24, fach[1], .8)
    for i in range(9):
        x = -20 + i * 5; z = 6 + (i * 7) % 11
        for fz in range(2, int(z * 3.6 / 3.2)):
            if rnd.random() < .5: grid((x + rnd.uniform(.5, 2.5), 91.98, fz * 3.0), (1.2, 0, 0), (0, 0, 1.6), rnd.choice(win), .5)
    box(-22, -7.5, 70, 92, 0, 16, fach[2], .6, skip=('-z',)); box(7.5, 22, 70, 92, 0, 13, fach[0], .6, skip=('-z',))
    grid((-7.5, 70, 0), (15, 0, 0), (0, 22, 0), acera, .3)
    # farolas cada 14 m, alternas
    for i, y in enumerate(range(6, 70, 14)):
        x = 4.6 if i % 2 else -4.6; d = -1 if x > 0 else 1
        box(x - .07, x + .07, y - .07, y + .07, .15, 6.2, negro, .3)
        box(min(x, x + d * 1.4), max(x, x + d * 1.4), y - .05, y + .05, 6.1, 6.2, negro, .2)
        box(x + d * 1.4 - .25, x + d * 1.4 + .25, y - .12, y + .12, 6.0, 6.08, farola, .1)
    # neones: seis zonas, uno por zona, como objetos aparte (three.js los enciende al pasar)
    NY = [9, 19, 29, 39, 49, 59]
    for i, y in enumerate(NY):
        s = -1 if i % 2 == 0 else 1; x = 7.5 * s - .25 * s
        hz = 3.6 + (i % 3) * .9
        vertical = i in (1, 4)
        if vertical:
            box(x - .06, x + .06, y - .4, y + .4, hz, hz + 3.2, NEON[i], .1)
        else:
            box(x - .06, x + .06, y - 1.6, y + 1.6, hz, hz + .7, NEON[i], .1)
    # cartel de la plaza (cara frontal aparte para la textura de canvas)
    box(-6.6, 6.6, 84.2, 84.6, 2.6, 9.6, negro, .2)
    for x in (-4, 4): box(x - .15, x + .15, 84.6, 84.9, 0, 2.6, negro, .3)
    grid((-6.3, 84.18, 2.9), (12.6, 0, 0), (0, 0, 6.4), cartelM, .3)
    plane_obj('cartel', (-6.3, 84.16, 2.9), (12.6, 0, 0), (0, 0, 6.4), cartelM)
    city = finish('ciudad')
    c = cam('bakecam', (0, -30, 2.2), (0, 40, 1.2), 30)
    sc.render.bake.view_from = 'ACTIVE_CAMERA'
    nnames = ['n%d' % i for i in range(6)]
    set_emit(nnames, False); bake(city, 'base')
    set_emit(nnames, True); set_emit(WINDOWS, False); bgn.inputs[1].default_value = 0
    for M in fach: pass
    bake(city, 'neon')
    # Entrega: segundo horneado de la base desde la plaza (el reflejo del asfalto sigue a la cámara)
    set_emit(nnames, False); set_emit(WINDOWS, True); bgn.inputs[1].default_value = .14
    c2 = cam('bakecam2', (0, 44, 2.6), (0, 92, 4.2), 30)
    bake(city, 'base2')
    normalize(city, ['base', 'neon', 'base2'], .97, .27)
    # los tubos de neón: su propio color (sin quemar a blanco) y casi negros cuando están apagados
    import numpy as np
    me = city.data; idx = {MATI['n%d' % i]: i for i in range(6)}
    B = me.color_attributes['base']; N = me.color_attributes['neon']
    for poly in me.polygons:
        if poly.material_index in idx:
            c = lin(neonc[idx[poly.material_index]])
            for vi in poly.vertices:
                N.data[vi].color = (min(1, c[0] * 1.1 + .08), min(1, c[1] * 1.1 + .08), min(1, c[2] * 1.1 + .08), 1)
                B.data[vi].color = (c[0] * .06, c[1] * .06, c[2] * .06, 1)
                me.color_attributes['base2'].data[vi].color = (c[0] * .06, c[1] * .06, c[2] * .06, 1)
    city.data.color_attributes.active_color = city.data.color_attributes['base']
    bpy.data.meshes['cartel'].materials.clear()
    export(OUT+'ciudad.glb', [city] + SEP)
print('OK', MODE)
