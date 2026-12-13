# IA Visual · Sesión 12 — Multi-panel y storyboard (reutiliza la escena de la sesión 11).
# Vera (hoja de la sesión 10, con rapado y pliegues corregidos) delante de su taller a la hora azul.
# Una sola escena, una sola luz y cinco cámaras: así la serie es coherente por construcción.
# Blender 5.x por bpy, Cycles CPU. Uso: python3 s11-carrusel-blender.py OUTDIR
import bpy, math, sys, os, random
from mathutils import Vector
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(os.environ.get('SAMPLES', 40)); sc.cycles.use_denoising = True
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
root = bpy.data.objects.new('Vera', None); sc.collection.objects.link(root)
def add(obj, m, smooth=True):
    obj.data.materials.append(M[m] if isinstance(m, str) else m); obj.parent = root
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
sph((.035, -.06, 1.645), .06, 'hair', (1.3, .8, .5))
sph((-.07, .01, 1.58), .072, 'shaved', (.36, .92, .68))   # lado rapado ya en tono piel
VERA_X = -1.8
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
vc = mat('vc', (.05, .05, .05), .2, emit=srgb('#FFC27A'), strength=5)
vf = mat('vf', (.05, .05, .05), .2, emit=srgb('#9FC4FF'), strength=3)
for x in (-7.2, -5.6, 4.4, 6.0, 7.6):
    for z in (1.6, 3.4):
        if random.random() < .65:
            box((x, FY-.21, z), (.9, .03, 1.1), vc if random.random() < .7 else vf)

# Coche genérico (biselado, sin emblemas, matrícula lisa), capó abierto
carro = mat('carro', srgb('#2F5A5E'), .28, 0, .55)
CX, CY = 2.2, 1.0
box((CX, CY, .62), (4.1, 1.75, .62), carro, .12)
box((CX+.35, CY, 1.12), (2.1, 1.55, .5), carro, .14)
cristal = mat('cristal', (.02, .03, .035), .05, 0, 0)
box((CX+.35, CY, 1.14), (2.14, 1.4, .36), cristal, .05)
capo = box((CX-1.5, CY, .98), (1.1, 1.6, .04), carro, .02)   # bisagra junto al parabrisas, abre hacia delante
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
for dy in (-.6, .6):
    box((CX-2.06, CY+dy, .78), (.04, .3, .12), mat('faro', (.1, .1, .1), .1, emit=srgb('#FFF1D6'), strength=2))
# Caja de herramientas en el suelo, junto a la rueda
box((CX-2.6, CY-.9, .15), (.55, .28, .3), M['rag'], .02)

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
    sc.render.filepath = f'{OUT}/s12-{n}.png'; bpy.ops.render.render(write_still=True); print('render', n)


# ---------- Storyboard de 6 planos, 16:9, eje de acción Vera -> coche (cámaras siempre en y<0: regla de 180°) ----------
R = float(os.environ.get('ESCALA', 1.0)); W, H = int(960*R), int(540*R)
# 1 General de situación (0,0-2,0 s): taller, farola, coche; Vera pequeña a la izquierda
root.rotation_euler.z = math.radians(70)
apunta((.3, -9.5, 2.4), (.3, 2, 1.4), 24, W, H); render('p1')
# 2 Plano medio contrapicado (2,0-3,5 s): Vera mira el capó abierto
root.rotation_euler.z = math.radians(55)
apunta((-3.6, -2.9, .6), (-1.4, .4, 1.3), 30, W, H); render('p2')
# 3 Detalle (3,5-5,0 s): capó abierto y caja roja; el objeto cuenta la avería
apunta((CX-3.7, CY-2.3, 1.15), (CX-2.3, CY-.5, .55), 38, W, H, (2.2, 2.8)); render('p3')
# 4 Primer plano 3/4 (5,0-6,5 s): reacción, recortada por la luz del taller
root.rotation_euler.z = math.radians(-25)
apunta((VERA_X-.45, -.95, 1.62), (VERA_X, 0, 1.55), 60, W, H, (1.05, 2.0)); render('p4')
# 5 Sobre el hombro (6,5-8,0 s): desde detrás de Vera hacia el coche; mismo lado del eje
root.rotation_euler.z = math.radians(80)
apunta((VERA_X-1.15, -.75, 1.75), (CX-.6, CY, .95), 32, W, H, (1.2, 2.8)); render('p5')
# 6 Cierre americano (8,0-10,0 s): de frente, coche detrás a la derecha, aire sobre la cabeza
root.rotation_euler.z = math.radians(-12)
apunta((VERA_X-.1, -3.6, 1.35), (VERA_X+1.5, .6, 1.2), 34, W, H, (3.6, 3.5)); render('p6')
# Planta cenital ortográfica para dibujar las cámaras encima
cam_d.type = 'ORTHO'; cam_d.ortho_scale = 18; cam_d.dof.use_dof = False; cam_d.shift_x = 0
cam.location = (0.3, -1.0, 30); cam.rotation_euler = (0, 0, 0)
sc.render.resolution_x, sc.render.resolution_y = W, H; render('planta')  # (no se usa: la planta se dibuja como esquema)
print('OK')
