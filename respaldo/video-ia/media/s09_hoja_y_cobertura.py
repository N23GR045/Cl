# Laboratorio de Vídeo IA · Sesión 9 — Personaje constante
# Previs en Blender 5.x (bpy): figuras de arcilla de A y B con sus rasgos-ancla,
# hoja de 4 vistas por personaje y los 3 planos de «La factura · Escena 2».
# Uso: python3 s09_hoja_y_cobertura.py <carpeta_salida>
import bpy, math, sys, os
from mathutils import Vector

OUT = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith('.py') else '.'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

CLAY = mat('arcilla', (0.62, 0.6, 0.57)); SKIN_A = mat('piel_A', (0.55, 0.4, 0.3))
SKIN_B = mat('piel_B', (0.7, 0.58, 0.52)); RED = mat('panuelo_rojo', (0.6, 0.04, 0.05))
NAVY = mat('azul_trabajo', (0.08, 0.12, 0.22)); TWEED = mat('tweed', (0.32, 0.29, 0.25))
CORD = mat('pana_marron', (0.25, 0.15, 0.08)); WHITE = mat('bigote', (0.85, 0.85, 0.82))
HAIR = mat('rizos', (0.04, 0.03, 0.03)); STEEL = mat('acero', (0.35, 0.36, 0.38), 0.35)
GLASS = mat('tarro', (0.8, 0.55, 0.15), 0.1); FLOOR = mat('suelo', (0.2, 0.2, 0.21))
WALL = mat('pared_azul', (0.12, 0.22, 0.35))

def add(kind, loc, scale=(1, 1, 1), m=None, rot=(0, 0, 0), parent=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.scale = scale
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    bpy.ops.object.shade_smooth() if kind in ('uv_sphere', 'cylinder') else None
    return o

def figura(nombre, x, y, yaw, altura, piel, ropa, rasgos):
    root = bpy.data.objects.new(nombre, None); sc.collection.objects.link(root)
    root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(yaw))
    add('cylinder', (0, 0, altura * 0.42), (0.2, 0.14, altura * 0.42), ropa, parent=root, vertices=24)
    add('uv_sphere', (0, 0, altura * 0.92), (0.1, 0.11, 0.13), piel, parent=root, segments=24, ring_count=16)
    add('uv_sphere', (0, -0.1, altura * 0.92), (0.025, 0.03, 0.035), piel, parent=root)  # nariz: marca el frente
    rasgos(root, altura)
    return root

def rasgos_A(r, h):  # pañuelo rojo con nudo arriba, volumen de rizos, trapo rojo en la mano
    add('uv_sphere', (0, 0.04, h * 0.95), (0.13, 0.13, 0.12), HAIR, parent=r)
    add('torus', (0, 0.0, h * 0.99), (0.11, 0.12, 0.1), RED, parent=r, rot=(math.radians(70), 0, 0), major_radius=1, minor_radius=0.28)
    add('uv_sphere', (0, -0.02, h * 1.07), (0.04, 0.03, 0.03), RED, parent=r)  # nudo
    add('cube', (0.2, -0.12, h * 0.5), (0.05, 0.03, 0.08), RED, parent=r)       # trapo

def rasgos_B(r, h):  # gorra de tweed con visera, bigote blanco, mano con manchas (tarro)
    add('cylinder', (0, 0.01, h * 1.0), (0.12, 0.13, 0.04), TWEED, parent=r, vertices=24)
    add('cube', (0, -0.13, h * 0.985), (0.09, 0.05, 0.008), TWEED, parent=r)
    add('cube', (0, -0.11, h * 0.875), (0.045, 0.012, 0.01), WHITE, parent=r)
    add('cylinder', (-0.2, -0.14, h * 0.5), (0.04, 0.04, 0.06), GLASS, parent=r)

def camara(nombre, loc, target, lens):
    c = bpy.data.cameras.new(nombre); c.lens = lens
    o = bpy.data.objects.new(nombre, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

def luz(kind, loc, energy, rgb, rot=(0, 0, 0), size=1):
    l = bpy.data.lights.new(kind + str(loc), kind); l.energy = energy; l.color = rgb
    if kind == 'AREA': l.size = size
    o = bpy.data.objects.new(l.name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot

sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('w'); sc.world = w

# ---------- 1) Hoja de personaje: 4 vistas, fondo neutro, misma escala y altura de ojos ----------
for nombre, piel, ropa, ras, alt in (('A', SKIN_A, NAVY, rasgos_A, 1.66), ('B', SKIN_B, CORD, rasgos_B, 1.70)):
    f = figura('hoja_' + nombre, 0, 0, 0, alt, piel, ropa, ras)
    cam = camara('cam_hoja', (0, -2.2, alt * 0.85), (0, 0, alt * 0.85), 85)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 360, 480
    for i, (vista, yaw) in enumerate((('frente', 0), ('tres_cuartos', 35), ('perfil', 90), ('espalda', 180))):
        f.rotation_euler = (0, 0, math.radians(yaw))
        sc.render.filepath = os.path.join(OUT, f's09_hoja_{nombre}_{i}_{vista}.png')
        bpy.ops.render.render(write_still=True)
    for o in list(f.children) + [f, cam]:
        bpy.data.objects.remove(o, do_unlink=True)

# ---------- 2) Escena 2 «El tarro es prestado»: taller por la mañana, 3 planos ----------
sc.render.resolution_x, sc.render.resolution_y = 640, 360
add('plane', (0, 0, 0), (6, 6, 1), FLOOR)
add('cube', (0, 3.0, 1.5), (5, 0.05, 1.5), WALL)                # pared del fondo
add('cube', (-3.0, 0, 1.5), (0.05, 3, 1.5), WALL)
add('cube', (0.4, 0.6, 0.45), (0.9, 0.35, 0.45), STEEL)          # banco de acero
add('cube', (1.6, 1.9, 0.6), (1.0, 0.5, 0.35), CLAY)             # coche con capó abierto
add('cube', (1.6, 1.35, 0.95), (0.9, 0.02, 0.35), CLAY, rot=(math.radians(-25), 0, 0))
A = figura('A', 1.35, 1.0, 180, 1.66, SKIN_A, NAVY, rasgos_A)    # en el coche, mira hacia la puerta al girarse
B = figura('B', -0.9, -0.6, 0, 1.70, SKIN_B, CORD, rasgos_B)     # entra por la puerta (abajo a la izquierda)
# frente de la figura = -Y local; yaw para que se miren: B -> A = 125°, A -> B = -55°
B.rotation_euler = (0, 0, math.radians(125))
A.rotation_euler = (0, 0, math.radians(-55))

planos = [
    ('P1_general_puerta_28mm', (-2.9, -0.55, 1.6), (0.6, 0.65, 1.0), 28),
    ('P2_perfil_A_50mm', (2.3, -0.3, 1.5), (1.35, 1.0, 1.45), 50),
    ('P3_contraplano_B_85mm', (1.95, 1.05, 1.58), (-0.9, -0.6, 1.45), 85),
]
for nombre, loc, tgt, lens in planos:
    sc.camera = camara(nombre, loc, tgt, lens)
    sc.render.filepath = os.path.join(OUT, f's09_{nombre}.png')
    bpy.ops.render.render(write_still=True)

# Vista cenital: mapa de cobertura (qué lado de cada cara ve cada cámara)
top = camara('cenital', (0.2, 0.2, 9), (0.2, 0.2, 0), 24)
sc.camera = top
sc.render.filepath = os.path.join(OUT, 's09_mapa_cobertura.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 's09_taller_escena2.blend'))
print('OK')
