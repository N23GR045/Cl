# Maratón IA Visual 2026-12-11 · Bloque 2 — Hoja de personaje (Natural Life RP)
# Personaje original «Rita, la de la grúa»: maqueta 3D que fija proporciones, vestuario y señas.
# Uso: python3 m7-personaje.py <salida> <modo>
#   modo = hoja      -> vistas frontal, 3/4, perfil y espalda con luz plana + primeros planos
#   modo = dura      -> mismas vistas con luz lateral dura (antiejemplo)
#   modo = escenas   -> el mismo personaje en taller, calle de noche y cafetería (+ máscaras)
import bpy, math, sys, os
from mathutils import Vector
out, modo = sys.argv[-2], sys.argv[-1]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.exposure = -0.6
MATS = {}
def mat(name, col, rough=0.6, metal=0.0, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    MATS[name] = (m, col); return m
def obj_set(o, m, smooth=True):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
PIEL = mat('piel', (0.62, 0.40, 0.29), 0.5)
PELO = mat('pelo', (0.035, 0.025, 0.02), 0.7)
PANUELO = mat('panuelo', (0.95, 0.66, 0.05), 0.55)     # pañuelo amarillo = ancla 1
MONO = mat('mono', (0.20, 0.23, 0.11), 0.8)            # mono verde oliva = ancla 2
FRANJA = mat('franja', (0.95, 0.35, 0.05), 0.35)       # franja naranja reflectante = ancla 3
BOTA = mat('bota', (0.22, 0.12, 0.06), 0.65)
TRAPO = mat('trapo', (0.70, 0.06, 0.05), 0.8)          # trapo rojo en el bolsillo = ancla 4
OJO = mat('ojo', (0.02, 0.02, 0.02), 0.2)
METAL = mat('metal', (0.6, 0.6, 0.62), 0.3, 1.0)
CICATRIZ = mat('cicatriz', (0.80, 0.55, 0.47), 0.4)

def esfera(loc, esc, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, location=loc)
    o = bpy.context.object; o.scale = esc; return obj_set(o, m)
def cil(a, b, r, m, r2=None):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=r2 if r2 else r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    bev = o.modifiers.new('b', 'BEVEL'); bev.width = min(r, r2 or r) * 0.4; bev.segments = 3
    return obj_set(o, m)
def caja(loc, dim, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (dim[0]/2, dim[1]/2, dim[2]/2)
    bev = o.modifiers.new('b', 'BEVEL'); bev.width = min(dim) * 0.25; bev.segments = 3
    return obj_set(o, m, False)

def personaje():
    piezas = []
    A = piezas.append
    # piernas (mono) y botas
    for s in (-1, 1):
        A(cil((0.11*s, 0, 0.12), (0.10*s, 0, 0.86), 0.075, MONO, 0.085))
        A(caja((0.11*s, -0.04, 0.06), (0.13, 0.27, 0.12), BOTA))
        A(cil((0.11*s, 0, 0.12), (0.11*s, 0, 0.22), 0.082, BOTA))
    # torso del mono, cintura y peto
    A(cil((0, 0, 0.84), (0, 0, 1.34), 0.15, MONO, 0.17))
    A(esfera((0, 0, 1.34), (0.18, 0.12, 0.08), MONO))
    A(caja((0, -0.155, 1.18), (0.20, 0.03, 0.18), MONO))                      # bolsillo del peto
    A(caja((0, 0.135, 0.98), (0.34, 0.03, 0.05), FRANJA))                     # franja trasera
    A(caja((0, 0.135, 1.12), (0.34, 0.03, 0.05), FRANJA))
    A(caja((0.09, 0.155, 0.80), (0.09, 0.03, 0.14), TRAPO, (0, 0, 0.25)))     # trapo bolsillo trasero derecho
    A(caja((-0.13, -0.135, 1.08), (0.03, 0.03, 0.16), METAL, (0, 0, 0)))      # llave en el bolsillo lateral izq
    # brazos: hombro y codo con manga, antebrazo remangado (piel), puño de la manga
    for s in (-1, 1):
        A(cil((0.21*s, 0, 1.33), (0.27*s, 0.02, 1.06), 0.06, MONO, 0.055))
        A(cil((0.27*s, 0.02, 1.07), (0.30*s, -0.04, 1.03), 0.063, MONO))       # manga remangada
        A(cil((0.30*s, -0.04, 1.03), (0.32*s, -0.06, 0.80), 0.042, PIEL, 0.036))
        A(esfera((0.325*s, -0.065, 0.75), (0.045, 0.035, 0.06), PIEL))
    # cuello y cabeza
    A(cil((0, 0, 1.38), (0, 0, 1.47), 0.05, PIEL))
    A(esfera((0, -0.01, 1.57), (0.095, 0.105, 0.125), PIEL))
    A(esfera((-0.035, -0.105, 1.585), (0.012, 0.008, 0.012), OJO, 12))
    A(esfera((0.035, -0.105, 1.585), (0.012, 0.008, 0.012), OJO, 12))
    A(esfera((0, -0.112, 1.55), (0.014, 0.02, 0.02), PIEL, 12))               # nariz
    A(caja((-0.045, -0.103, 1.612), (0.004, 0.004, 0.03), CICATRIZ, (0, 0.5, 0)))  # cicatriz ceja izq = ancla 5
    # pelo rizado corto: racimo de bolitas detrás y a los lados
    import random; random.seed(3)
    for i in range(90):
        th = random.uniform(0, 2*math.pi); ph = random.uniform(0.15, 1.35 if math.sin(th) < 0.2 else 2.15)
        x = 0.105*math.sin(ph)*math.cos(th); y = 0.105*math.sin(ph)*math.sin(th) + 0.012; z = 1.60 + 0.12*math.cos(ph)
        if y < -0.05 and z < 1.66: continue
        A(esfera((x, y, z), (0.034, 0.034, 0.034), PELO, 16))
    # pañuelo amarillo: cinta sobre la frente con nudo detrás
    bpy.ops.mesh.primitive_torus_add(major_radius=0.104, minor_radius=0.022, location=(0, 0, 1.655))
    t = bpy.context.object; t.scale = (1.0, 1.08, 0.9); obj_set(t, PANUELO); A(t)
    A(esfera((0, 0.115, 1.655), (0.03, 0.025, 0.025), PANUELO, 12))
    A(cil((0.0, 0.12, 1.65), (0.03, 0.15, 1.58), 0.012, PANUELO, 0.004))
    return piezas

pers = personaje()
for o in pers: o.pass_index = 0

def camara(ang, dist=3.2, alto=0.92, orto=2.0, lente=None, mira=(0, 0, 0.9)):
    cam = bpy.data.cameras.new('c')
    if orto: cam.type = 'ORTHO'; cam.ortho_scale = orto
    else: cam.lens = lente
    co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    a = math.radians(ang)
    co.location = (dist*math.sin(a), -dist*math.cos(a), alto)
    co.rotation_mode = 'QUATERNION'
    co.rotation_quaternion = (Vector(mira) - co.location).to_track_quat('-Z', 'Y')
    sc.camera = co; return co

def mundo(col, fuerza):
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = fuerza
    sc.world = w
def luz(tipo, loc, energia, col=(1, 1, 1), tam=1.0, mira=(0, 0, 1.0)):
    l = bpy.data.lights.new('l', tipo); l.energy = energia; l.color = col
    if tipo == 'AREA': l.size = tam
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y')
    return o
def suelo(col, rough=0.8, tam=30):
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, 0)); p = bpy.context.object
    p.data.materials.append(mat('suelo', col, rough)); return p
def render(nombre, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(out, nombre); bpy.ops.render.render(write_still=True)

if modo in ('hoja', 'dura'):
    # fondo gris cálido infinito
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); f = bpy.context.object
    f.data.materials.append(mat('fondo', (0.42, 0.40, 0.37), 0.9))
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 10), rotation=(math.radians(90), 0, 0)); f2 = bpy.context.object
    f2.data.materials.append(MATS['fondo'][0])
    if modo == 'hoja':
        mundo((0.9, 0.9, 0.9), 0.6)
        luz('AREA', (0, -4, 2.2), 700, tam=5); luz('AREA', (0, 4, 2.2), 350, tam=5); luz('AREA', (0, 0, 5), 300, tam=5)
    else:
        mundo((0.9, 0.9, 0.9), 0.05)
        luz('AREA', (-3.5, -1.0, 2.2), 900, tam=0.4)
    for ang, n in ((0, 'frente'), (35, 'tresq'), (90, 'perfil'), (180, 'espalda')):
        for o in list(sc.objects):
            if o.type == 'CAMERA': bpy.data.objects.remove(o)
        camara(ang); render(f'{modo}-{n}.png', 420, 840)
    if modo == 'hoja':
        for ang, n in ((0, 'cara-frente'), (35, 'cara-tresq'), (180, 'cara-nuca')):
            for o in list(sc.objects):
                if o.type == 'CAMERA': bpy.data.objects.remove(o)
            camara(ang, alto=1.6, orto=0.42, mira=(0, 0, 1.6)); render(f'hoja-{n}.png', 420, 420)

if modo == 'escenas':
    # tres escenas del servidor; una carta gris neutra (18 %) en cada una para equilibrar el blanco
    escenas = {
        'taller':   dict(mundo=((0.55, 0.65, 0.75), 0.25), suelo=(0.18, 0.18, 0.19),
                         luces=[('AREA', (0, -1.5, 3.2), 600, (0.80, 0.92, 1.0), 2.0), ('AREA', (2.5, -2, 1.5), 150, (0.8, 0.9, 1.0), 2.0)],
                         cam=(25, 4.2, 1.15, None, 38)),
        'noche':    dict(mundo=((0.10, 0.14, 0.30), 0.12), suelo=(0.05, 0.05, 0.06),
                         luces=[('POINT', (-1.0, -1.0, 2.6), 1400, (1.0, 0.62, 0.25), 0), ('AREA', (2.0, 1.0, 1.6), 260, (0.4, 0.55, 1.0), 1.0)],
                         cam=(-15, 4.2, 1.1, None, 38)),
        'cafeteria': dict(mundo=((1.0, 0.85, 0.65), 0.3), suelo=(0.35, 0.22, 0.13),
                         luces=[('AREA', (-2.0, -2.0, 2.4), 500, (1.0, 0.82, 0.60), 2.5), ('AREA', (2.0, -1.0, 2.0), 160, (1.0, 0.9, 0.75), 1.5)],
                         cam=(10, 4.0, 1.2, None, 40)),
    }
    import json
    solo = os.environ.get('SOLO')
    for nombre, e in escenas.items():
        if solo and nombre != solo: continue
        for o in list(sc.objects):
            if o not in pers: bpy.data.objects.remove(o)
        mundo(*e['mundo']); suelo(e['suelo'])
        # decorado mínimo por escena
        if nombre == 'taller':
            caja((-1.6, 1.2, 0.5), (1.2, 0.5, 1.0), mat('banco', (0.45, 0.10, 0.08), 0.5))
            cil((1.4, 1.0, 0.0), (1.4, 1.0, 2.6), 0.08, METAL); cil((-0.2, 2.2, 0.0), (-0.2, 2.2, 2.6), 0.08, METAL)
            bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 2.8, 3), rotation=(math.radians(90), 0, 0))
            bpy.context.object.data.materials.append(mat('pared', (0.55, 0.56, 0.54), 0.9))
        if nombre == 'noche':
            for x in (-3.0, 3.0):
                caja((x*1.3, 5.0, 2.0), (2.6, 2.0, 4.0), mat('fachada', (0.22, 0.12, 0.09), 0.85))
            cil((-1.2, -0.8, 0), (-1.2, -0.8, 3.0), 0.04, METAL)
        if nombre == 'cafeteria':
            cil((1.1, 0.4, 0), (1.1, 0.4, 0.75), 0.04, METAL); cil((1.1, 0.4, 0.75), (1.1, 0.4, 0.78), 0.4, mat('mesa', (0.30, 0.17, 0.08), 0.4))
            bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 2.5, 3), rotation=(math.radians(90), 0, 0))
            bpy.context.object.data.materials.append(mat('papel', (0.62, 0.52, 0.40), 0.9))
        carta = caja((-0.55, -0.35, 0.9), (0.18, 0.02, 0.24), mat('gris18', (0.18, 0.18, 0.18), 0.95), (0, 0, math.radians(-15)))
        for (t, loc, en, col, tam) in e['luces']: luz(t, loc, en, col, tam)
        a, d, h, _, lens = e['cam']; camara(a, d, h, orto=0, lente=lens, mira=(0, 0, 0.95))
        sc.cycles.samples = 48; sc.cycles.use_denoising = True
        render(f'escena-{nombre}.png', 720, 900)
        # máscaras: mono (1) y carta gris (2) con emisión plana, sin luz
        guard = {}
        for o in sc.objects:
            if o.type != 'MESH': continue
            guard[o.name] = [s.material for s in o.material_slots]
            n = o.material_slots[0].material.name if o.material_slots else ''
            col = (1, 0, 0) if n.startswith('mono') else ((0, 1, 0) if n.startswith('gris18') else (0, 0, 0))
            em = bpy.data.materials.new('m'); em.use_nodes = True; nt = em.node_tree
            for nd in list(nt.nodes): nt.nodes.remove(nd)
            e1 = nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value = (*col, 1)
            o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e1.outputs[0], o2.inputs[0])
            o.material_slots[0].material = em
        w0 = sc.world; mundo((0, 0, 0), 0)
        sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01
        render(f'mascara-{nombre}.png', 720, 900)
        sc.render.filter_size = 1.5
        for o in sc.objects:
            if o.name in guard: o.material_slots[0].material = guard[o.name][0]
        sc.world = w0
print('ok', modo)
