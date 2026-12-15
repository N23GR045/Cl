# IA Visual · Sesion 13 — Dramaturgia en 5-10 s. Animatic de 8 s en un solo plano: el giro es un cambio de luz.
# Escena y personaje de las sesiones 10-12, con esqueleto sencillo para andar y girarse.
# Uso: python3 s13-giro-blender.py OUTDIR MODO   (MODO: base | giro:2.5 | giro:5.0 | giro:7.3 | caras)
import bpy, math, sys, os, random
from mathutils import Vector
OUT, MODO = sys.argv[-2], sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(os.environ.get('SAMPLES', 16)); sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92 for x in c)
def mat(name, rgb, rough=.7, sheen=0.0, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m

# ---------- Vera: mismos colores HEX que la hoja de la sesión 10 ----------
M = dict(
    skin=mat('piel', srgb('#C8916E'), .55),
    shaved=mat('rapado', srgb('#8A5E46'), .8, .6),      # NUEVO: piel con sombra de pelo, no gris
    hair=mat('pelo', srgb('#7A3B1E'), .45, .3),
    jacket=mat('chaqueta', srgb('#D99A12'), .8, .3),
    hood=mat('sudadera', srgb('#34363A'), .85, .5),
    pants=mat('pantalon', srgb('#6B6E70'), .8, .3),
    boots=mat('botas', srgb('#4A3022'), .5),
    rag=mat('trapo', srgb('#B3261E'), .9, .4),
    metal=mat('metal', (.7, .7, .7), .3, 0, 1),
)
PARTS = []
root = bpy.data.objects.new('Vera', None); sc.collection.objects.link(root)
def add(obj, m, smooth=True):
    obj.data.materials.append(M[m] if isinstance(m, str) else m); obj.parent = root; PARTS.append(obj)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    return obj
def sph(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=40, ring_count=20)
    o = bpy.context.object; o.scale = scale; return add(o, m)
def cyl(a, b, r1, r2, m):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r1, radius2=r2, depth=d.length, location=(a+b)/2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); return add(o, m)
def capsule(a, b, r, m, r2=None):
    r2 = r2 or r; cyl(a, b, r, r2, m); sph(a, r, m); sph(b, r2, m)
def torus(loc, R, r, m, sx=1, sy=1):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, major_segments=40, minor_segments=10)
    o = bpy.context.object; o.scale = (sx, sy, 1); return add(o, m)

for s in (-1, 1):
    x = .1*s
    capsule((x, 0, .14), (x, 0, .5), .075, 'pants', .068)
    capsule((x, 0, .5), (x*1.05, 0, .9), .085, 'pants', .095)
    sph((x, -.04, .06), .08, 'boots', (1, 1.55, .75))
    cyl((x, 0, .04), (x, 0, .2), .082, .078, 'boots')
sph((0, 0, .93), .19, 'pants', (1, .72, .55))
cyl((0, -.01, .9), (0, -.01, 1.36), .15, .17, 'hood')
# NUEVO: pliegues de la sudadera (tres arrugas horizontales sobre el vientre y el puño de cintura)
for z, R in ((1.0, .152), (1.07, .155), (1.15, .16)):
    torus((0, -.012, z), R, .007, 'hood', 1, .95)
torus((0, -.01, .91), .152, .014, 'hood')
for s in (-1, 1):
    o = cyl((.085*s, .0, .82), (.095*s, .0, 1.4), .13, .14, 'jacket'); o.scale.y = .9
cyl((0, .04, .84), (0, .04, 1.4), .17, .19, 'jacket')
sph((0, 0, 1.38), .2, 'jacket', (1.18, .78, .42))
sph((0, .15, 1.36), .13, 'hood', (1.3, .6, .85))
for s in (-1, 1):
    x = .25*s
    capsule((x, 0, 1.36), (x*1.08, .01, 1.08), .062, 'jacket', .058)
    if s < 0:
        sph((x*1.08, .01, 1.06), .066, 'jacket', (1, 1, .6))
        capsule((x*1.08, .01, 1.04), (x*1.1, -.02, .82), .042, 'skin', .036)
    else:
        capsule((x*1.08, .01, 1.08), (x*1.1, -.02, .84), .058, 'jacket', .052)
        sph((x*1.1, -.02, .83), .05, 'hood', (1, 1, .5))
    sph((x*1.1, -.03, .76), .045, 'skin', (.8, .6, 1.25))
sph((.1, .12, .86), .06, 'rag', (.9, .35, 1.5))
cyl((.19, -.06, .9), (.2, -.07, .72), .012, .012, 'metal')
sph((.2, -.07, .71), .026, 'metal', (1, .4, 1))
cyl((0, 0, 1.38), (0, 0, 1.47), .05, .048, 'skin')
sph((0, -.01, 1.56), .1, 'skin', (.88, .95, 1.12))
sph((0, -.098, 1.545), .016, 'skin', (1, 1, 1.3))
for s in (-1, 1):
    sph((.035*s, -.088, 1.58), .011, 'boots')
    sph((.094*s, 0, 1.56), .02, 'skin', (.5, 1, 1.3))
sph((.012, .005, 1.605), .104, 'hair', (.9, 1.0, .82))
sph((.028, -.045, 1.65), .06, 'hair', (1.25, .85, .5))
sph((-.07, .01, 1.58), .072, 'shaved', (.36, .92, .68))   # lado rapado ya en tono piel
# ---------- Esqueleto sencillo: caderas, rodillas, hombros, codos y cabeza ----------
def piv(n, loc, parent, hijos):
    e = bpy.data.objects.new(n, None); sc.collection.objects.link(e)
    e.parent = parent
    e.location = Vector(loc) - (parent.matrix_world.translation if parent else Vector())
    bpy.context.view_layer.update()
    inv = e.matrix_world.inverted()
    for h in hijos: h.parent = e; h.matrix_parent_inverse = inv
    return e
J = {}
for k, s in enumerate((-1, 1)):
    L = PARTS[k*8:k*8+8]
    J['hip', s] = piv('cadera', (.1*s, 0, .9), root, L[3:6])
    J['knee', s] = piv('rodilla', (.1*s, 0, .5), J['hip', s], L[0:3] + L[6:8])
    A = PARTS[27+k*8:35+k*8]; c = 4 if s < 0 else 3
    J['sho', s] = piv('hombro', (.25*s, 0, 1.36), root, A[:c])
    J['elb', s] = piv('codo', (.27*s, .01, 1.08), J['sho', s], A[c:])
HEAD = PARTS[47:]
# Cejas y boca: lo minimo para que una cara cuente algo
for s in (-1, 1):
    J['brow', s] = piv('ceja', (.036*s, -.092, 1.607), root, [])
    o = sph((.036*s, -.092, 1.607), .019, 'boots', (1, .35, .24)); o.parent = J['brow', s]; o.matrix_parent_inverse = J['brow', s].matrix_world.inverted(); 
BOCA = [sph((0, -.09, 1.5), .0065, 'boots') for _ in range(31)]; HEAD += BOCA
def boca(ancho, curva, abierta=0):                # curva > 0 sonrie, < 0 cae; abierta = radio de la "o"
    for i, o in enumerate(BOCA):
        u = (i-15)/15
        if abierta: a = 2*math.pi*i/31; x, z = abierta*.8*math.cos(a), abierta*math.sin(a)
        else: x, z = ancho*u, curva*(u*u-.4)
        o.location = (x, (-.097 if abierta else -.084)+3.6*x*x, 1.497+z)
J['head'] = piv('cabeza', (0, 0, 1.46), root, HEAD)
for s in (-1, 1):
    e = J['brow', s]; e.parent = J['head']; e.matrix_parent_inverse = J['head'].matrix_world.inverted()
VERA_X = -.35
root.location = (VERA_X, 0, 0)

# ---------- Escenario: taller genérico, sin rótulos ni marcas ----------
def box(loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.scale = (size[0]/2, size[1]/2, size[2]/2)
    o.data.materials.append(m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 3
        for p in o.data.polygons: p.use_smooth = True
    return o
asf = bpy.data.materials.new('asfalto'); asf.use_nodes = True
nt = asf.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.035, 0.035, 0.04, 1)
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 1.3
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = .42; ramp.color_ramp.elements[0].color = (.03, .03, .03, 1)
ramp.color_ramp.elements[1].position = .62; ramp.color_ramp.elements[1].color = (.65, .65, .65, 1)
nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Roughness'])
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(asf)

muro = mat('muro', srgb('#6F6A63'), .9)
muro2 = mat('muro2', srgb('#55524E'), .9)
# Fachada del taller (y = 4) con hueco de 3,4 m centrado en x = 0,6
FY = 4.0
box((-5.0, FY, 2.4), (8.0, .4, 4.8), muro)        # izquierda
box((6.2, FY, 2.4), (8.0, .4, 4.8), muro)          # derecha
box((.6, FY, 4.1), (3.4, .4, 1.4), muro)           # dintel
box((.6, FY+3, 2.4), (14, .2, 4.8), muro2)         # fondo interior
box((.6, FY+1.5, 4.9), (14, 3.4, .2), muro2)       # techo interior
for sx in (-1.1, 2.3):
    box((sx, FY+1.5, 1.7), (.2, 3, 3.4), muro2)    # laterales del hueco
# Persiana metálica medio subida (lamas)
pers = mat('persiana', srgb('#8C8F91'), .45, 0, .7)
for i in range(9):
    box((.6, FY-.22, 3.35 - i*.095 + .05), (3.3, .04, .085), pers)
# Interior cálido: banco, estantería y fluorescente cálido (fuente motivada)
interior = mat('interior', srgb('#3A2E26'), .8)
box((-.3, FY+2.6, .5), (2.2, .6, 1.0), interior)
box((1.9, FY+2.7, 1.4), (1.0, .4, 2.8), interior)
box((.6, FY+1.6, 4.7), (2.4, .15, .06), mat('tubo', (.05, .05, .05), .3, emit=srgb('#FFD39A'), strength=18))
bpy.ops.object.light_add(type='AREA', location=(.6, FY+1.4, 3.6))
Lin = bpy.context.object; Lin.data.size = 2.2; Lin.data.energy = 900; Lin.data.color = srgb('#FFC48A')
# Farola de sodio a la izquierda: luz principal de la calle (siempre la misma en las 5 láminas)
poste = mat('poste', (.08, .08, .08), .5, 0, .8)
box((-4.2, -1.2, 2.6), (.14, .14, 5.2), poste)
box((-3.8, -1.2, 5.15), (.9, .12, .1), poste)
bpy.ops.object.light_add(type='POINT', location=(-3.4, -1.2, 5.0))
Ls = bpy.context.object; Ls.data.energy = 1500; Ls.data.color = srgb('#FFA552'); Ls.data.shadow_soft_size = .25
box((-3.4, -1.2, 5.06), (.3, .25, .08), mat('bombilla', (.05, .05, .05), .3, emit=srgb('#FFB060'), strength=30))
# Ventanas de vecinos al fondo (bokeh cálido y frío)
vc = mat('vc', (.05, .05, .05), .2, emit=srgb('#FFC27A'), strength=.5)   # ventanas casi apagadas: no pueden brillar mas que el giro
vf = mat('vf', (.05, .05, .05), .2, emit=srgb('#9FC4FF'), strength=.3)
for x in (-7.2, -5.6, 4.4, 6.0, 7.6):
    for z in (1.6, 3.4):
        if random.random() < .65:
            box((x, FY-.21, z), (.9, .03, 1.1), vc if random.random() < .7 else vf)

# Coche genérico (biselado, sin emblemas, matrícula lisa), capó abierto
carro = mat('carro', srgb('#2E8C94'), .3, 0, .15)   # mas saturado: en la S12 salia verde oscuro
CX, CY = 2.2, 1.0
box((CX, CY, .62), (4.1, 1.75, .62), carro, .12)
box((CX+.35, CY, 1.12), (2.1, 1.55, .5), carro, .14)
cristal = mat('cristal', (.02, .03, .035), .05, 0, 0)
box((CX+.35, CY, 1.14), (2.14, 1.4, .36), cristal, .05)
capo = box((0, 0, 0), (1.1, 1.6, .04), carro, .02)   # en el origen: transform_apply tambien aplica la posicion (por eso flotaba en la S12)
#   # bisagra junto al parabrisas, abre hacia delante
capo.rotation_euler.y = math.radians(50); capo.location = (CX-.9-.55*math.cos(math.radians(50)), CY, .95+.55*math.sin(math.radians(50)))
neg = mat('neg', (.012, .012, .012), .5)
llanta = mat('llanta', (.5, .5, .5), .35, 0, .9)
for dx in (-1.3, 1.35):
    for dy in (-.86, .86):
        bpy.ops.mesh.primitive_cylinder_add(radius=.34, depth=.24, location=(CX+dx, CY+dy, .34), rotation=(math.pi/2, 0, 0))
        o = bpy.context.object; o.data.materials.append(neg)
        bpy.ops.mesh.primitive_cylinder_add(radius=.2, depth=.25, location=(CX+dx, CY+dy, .34), rotation=(math.pi/2, 0, 0))
        bpy.context.object.data.materials.append(llanta)
box((CX-2.07, CY, .62), (.04, .5, .14), mat('matricula', srgb('#D8D6CF'), .6))   # lisa, sin texto
FARO = mat('faro', (.35, .35, .35), .1, emit=srgb('#FFF1D6'), strength=0.0)
for dy in (-.6, .6):
    box((CX-2.06, CY+dy, .78), (.04, .3, .12), mat('faro', (.1, .1, .1), .1, emit=srgb('#FFF1D6'), strength=2) if False else FARO)
# Caja de herramientas en el suelo, junto a la rueda
box((.55, -.45, .15), (.55, .28, .3), M['rag'], .02)

# Cielo petróleo de relleno
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (*srgb('#1E3A4C'), 1); bg.inputs['Strength'].default_value = .55

cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam); sc.camera = cam
def apunta(pos, mira, lens, rx, ry, dof=None, shift_x=0.0):
    cam.location = pos; cam_d.lens = lens; cam_d.shift_x = shift_x
    d = Vector(mira) - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cam_d.dof.use_dof = bool(dof)
    if dof: cam_d.dof.focus_distance, cam_d.dof.aperture_fstop = dof
def render(n):
    if os.environ.get('SOLO') and n not in os.environ['SOLO'].split(','): return
    sc.render.filepath = f'{OUT}/s13-{n}.png'; bpy.ops.render.render(write_still=True); print('render', n)



# ---------- Faros: apagados hasta el giro ----------
SPOTS = []
for dy in (-.6, .6):
    bpy.ops.object.light_add(type='SPOT', location=(CX-2.14, CY+dy, .8))
    o = bpy.context.object; o.rotation_euler = (0, math.radians(84), 0)      # apunta hacia -x
    d = Vector((-1, -.05*dy, .03)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    o.data.spot_size = math.radians(58); o.data.spot_blend = .6
    o.data.color = srgb('#FFF0D8'); o.data.shadow_soft_size = .06; o.data.energy = 0; SPOTS.append(o)
def faros(k):
    for o in SPOTS: o.data.energy = 620*k
    FARO.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 45*k
Ls.data.energy = 700; Lin.data.energy = 420      # antes del giro la calle esta mas oscura: deja sitio al cambio
CAPO_B = Vector((CX-.9, CY, .95))
def capot(a):                                     # a en grados; bisagra en el parabrisas
    r = math.radians(a); capo.rotation_euler.y = r
    capo.location = CAPO_B + Vector((-.55*math.cos(r), 0, .55*math.sin(r)))
ease = lambda t: 0 if t <= 0 else 1 if t >= 1 else t*t*(3-2*t)
lerp = lambda a, b, t: a + (b-a)*t
rad = math.radians
VEL, T0, ZANCADA = .6, 2.0, 1.15
def cuerpo(t, giro=None):
    """Pose de Vera en el segundo t. giro = segundo en que se encienden los faros (None: no pasa nada)."""
    tw = t if giro is None or t < giro else giro + .25*(1-math.exp(-(t-giro)/.12))*1.0   # frena en dos pasos cortos
    dist = VEL*max(0, tw-T0) + 0.0
    amp = ease((t-T0+.1)/.4) * (1 if giro is None or t < giro else 1-ease((t-giro)/.45))
    ph = 2*math.pi*dist/ZANCADA
    root.location = (VERA_X-dist, .72, .012*amp*math.cos(2*ph))
    rz = lerp(92, -84, ease((t-1.45)/.75))
    h = 0
    cb = ease(t/.25)*0 + (1-ease((t-1.05)/.5))     # brazo arriba, en el capo
    if giro is not None and t >= giro:
        h = ease((t-giro-.12)/.3) - ease((t-giro-.45)/.6)
        rz = lerp(-84, 48, ease((t-giro-.3)/.7))
    root.rotation_euler = (rad(0), 0, rad(rz))
    caida = ease((t-1.3)/.8)                       # hombros y cabeza caidos: se rinde
    alza = 0 if giro is None else ease((t-giro-.1)/.4)
    J['head'].rotation_euler = (rad(16*caida*(1-alza) - 4*alza), 0, rad(52*h))
    for s in (-1, 1):
        sw = math.sin(ph + (0 if s > 0 else math.pi))
        J['hip', s].rotation_euler.x = rad(-22*sw*amp)
        J['knee', s].rotation_euler.x = rad((6 + 26*max(0, math.sin(ph + (0 if s > 0 else math.pi) - 1.9)))*amp)
        up = cb*(1 if s < 0 else .0)
        cap_a = lerp(98, 60, ease((t-.35)/.75))     # la mano acompana al capo al bajar
        J['sho', s].rotation_euler.x = rad(16*sw*amp - cap_a*up - 4)
        J['elb', s].rotation_euler.x = rad(-10 - 12*amp - 8*up)
        if giro is not None and t > giro: J['sho', s].rotation_euler.x -= rad(14*alza*(1 if s < 0 else .5))
    bpy.context.view_layer.update()                 # pies al suelo: baja el cuerpo hasta que toca el mas bajo
    root.location.z -= min(PARTS[6].matrix_world.translation.z, PARTS[14].matrix_world.translation.z) - .06
    capot(lerp(38, 1, ease((t-.35)/.75)**1.5))

sc.render.use_persistent_data = True
W, H, FPS, DUR = 640, 360, 12, 8.0
def cam_giro(): apunta((-1.5, -6.2, 1.45), (-1.5, 1, 1.12), 41, W, H)
if MODO == 'caras':
    # Hoja de expresiones: la emocion escrita como cuerpo (cejas, boca, cabeza)
    W, H = 560, 560; capot(38); faros(0)
    Ls.data.energy = 1500
    C = dict(neutra=(0, 0, (.022, 0, 0), 0, 0), preocupada=(20, .003, (.017, -.012, 0), 9, -12), sorpresa=(4, .014, (0, 0, .015), -5, 8), alivio=(9, .008, (.028, .013, 0), -3, 10))
    for n, (b, dz, m, hx, hz) in C.items():
        cuerpo(0); root.rotation_euler = (0, 0, rad(-14)); root.location = (-1.6, 0, 0)
        for s in (-1, 1): J['sho', s].rotation_euler.x = 0; J['brow', s].rotation_euler.y = rad(b*s); J['brow', s].location.z += dz
        boca(*m); J['head'].rotation_euler = (rad(hx), 0, rad(hz))
        apunta((-1.95, -1.6, 1.58), (-1.6, 0, 1.545), 125, W, H, (1.55, 4)); render('cara-'+n)
        for s in (-1, 1): J['brow', s].location.z -= dz
else:
    cam_giro(); boca(.02, 0)
    if MODO == 'base': marcos = [(i, None) for i in range(int(DUR*FPS))]
    else:
        g = float(MODO.split(':')[1]); i0 = round(g*FPS); marcos = [(i, g) for i in range(i0, min(int(DUR*FPS), i0+16))]
    solo = os.environ.get('MARCOS')
    for i, g in marcos:
        if solo and str(i) not in solo.split(','): continue
        t = i/FPS; cuerpo(t, g)
        k = 0
        if g is not None: n = i-round(g*FPS); k = (.55, .12, 1)[n] if n < 3 else 1     # parpadeo del rele
        faros(k); sc.frame_set(i+1)
        render(f"{'base' if g is None else 'g'+str(int(g*10))}-{i:03d}")
print('OK')
