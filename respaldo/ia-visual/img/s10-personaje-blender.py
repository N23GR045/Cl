# IA Visual · Sesión 10 — Hoja de personaje: maniquí estilizado de «Vera», mecánica original.
# Blender 5.x por bpy, Cycles CPU. Uso: python3 personaje.py OUTDIR
import bpy, math, sys, os
from mathutils import Vector
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 560, 900
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'

def mat(name, rgb, rough=.7, sheen=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    return m
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92 for x in c)

M = dict(
    skin=mat('piel', srgb('#C8916E'), .55),
    hair=mat('pelo', srgb('#7A3B1E'), .45, .3),
    jacket=mat('chaqueta', srgb('#D99A12'), .8, .3),
    hood=mat('sudadera', srgb('#34363A'), .85, .5),
    pants=mat('pantalon', srgb('#6B6E70'), .8, .3),
    boots=mat('botas', srgb('#4A3022'), .5),
    rag=mat('trapo', srgb('#B3261E'), .9, .4),
    metal=mat('metal', (.7, .7, .7), .3, 0, 1),
    floor=mat('suelo', srgb('#D9D8D4'), .9),
)
root = bpy.data.objects.new('Vera', None); sc.collection.objects.link(root)

def add(obj, m, smooth=True):
    obj.data.materials.append(M[m]); obj.parent = root
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    return obj
def sph(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.object; o.scale = scale; return add(o, m)
def cyl(a, b, r1, r2, m):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r1, radius2=r2, depth=d.length, location=(a+b)/2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); return add(o, m)
def capsule(a, b, r, m, r2=None):
    r2 = r2 or r; cyl(a, b, r, r2, m); sph(a, r, m); sph(b, r2, m)

# Proporciones: 7,5 cabezas, altura 1,68 m. Mira hacia -Y (a cámara).
# Piernas y botas
for s in (-1, 1):
    x = .1*s
    capsule((x, 0, .14), (x, 0, .5), .075, 'pants', .068)
    capsule((x, 0, .5), (x*1.05, 0, .9), .085, 'pants', .095)
    b = sph((x, -.04, .06), .08, 'boots', (1, 1.55, .75))
    cyl((x, 0, .04), (x, 0, .2), .082, .078, 'boots')
# Cadera y torso (sudadera) + chaqueta abierta encima
sph((0, 0, .93), .19, 'pants', (1, .72, .55))
cyl((0, -.01, .9), (0, -.01, 1.36), .15, .17, 'hood')
for s in (-1, 1):  # dos paneles de chaqueta, abierta por delante
    o = cyl((.085*s, .0, .82), (.095*s, .0, 1.4), .13, .14, 'jacket'); o.scale.y = .9
o = cyl((0, .04, .84), (0, .04, 1.4), .17, .19, 'jacket')  # espalda de la chaqueta
sph((0, 0, 1.38), .2, 'jacket', (1.18, .78, .42))  # hombros
# Capucha caída a la espalda (rasgo visible solo de espaldas y perfil)
sph((0, .15, 1.36), .13, 'hood', (1.3, .6, .85))
# Brazos: manga de chaqueta remangada izq, bajada dcha (asimetría a propósito)
for s in (-1, 1):
    x = .25*s
    capsule((x, 0, 1.36), (x*1.08, .01, 1.08), .062, 'jacket', .058)
    if s < 0:  # izquierda del personaje (derecha de la imagen frontal): remangada
        sph((x*1.08, .01, 1.06), .066, 'jacket', (1, 1, .6))
        capsule((x*1.08, .01, 1.04), (x*1.1, -.02, .82), .042, 'skin', .036)
    else:
        capsule((x*1.08, .01, 1.08), (x*1.1, -.02, .84), .058, 'jacket', .052)
        sph((x*1.1, -.02, .83), .05, 'hood', (1, 1, .5))  # puño de la sudadera
    sph((x*1.1, -.03, .76), .045, 'skin', (.8, .6, 1.25))  # mano
# Trapo rojo en el bolsillo trasero derecho del pantalón
o = sph((.1, .12, .86), .06, 'rag', (.9, .35, 1.5))
# Llave inglesa colgando del cinturón, lado derecho
cyl((.19, -.06, .9), (.2, -.07, .72), .012, .012, 'metal')
sph((.2, -.07, .71), .026, 'metal', (1, .4, 1))
# Cuello y cabeza
cyl((0, 0, 1.38), (0, 0, 1.47), .05, .048, 'skin')
sph((0, -.01, 1.56), .1, 'skin', (.88, .95, 1.12))
sph((0, -.098, 1.545), .016, 'skin', (1, 1, 1.3))  # nariz
for s in (-1, 1):
    sph((.035*s, -.088, 1.58), .011, 'boots')  # ojos
    sph((.094*s, 0, 1.56), .02, 'skin', (.5, 1, 1.3))  # orejas
# Pelo corto cobrizo, rapado en el lado izquierdo del personaje (+X... ver nota)
sph((.012, .005, 1.605), .104, 'hair', (.9, 1.0, .82))
sph((.035, -.06, 1.645), .06, 'hair', (1.3, .8, .5))   # flequillo cae hacia su derecha
sph((-.07, .01, 1.58), .07, 'hood', (.35, .9, .65))    # lado rapado: casi piel oscura
bpy.data.objects[-1:]  # no-op
root.location.z = 0

# Suelo infinito (ciclorama) con sombra de contacto: aplicado de la sesión 9
bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object; fl.data.materials.append(M['floor'])
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 8, 0), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(M['floor'])
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .6, .6, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .22

def area(name, loc, size, energy, rot_to=(0, 0, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = energy
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector(rot_to) - Vector(loc))
    return o
# Luz de hoja: plana y frontal, igual en todas las vistas
L_front = area('frontal', (0, -6, 2.2), 5, 420, (0, 0, 1))
L_top = area('cenital', (0, -1, 4.5), 3, 140, (0, 0, .8))

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 190
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -11.5, .86); cam.rotation_euler = (math.radians(90), 0, 0)

views = [] if os.environ.get('SOLO_HEROE') else [('frente', 0), ('tres_cuartos', -40), ('perfil', -90), ('espalda', 180)]
for n, a in views:
    root.rotation_euler.z = math.radians(a)
    sc.render.filepath = f'{OUT}/s10-{n}.png'; bpy.ops.render.render(write_still=True)

# Plano héroe: 3/4, luz con dirección (llave lateral + contra), bandera sobre el amarillo
root.rotation_euler.z = math.radians(-30)
L_front.data.energy = 120; L_top.data.energy = 0
area('llave', (-3.5, -3.2, 2.6), 1.6, 360, (0, 0, 1.2))
area('contra', (2.5, 3.5, 2.8), .8, 500, (0, 0, 1.4))
w.node_tree.nodes['Background'].inputs[1].default_value = .08
cam.location = (0, -7.5, .92); cam_d.lens = 128; cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_x, sc.render.resolution_y = 720, 900
sc.render.filepath = f'{OUT}/s10-heroe.png'; bpy.ops.render.render(write_still=True)
print('OK')
