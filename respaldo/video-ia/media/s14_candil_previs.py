# Sesión 14 · Anuncio de producto de 15 s — previs «Candil» (producto inventado)
# 15 s a 24 fps, 9:16, 5 planos. El frente de luz (sesión 13) revela la etiqueta y luego encuentra la tuerca.
# Uso: python3 s14_candil_previs.py <salida> claves|anim|hoja [f0 f1]
import bpy, math, sys, os, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
OUT = sys.argv[1]; MODE = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; FPS = 24; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, 359
U = 10  # 1 unidad = 10 cm

def mat(n, rgb, rough=.5, metal=0., emit=0., **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m
GRAPH = mat('aluminio_grafito', (.075, .078, .085), .38, .85)
BRASS = mat('laton', (.78, .52, .2), .24, 1.)
WALL = mat('pared', (.10, .10, .11), .9)
STEEL = mat('acero', (.5, .5, .53), .3, 1.)
BTN = mat('boton', (1., .42, .08), .3, 0, .9)

def wood():
    m = mat('roble', (.2, .11, .055), .55); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, 7, 1)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .7
    cr.color_ramp.elements[0].color = (.085, .042, .02, 1); cr.color_ramp.elements[1].color = (.30, .17, .085, 1)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18
    L = nt.links.new; L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); L(nz.outputs[0], cr.inputs[0])
    L(cr.outputs[0], b.inputs['Base Color']); L(nz.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m

# Material con frente: la emisión se enciende donde coord < frente. Una sola función mueve luz y revelado.
def front_mat(name, rgb, axis, base_rough, emit):
    m = mat(name, rgb, base_rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0])
    v = nt.nodes.new('ShaderNodeValue'); v.name = 'frente'
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; L(v.outputs[0], sub.inputs[0]); L(s.outputs[axis], sub.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = .18; L(sub.outputs[0], mr.inputs['Value'])
    p = nt.nodes.new('ShaderNodeValue'); p.name = 'potencia'; p.outputs[0].default_value = emit
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(mr.outputs[0], mu.inputs[0]); L(p.outputs[0], mu.inputs[1])
    L(mu.outputs[0], b.inputs['Emission Strength']); return m
GLOW = front_mat('vidrio_luz', (1., .33, .05), 2, .45, 2)
ETQ = front_mat('etiqueta', (1., .40, .07), 0, .3, 2.4)
GLOW.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .46, .4, 1)
ETQ.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .10, .08, 1)

def add(m, bev=0, seg=4):
    o = bpy.context.object; o.data.materials.append(m)
    if bev:
        b = o.modifiers.new('bisel', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    if bev:
        w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return o
def cyl(n, r, z0, z1, m, bev=0, v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2), vertices=v); o = add(m, bev); o.name = n; return o
def box(n, loc, size, m, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, scale=True); o = add(m, bev); o.name = n; return o

# Decorado
box('banco', (0, 0, -.25), (16, 8, .5), wood(), .05); box('pared', (0, 4.2, 4), (20, .2, 10), WALL)
# Candil: cuerpo, aro, vidrio estriado, tapa, asa, botón
R = .52
cyl('cuerpo', R, .02, 1.22, GRAPH, .05); cyl('aro', R + .025, 1.22, 1.30, BRASS, .02)
cyl('vidrio', R - .05, 1.30, 2.10, GLOW, .03)
for i in range(20):
    a = i * math.tau / 20
    bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=.8, location=(math.cos(a) * (R - .03), math.sin(a) * (R - .03), 1.70), vertices=10); add(BRASS)
cyl('tapa', R + .01, 2.10, 2.26, GRAPH, .05)
cu = bpy.data.curves.new('asa', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .022; cu.bevel_resolution = 4
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for p, c in zip(sp.bezier_points, [(-.5, 0, 2.16), (0, 0, 2.78), (.5, 0, 2.16)]): p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
asa = bpy.data.objects.new('asa', cu); sc.collection.objects.link(asa); cu.materials.append(BRASS)
bpy.ops.mesh.primitive_cylinder_add(radius=.075, depth=.06, location=(0, -R - .01, .30), rotation=(math.pi / 2, 0, 0), vertices=48); btn = add(BTN, .015)
# Etiqueta: texto exacto, curvado sobre el cuerpo (nunca lo escribe el modelo de IA)
bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = 'CANDIL'; t.data.align_x = 'CENTER'; t.data.size = .235
t.data.font = bpy.data.fonts.load(os.environ.get('S14_FONT', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')); t.data.space_character = 1.12
t.data.extrude = .006; t.data.resolution_u = 6
bpy.ops.object.convert(target='MESH'); t = bpy.context.object
rm = t.modifiers.new('r', 'REMESH') if False else None
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.subdivide(number_cuts=3); bpy.ops.object.mode_set(mode='OBJECT')
for v in t.data.vertices:
    x, y, z = v.co; a = x / R; r = R + .004 + z; v.co = (math.sin(a) * r, -math.cos(a) * r, y + .72)
t.data.materials.append(ETQ); t.name = 'etiqueta'

# Llave fija de verdad (pendiente de la sesión 13): perfil curvo con boca abierta, no bloques
def wrench():
    pts = []; Rh = .30; g = math.radians(34); tilt = math.radians(15)
    for i in range(25):
        a = tilt + g + (math.tau - 2 * g) * i / 24; pts.append((Rh * math.cos(a) + 1.55, Rh * math.sin(a)))
    cut = max(range(25), key=lambda i: -pts[i][0]); left = pts[:cut - 2]; right = pts[cut + 3:]
    jaw = [(1.55 + .02 * math.cos(tilt) - s * math.sin(tilt) * -1, .02 * math.sin(tilt) + s * math.cos(tilt)) for s in (-.14, .14)]
    end = [(-1.25 + .24 * math.cos(math.radians(a)), .24 * math.sin(math.radians(a))) for a in range(40, 321, 14)]
    poly = left + [(1.15, .10), (-.95, .085)] + end + [(-.95, -.085), (1.15, -.10)] + right + jaw
    c = bpy.data.curves.new('llave', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = .035; c.bevel_depth = .018; c.bevel_resolution = 3
    s = c.splines.new('POLY'); s.points.add(len(poly) - 1); s.use_cyclic_u = True
    for p, q in zip(s.points, poly): p.co = (*q, 0, 1)
    h = c.splines.new('POLY'); h.points.add(11); h.use_cyclic_u = True
    for i, p in enumerate(h.points): a = -i * math.tau / 12; p.co = (-1.25 + .14 * math.cos(a), .14 * math.sin(a), 0, 1)
    o = bpy.data.objects.new('llave', c); sc.collection.objects.link(o); c.materials.append(STEEL); return o
w = wrench(); w.location = (1.75, .95, .055); w.rotation_euler = (0, 0, math.radians(28))

# Tuerca M8
RN = .13
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=RN, depth=.10); nut = bpy.context.object
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.068, depth=.3); hole = bpy.context.object; hole.hide_render = True; hole.display_type = 'WIRE'
hole.parent = nut; bo = nut.modifiers.new('ag', 'BOOLEAN'); bo.object = hole; bo.operation = 'DIFFERENCE'
bv = nut.modifiers.new('b', 'BEVEL'); bv.width = .008; bv.segments = 2; nut.data.materials.append(STEEL); nut.name = 'tuerca'

def area(n, loc, tgt, e, rgb, size):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = rgb; l.size = size; o = bpy.data.objects.new(n, l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
WIN = area('ventana_fria', (4.5, 2.6, 5), (0, 0, .8), 95, (.45, .62, 1.), 1.6)
FILL = area('relleno', (-4, -5, 4), (0, 0, .6), 45, (.6, .7, 1.), 4)
CI = area('canto_izq', (-3.2, 1.6, 2.2), (0, 0, 1.0), 60, (.5, .66, 1.), .9)   # separa el cuerpo negro del fondo negro
CD = area('canto_der', (3.0, 1.2, 1.8), (0, 0, 1.0), 45, (.5, .66, 1.), .9)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.01, .013, .02, 1)
lamp = bpy.data.lights.new('luz_candil', 'POINT'); lamp.color = (1., .58, .24); lamp.shadow_soft_size = .3
lamp.shadow_soft_size = .18
for i in range(6):  # corona alrededor del vidrio: la luz sale por los lados, como en un candil real
    a = (i + .5) * math.tau / 6; lo = bpy.data.objects.new(f'luz_candil_{i}', lamp); sc.collection.objects.link(lo)
    lo.location = (math.cos(a) * .80, math.sin(a) * .80, 1.75); lo.visible_camera = False; lo.visible_glossy = False

# ---------- tiempo ----------
P = [0, 48, 120, 204, 264, 360]         # cortes: 0 · 2,0 · 5,0 · 8,5 · 11,0 · 15 s
CLICK = 52                              # 2,17 s
HITS = [8, 20, 28]                      # impactos de la tuerca
REST = Vector((-1.15, -1.0, .055))
def ease(a, b, f, p=2.0):
    x = min(max((f - a) / (b - a), 0), 1); return x ** p if p != 0 else x * x * (3 - 2 * x)
def smooth(a, b, f): x = min(max((f - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def luz(f):
    """0..1 · la única función que mueve etiqueta, vidrio y halo"""
    return 0 if f < CLICK else smooth(CLICK, 112, f)
def nut_pose(f):
    # cae, bota dos veces y rueda hacia la oscuridad
    S = Vector((.30, -1.45, 0)); e = REST
    if f < 8:  z = .055 + 1.5 * (1 - (f / 8) ** 2) ; x = 0
    elif f < 20: u = (f - 8) / 12; z = .055 + .42 * 4 * u * (1 - u); x = .16 * u
    elif f < 28: u = (f - 20) / 8; z = .055 + .13 * 4 * u * (1 - u); x = .16 + .10 * u
    else: u = min((f - 28) / 32, 1); x = .26 + .74 * (1 - (1 - u) ** 2); z = .13 * (1 - u) + .055 * u
    p = S.lerp(e, x); p.z = max(z, .055)
    if f < 28: rot = (f * .5, f * .33, 0)
    else:
        u = min((f - 28) / 32, 1); rot = (math.pi / 2 * (1 - smooth(.75, 1, u)), 0, -10 * (1 - (1 - u) ** 2) * (1 - smooth(.7, 1, u)))
    if f >= 60: rot = (0, 0, .4)
    return p, rot
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = .02
cam.data.dof.use_dof = True
def lerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def camera(f):
    s = next(i for i in range(5) if f < P[i + 1]); u = (f - P[s]) / (P[s + 1] - P[s]); k = smooth(0, 1, u)
    if s == 0:   loc, tgt, mm, fo = Vector((.1, -5.2, .75)), Vector((.0, -.2, .78)), 70, None; fo = nut_pose(f)[0]        # fija
    elif s == 1: loc, tgt, mm = lerp((.25, -5.0, 1.0), (.12, -4.3, 1.15), k), lerp((0, 0, .78), (0, 0, 1.15), k), 62; fo = Vector((0, -R, .8))
    elif s == 2: loc, tgt, mm = lerp((1.6, -7.2, 4.1), (.5, -7.2, 4.3), k), lerp((-.1, -.2, .9), (-.35, -.45, .75), k), 50; fo = Vector((0, -R, 1))
    elif s == 3: loc, tgt, mm = lerp((-2.0, -3.2, .42), (-1.75, -2.85, .40), k), lerp((-1.0, -.7, .42), (-.95, -.7, .42), k), 58; fo = REST
    else:        loc, tgt, mm = Vector((0, -7.4, 1.25)), Vector((0, 0, 1.55)), 62; fo = Vector((0, -R, .9))
    return s, loc, tgt, mm, fo
ST = [7.1, 5.6, 8, 4.5, 8]
gz = GLOW.node_tree.nodes['frente'].outputs[0]; gx = ETQ.node_tree.nodes['frente'].outputs[0]; gp = GLOW.node_tree.nodes['potencia'].outputs[0]
wrench_on = {0: False, 1: False, 2: True, 3: True, 4: False}
def apply(f):
    s, loc, tgt, mm, fo = camera(f)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm
    cam.data.dof.focus_distance = (fo - loc).length; cam.data.dof.aperture_fstop = [.8, .8, 1.6, .5, 1.6][s]
    p, r = nut_pose(f); nut.location = p; nut.rotation_euler = r
    nut.hide_render = s == 4
    L = luz(f)
    FILL.data.energy = 1 if s == 2 else 45; WIN.data.energy = 8 if s == 2 else 95; CI.data.energy = 4 if s == 2 else 60; CD.data.energy = 12 if s == 2 else 45   # P3 arranca a oscuras: la tuerca no se ve hasta que llega la luz
    gx.default_value = -.75 + 1.65 * smooth(CLICK, 84, f)           # etiqueta: izquierda → derecha, 1,3 s
    gz.default_value = 1.15 + 1.25 * ease(76, 112, f, 1.6)          # vidrio: de abajo arriba
    dem = smooth(P[2] + 8, P[2] + 52, f) if s >= 2 else 0           # P3: sube la potencia y la luz llega a la tuerca
    gp.default_value = 1.5 + .9 * dem
    lamp.energy = 0 if f < 76 else ((5 if s < 2 else .15) * ease(76, 112, f, 1.6) + 40 * dem)
    btn.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .9 + 1.0 * L
    return s
REC = []
def product_box(f):
    xs, ys = [], []
    for x in (-R, R):
        for y in (-R, R):
            for z in (0, 2.7):
                c = world_to_camera_view(sc, cam, Vector((x * .8, y * .8, z))); xs.append(min(max(c.x, 0), 1)); ys.append(min(max(c.y, 0), 1))
    return (max(xs) - min(xs)) * (max(ys) - min(ys))

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
r.use_persistent_data = True; r.resolution_x, r.resolution_y = 360, 640
def shot(f, name, wh, smp):
    apply(f); r.resolution_x, r.resolution_y = wh; sc.cycles.samples = smp; r.filepath = f'{OUT}/{name}.jpg'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
if MODE == 'hoja':
    for f in map(int, sys.argv[3].split(',')): shot(f, f'h{f:03d}', (288, 512), 16)
elif MODE == 'claves':
    for f, n in [(16, 's14_K1_tuerca'), (78, 's14_K2_etiqueta'), (176, 's14_K3_la_luz_llega'), (240, 's14_K4_tuerca_hallada'), (320, 's14_K5_packshot')]:
        shot(f, n, (720, 1280), 96)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/s14_candil.blend', compress=True)
elif MODE == 'medir':
    for f in range(360):
        apply(f); bpy.context.view_layer.update(); REC.append(round(product_box(f), 4))
    json.dump(REC, open(f'{OUT}/s14_presencia.json', 'w'))
elif MODE == 'lateral':   # referencia @Image2: perfil del cuerpo y del asa, fondo liso
    _ap = apply
    def apply(f):
        _ap(320); w.hide_render = True; cam.location = (-7.4, 0, 1.25); cam.rotation_euler = (Vector((0, 0, 1.35)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); FILL.data.energy = 120
        FILL.location = (-5, -2, 4); FILL.rotation_euler = (Vector((0, 0, 1)) - FILL.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.dof.use_dof = False
    shot(0, 's14_REF_lateral', (720, 1280), 64)
else:
    for f in range(int(sys.argv[3]), int(sys.argv[4]), 2): shot(f, f'a{f:03d}', (360, 640), 14)
