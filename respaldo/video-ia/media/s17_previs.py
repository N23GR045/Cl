# Previs/animatic de «Dieciocho llaves» · sesión 17 · Blender 5.3 por bpy
# Uso: python3 s17_previs.py OUT claves | anim INICIO FIN
import bpy, math, random, sys, os
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s17_partitura import *

OUT = sys.argv[1]; MODE = sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, TOTAL - 1
random.seed(17)

def mat(n, col=(.1,.1,.1), rough=.5, metal=0., emis=None, es=0.):
    m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = es
    return m

def caja(n, loc, dim, m, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = n
    o.scale = (dim[0]/2, dim[1]/2, dim[2]/2); o.data.materials.append(m); return o

def key_emis(m, frames):   # frames: [(f, fuerza)] con interpolación constante
    s = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in frames: s.default_value = v; s.keyframe_insert('default_value', frame=f)
    for fc in m.node_tree.animation_data.action.fcurves if hasattr(m.node_tree.animation_data.action,'fcurves') else []:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def constante(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return
    act = ad.action
    curves = []
    if hasattr(act, 'fcurves'): curves = list(act.fcurves)
    else:
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: curves += list(cb.fcurves)
    for fc in curves:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---------- Mundo y suelo mojado ----------
w = bpy.data.worlds.new('noche'); sc.world = w
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.018, .012, .04, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.7
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(62), 0, math.radians(150)))
luna = bpy.context.object; luna.data.energy = .6; luna.data.color = (.62, .55, 1.); luna.data.angle = .05

M_suelo = mat('asfalto_mojado', (.025,.024,.03), .09)
caja('suelo', (0, 30, -.05), (60, 140, .1), M_suelo)
M_acera = mat('acera', (.06,.058,.066), .45)
for s in (-1, 1): caja(f'acera{s}', (s*5.25, 30, .07), (1.5, 140, .14), M_acera)

# ---------- Edificios y ventanas ----------
M_fach = mat('fachada', (.045,.04,.05), .8)
M_ven = bpy.data.materials.new('ventana'); nt = M_ven.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.01,.01,.015,1); b.inputs['Roughness'].default_value = .15
oi = nt.nodes.new('ShaderNodeObjectInfo'); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
nt.links.new(oi.outputs['Color'], b.inputs['Emission Color']); nt.links.new(oi.outputs['Alpha'], mul.inputs[0])
mul.inputs[1].default_value = 7.; nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
ventanas = []
y = -4.
while y < 66:
    ancho = random.choice((6., 7., 8.))
    for s in (-1, 1):
        alto = random.uniform(9, 24); cx = s*(6 + 4)
        caja(f'edif{s}_{y:.0f}', (cx, y + ancho/2, alto/2), (8, ancho - .6, alto), M_fach)
        for zz in range(4, int(alto) - 1, 3):
            for k in range(int((ancho - 1.6)//2)):
                yy = y + 1.4 + k*2 + .6
                bpy.ops.mesh.primitive_plane_add(size=1, location=(s*5.98, yy, zz + .7), rotation=(0, math.radians(90), 0))
                o = bpy.context.object; o.scale = (1.4, .95, 1); o.data.materials.append(M_ven)
                o.color = (0,0,0,0); ventanas.append(o)
    y += ancho
# Cada ventana se enciende en un clic de la partitura (o al final, en la salida)
random.shuffle(ventanas)
calidos = [(1., .72, .42), (1., .8, .55), (.78, .55, 1.), (.95, .9, .8)]
for i, o in enumerate(ventanas):
    f_on = VENTANAS[i % len(VENTANAS)] if i < len(ventanas)*.8 else int(23.5*T)
    o.color = (0,0,0,0); o.keyframe_insert('color', frame=0)
    o.color = (*random.choice(calidos), random.uniform(.5, 1.)); o.keyframe_insert('color', frame=f_on)
    constante(o)

# Farolas: se encienden con el primer clic
M_far = mat('farola', (.02,.02,.02), .4, emis=(1., .78, .5), es=0.)
for s in (-1, 1):
    for yy in range(0, 64, 12):
        caja(f'poste{s}{yy}', (s*4.9, yy, 2.2), (.12, .12, 4.4), M_acera)
        caja(f'foco{s}{yy}', (s*4.5, yy, 4.4), (.9, .25, .12), M_far)
key_emis(M_far, [(0, 0.), (VENTANAS[0], 9.)]); constante(M_far.node_tree)

# ---------- Coches de bloques ----------
def coche(n, loc, col, techo=None):
    x, y = loc; M = mat(n+'_chapa', col, .25, .0)
    partes = [caja(n+'_base', (x, y, .62), (1.8, 4.3, .7), M), caja(n+'_cab', (x, y + .25, 1.2), (1.6, 2.2, .55), mat(n+'_cristal', (.02,.025,.03), .05))]
    for dx in (-.9, .9):
        for dy in (-1.4, 1.4):
            bpy.ops.mesh.primitive_cylinder_add(radius=.34, depth=.25, location=(x+dx, y+dy, .34), rotation=(0, math.radians(90), 0))
            bpy.context.object.data.materials.append(mat('rueda', (.01,.01,.01), .7))
    return partes

# Taxi (luz verde de libre en el techo)
coche('taxi', (-3.4, 16.5), (.85, .85, .82))
M_libre = mat('libre', (.05,.2,.05), .3, emis=(.25, 1., .35), es=0.)
caja('taxi_libre', (-3.4, 16.95, 1.56), (.5, .16, .14), M_libre)
key_emis(M_libre, [(0, 0.), (7*T + 8, 14.)]); constante(M_libre.node_tree)
M_faro = mat('faros', (.9,.9,.9), .2, emis=(1., .93, .8), es=0.)
for dx in (-.6, .6): caja(f'faro{dx}', (-3.4 + dx, 14.33, .72), (.35, .04, .14), M_faro)
key_emis(M_faro, [(0, 0.), (7*T + 12, 25.)]); constante(M_faro.node_tree)
for dx in (-.6, .6):
    bpy.ops.object.light_add(type='SPOT', location=(-3.4 + dx, 14.2, .72), rotation=(math.radians(95), 0, math.radians(180)))
    L = bpy.context.object; L.data.spot_size = math.radians(50); L.data.color = (1., .92, .8)
    L.data.energy = 0; L.data.keyframe_insert('energy', frame=0); L.data.energy = 220; L.data.keyframe_insert('energy', frame=7*T+12); constante(L.data)

# Patrulla con destellos violeta y azul
coche('patrulla', (2.6, 24.), (.16, .18, .24))
M_a = mat('destello_azul', (.02,.03,.1), .3, emis=(.2, .35, 1.), es=0.)
M_v = mat('destello_violeta', (.06,.02,.1), .3, emis=(.65, .25, 1.), es=0.)
caja('barra_a', (2.25, 24.35, 1.56), (.55, .22, .12), M_a); caja('barra_v', (2.95, 24.35, 1.56), (.55, .22, .12), M_v)
la, lv = [], []
for f in range(9*T + 8, TOTAL, 4):
    on = ((f - 9*T - 8)//4) % 2 == 0
    la.append((f, 30. if on else 0.)); lv.append((f, 0. if on else 30.))
key_emis(M_a, [(0, 0.)] + la); key_emis(M_v, [(0, 0.)] + lv); constante(M_a.node_tree); constante(M_v.node_tree)
for nm, xx, col, seq in (('pa', 2.25, (.2,.35,1.), la), ('pv', 2.95, (.65,.25,1.), lv)):
    bpy.ops.object.light_add(type='POINT', location=(xx, 24.35, 1.9)); L = bpy.context.object; L.data.color = col; L.data.shadow_soft_size = .1
    L.data.energy = 0; L.data.keyframe_insert('energy', frame=0)
    for f, v in seq: L.data.energy = v*110; L.data.keyframe_insert('energy', frame=f)
    constante(L.data)

# Taller: persiana que sube y luz de dentro
M_luz_t = mat('taller_luz', (.1,.08,.05), .5, emis=(1., .55, .25), es=0.)
caja('taller_dentro', (5.92, 10.5, 1.3), (.02, 3.0, 2.6), M_luz_t)
key_emis(M_luz_t, [(0, 0.), (5*T + 8, .9)]); constante(M_luz_t.node_tree)
pers = caja('persiana', (5.85, 10.5, 1.3), (.06, 3.1, 2.65), mat('persiana', (.32,.33,.35), .35, .9))
pers.keyframe_insert('location', frame=5*T + 6); pers.location.z = 3.7; pers.keyframe_insert('location', frame=7*T)
bpy.ops.object.light_add(type='AREA', location=(5.6, 10.5, 2.4), rotation=(0, math.radians(-120), 0))
L = bpy.context.object; L.data.size = 2.5; L.data.color = (1., .72, .45)
L.data.energy = 0; L.data.keyframe_insert('energy', frame=5*T+6); L.data.energy = 140; L.data.keyframe_insert('energy', frame=6*T+4)

# Hospital: cruz que parpadea al encenderse
M_cruz = mat('cruz', (.05,.15,.08), .3, emis=(.3, 1., .5), es=0.)
caja('cruz_h', (-5.85, 32., 5.), (.1, 1.3, .36), M_cruz); caja('cruz_v', (-5.85, 32., 5.), (.1, .36, 1.3), M_cruz)
f0 = 11*T + 8
key_emis(M_cruz, [(0, 0.), (f0, 12.), (f0+2, 0.), (f0+4, 12.), (f0+5, 0.), (f0+7, 14.)]); constante(M_cruz.node_tree)

# ---------- Tablero de 18 llaves ----------
M_pared = mat('pared', (.05,.045,.055), .85); M_tab = mat('tablero', (.12,.07,.04), .55)
M_lat = mat('laton', (.75,.55,.25), .28, 1.); M_eti = mat('etiqueta', (.42,.18,.85), .4)
caja('pared', (0, -20.05, 1.75), (6, .1, 4), M_pared); caja('tablero', (0, -19.98, 1.75), (.72, .04, 1.38), M_tab)
llaves = []
for fila, zz in enumerate((2.3, 2.1, 1.9, 1.7, 1.5, 1.3)):
    for col in range(3):
        xx = -.19 + col*.19
        bpy.ops.mesh.primitive_cylinder_add(radius=.006, depth=.05, location=(xx, -19.94, zz), rotation=(math.radians(90), 0, 0))
        bpy.context.object.data.materials.append(M_lat)
        bpy.ops.object.empty_add(location=(xx, -19.925, zz)); e = bpy.context.object; e.name = f'llave{len(llaves)}'
        bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.006, location=(xx, -19.925, zz - .02), rotation=(math.radians(90), 0, 0))
        partes = [bpy.context.object]
        partes.append(caja('cana', (xx, -19.925, zz - .085), (.011, .006, .09), M_lat))
        partes.append(caja('diente', (xx + .01, -19.925, zz - .115), (.014, .006, .012), M_lat))
        partes.append(caja('diente', (xx + .009, -19.925, zz - .095), (.012, .006, .01), M_lat))
        partes.append(caja('eti', (xx - .028, -19.92, zz - .06), (.022, .004, .045), M_eti))
        partes[0].data.materials.append(M_lat)
        for p in partes: p.parent = e; p.matrix_parent_inverse = e.matrix_world.inverted()
        llaves.append(e)
# Gancho: la llave 8 tiembla dos veces
t = llaves[7]
for f, a in ((0, 0), (4, .14), (7, -.09), (10, .05), (13, 0), (20, .1), (23, -.06), (27, 0)):
    t.rotation_euler.y = a; t.keyframe_insert('rotation_euler', frame=f)
# Silencio: la llave 8 sale del gancho y viene hacia la cámara
f1 = 17*T + 14
t.keyframe_insert('location', frame=f1); t.keyframe_insert('rotation_euler', frame=f1)
t.location = (.02, -19.86, 1.93); t.rotation_euler = (0, .25, 0); t.keyframe_insert('location', frame=f1 + 8); t.keyframe_insert('rotation_euler', frame=f1 + 8)
t.location = (.01, -18.62, 1.78); t.rotation_euler = (math.radians(-25), -.4, math.radians(20)); t.keyframe_insert('location', frame=int(19.5*T) - 2); t.keyframe_insert('rotation_euler', frame=int(19.5*T) - 2)
t.location = (.01, -18.2, 1.78); t.keyframe_insert('location', frame=int(19.5*T))   # sale de plano en el corte

bpy.ops.object.light_add(type='AREA', location=(-.9, -19.0, 2.9)); Lb = bpy.context.object
Lb.data.size = 1.2; Lb.data.color = (.7, .5, 1.); Lb.rotation_euler = (V((0,-20,1.75)) - Lb.location).to_track_quat('-Z','Y').to_euler()
for f, v in ((0, 60), (17*T, 60), (int(19.5*T)-1, 30), (int(19.5*T), 8), (int(23.5*T), 8)):
    Lb.data.energy = v; Lb.data.keyframe_insert('energy', frame=f)
bpy.ops.object.light_add(type='AREA', location=(.8, -19.3, 1.0)); Lf = bpy.context.object
Lf.data.size = .8; Lf.data.energy = 14; Lf.data.color = (1., .85, .7); Lf.rotation_euler = (V((0,-20,1.75)) - Lf.location).to_track_quat('-Z','Y').to_euler()
# contraluz violeta del título
bpy.ops.object.light_add(type='AREA', location=(0, -19.9, .7), rotation=(math.radians(-70), 0, 0)); Lt = bpy.context.object
Lt.data.size = 1.6; Lt.data.color = (.55, .25, 1.)
for f, v in ((0, 0), (int(19.5*T), 0), (int(19.5*T)+2, 90), (int(23.5*T), 40)): Lt.data.energy = v; Lt.data.keyframe_insert('energy', frame=f)

# ---------- Cámaras, una por plano ----------
CAM = {
 'tablero': ((0,-18.2,1.8), (0,-18.45,1.8), (0,-20,1.8), 40, 2.8),
 'calle':   ((0,-6,1.5), (0,-4,2.2), (0,30,4.5), 24, 0),
 'taller':  ((2.6,6.5,1.1), (2.8,7.3,1.3), (5.9,10.5,1.4), 30, 0),
 'taxi':    ((-.4,10.4,1.7), (-.6,11.2,1.6), (-3.4,15.6,.9), 35, 0),
 'patrulla':((.1,18.8,.45), (.3,19.6,.45), (2.6,24,1.1), 28, 0),
 'hospital':((-1.2,26.5,1.4), (-1.4,27.2,2.0), (-5.9,32,5), 32, 0),
 'alta':    ((3,-6,10), (2,-2,9), (0,30,5), 26, 0),
 'contra':  ((0,62,2), (0,58,3.2), (0,10,5), 24, 0),
 'llave':   ((0,-18.4,1.78), (0,-18.45,1.78), (0,-20,1.8), 40, 2.0),
 'titulo':  ((0,-18.25,1.8), (0,-18.45,1.8), (0,-20,1.8), 40, 2.0),
 'final':   ((0,-8,3), (0,-12,4), (0,30,6), 26, 0),
}
def mira(o, a, b): o.rotation_euler = (V(b) - V(a)).to_track_quat('-Z','Y').to_euler()
for i0, i1, nombre, _ in PLANOS:
    a, b, objetivo, mm, dof = CAM[nombre]
    bpy.ops.object.camera_add(); c = bpy.context.object; c.name = 'cam_' + nombre; c.data.lens = mm; c.data.clip_end = 300
    if dof: c.data.dof.use_dof = True; c.data.dof.focus_distance = (V(a) - V(objetivo)).length; c.data.dof.aperture_fstop = dof
    for f, p in ((i0, a), (i1 - 1, b)):
        c.location = p; mira(c, p, objetivo); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
    m = sc.timeline_markers.new(nombre, frame=i0); m.camera = c
sc.camera = bpy.data.objects['cam_tablero']

# ---------- Render ----------
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.sample_clamp_indirect = 3; r.use_motion_blur = True; r.motion_blur_shutter = .5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.use_persistent_data = True
CLAVES = [(12,'K01_gancho'),(60,'K02_calle'),(104,'K03_taller'),(136,'K04_taxi'),(160,'K05_patrulla'),(200,'K06_hospital'),
          (238,'K07_ventanas'),(268,'K08_contra'),(296,'K09_llave'),(330,'K10_titulo'),(430,'K11_final')]
def toma(f, n, wh, smp):
    sc.frame_set(f); r.resolution_x, r.resolution_y = wh; sc.cycles.samples = smp
    r.filepath = f'{OUT}/{n}.jpg'; bpy.ops.render.render(write_still=True)
if MODE == 'claves':
    for f, n in CLAVES: toma(f, 's17_' + n, (720, 1280), 20)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/s17_dieciocho_llaves.blend', compress=True)
elif MODE == 'prueba':
    for f in map(int, sys.argv[3].split(',')): toma(f, f'p{f:03d}', (270, 480), 6)
elif MODE == 'anim':
    for f in range(int(sys.argv[3]), int(sys.argv[4])):
        if not os.path.exists(f'{OUT}/a{f:03d}.jpg'): toma(f, f'a{f:03d}', (360, 640), 8)
if MODE == 'prueba':
    for f in (380, 430):
        sc.frame_set(f); print('CAM', f, sc.camera.name, tuple(round(x,2) for x in sc.camera.location))
