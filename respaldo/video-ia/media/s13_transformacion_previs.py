# Sesión 13 · Efectos y transformaciones imposibles — previs «La gota que vuelve vidrio el acero»
# 8 s a 24 fps, 3 planos. La gota del taller (sesión 12) es el detonante: se oye antes de verse.
# El efecto avanza como un frente desde el punto de impacto y tiene frontera (no toca el banco).
# Uso: python3 s13_transformacion_previs.py <carpeta_salida>
import bpy, math, sys, os, json
OUT = sys.argv[-1] if len(sys.argv) > 1 else '/tmp/s13'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FPS = 24; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, 192

def mat(name, rgb, rough=0.5, metal=0.0, glass=False, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if glass:
        b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.5
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m

STEEL = mat('acero', (0.5, 0.5, 0.52), 0.32, 1.0)
GLASS = mat('vidrio', (0.75, 0.92, 1.0), 0.02, 0, glass=True)
FRONT = mat('frente_escarcha', (0.85, 0.97, 1.0), 0.2, emit=2.5)
WOOD = mat('banco_madera', (0.28, 0.17, 0.09), 0.7)
WALL = mat('pared', (0.16, 0.16, 0.17), 0.9)
PIPE = mat('tuberia', (0.22, 0.2, 0.18), 0.4, 0.8)
WATER = mat('agua', (0.8, 0.9, 1.0), 0.0, glass=True)
LAMP = mat('bombilla', (1.0, 0.75, 0.45), emit=12)

def box(name, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.name = name; o.scale = (size[0]/2, size[1]/2, size[2]/2); o.data.materials.append(m); return o

# Decorado: banco, pared, tubería con gotera, bombilla
box('banco', (0, 0, -0.05), (2.4, 1.0, 0.1), WOOD)
box('pared', (0, 0.9, 0.8), (4, 0.1, 2), WALL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=3, location=(0.3, 0.1, 1.2), rotation=(0, math.pi/2, 0))
bpy.context.object.data.materials.append(PIPE)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(-0.9, 0.55, 1.05)); bpy.context.object.data.materials.append(LAMP)

# Llave inglesa en 16 rodajas a lo largo de X (el frente las cambia una a una de acero a vidrio)
IMPACT_X = 0.18; N = 16; X0, X1 = -0.42, 0.42
slices = []
for i in range(N):
    x = X0 + (i + 0.5) * (X1 - X0) / N
    w = (X1 - X0) / N * 0.98
    h = 0.07 if i < N - 3 else 0.16   # cabeza más ancha al final
    s = box(f'llave_{i:02d}', (x, 0, 0.02), (w, h, 0.03), STEEL); s.data.materials.append(GLASS)
    slices.append((x, s))

# Gota: se hincha en la tubería, cae (P1), impacta en IMPACT_X (P2, f64)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(IMPACT_X, 0.1, 1.16)); drop = bpy.context.object
drop.data.materials.append(WATER); drop.name = 'gota'; bpy.ops.object.shade_smooth()
def key(o, f, loc=None, scale=None, hide=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if scale is not None: o.scale = (scale,)*3; o.keyframe_insert('scale', frame=f)
    if hide is not None:
        o.hide_render = hide; o.hide_viewport = hide
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
key(drop, 1, (IMPACT_X, 0.1, 1.16), 0.6, False); key(drop, 44, (IMPACT_X, 0.1, 1.15), 1.25)
key(drop, 48, (IMPACT_X, 0.1, 1.14)); key(drop, 64, (IMPACT_X, 0.0, 0.04)); key(drop, 65, hide=True)
# Segunda gota (P3, f160): suena a vidrio, ya no a metal
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(-0.2, 0.1, 1.16)); d2 = bpy.context.object
d2.data.materials.append(WATER); d2.name = 'gota_2'; bpy.ops.object.shade_smooth()
key(d2, 1, hide=True); key(d2, 140, hide=False); key(d2, 140, (-0.2, 0.1, 1.14), 1.2); key(d2, 160, (-0.2, 0.0, 0.04)); key(d2, 161, hide=True)

# Frente: anillo de escarcha que crece desde el impacto y se detiene en el borde de la llave
bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.02, location=(IMPACT_X, 0, 0.036)); ring = bpy.context.object
ring.data.materials.append(FRONT); ring.name = 'frente'
key(ring, 1, hide=True); key(ring, 64, hide=False)
dmax = max(abs(x - IMPACT_X) for x, _ in slices)
F_START, F_END = 64, 118   # 2,25 s de avance: lento al principio, se acelera (ease-in)
key(ring, F_END + 4, hide=True)  # el radio lo pone el handler: anillo y rodajas van juntos
for fc in ring.animation_data.action.fcurves if hasattr(ring.animation_data.action, 'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation = 'QUAD'; kp.easing = 'EASE_IN'

# Cada rodaja cambia de material cuando el frente la alcanza (material_index por fotograma vía handler)
def front_radius(f):
    if f < F_START: return -1
    t = min(1, (f - F_START) / (F_END - F_START)); return (t ** 2) * (dmax + 0.03)
def update(scene, *a):
    f = scene.frame_current; r = front_radius(f)
    ring.scale = (max(r, 0.01),) * 3
    for x, s in slices:
        glass = r >= abs(x - IMPACT_X)
        for p in s.data.polygons: p.material_index = 1 if glass else 0
        s.active_material_index = 1 if glass else 0
        s.color = (0.75, 0.92, 1.0, 1) if glass else (0.5, 0.5, 0.52, 1)
bpy.app.handlers.frame_change_pre.append(update)

# Luz: bombilla cálida (motivo del taller) + luz fría de ventana que el vidrio recoge
bpy.ops.object.light_add(type='POINT', location=(-0.9, 0.55, 1.05)); L1 = bpy.context.object; L1.data.energy = 120; L1.data.color = (1, 0.72, 0.42)
bpy.ops.object.light_add(type='AREA', location=(1.6, -0.8, 1.2)); L2 = bpy.context.object
L2.data.energy = 110; L2.data.size = 1.2; L2.data.color = (0.6, 0.75, 1.0); L2.rotation_euler = (math.radians(60), 0, math.radians(55))
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.01, 0.01, 0.012)

# Cámaras: una por plano, ligadas con marcadores
def cam(name, loc, look, lens):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.name = name; c.data.lens = lens
    d = [look[i] - loc[i] for i in range(3)]
    c.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi/2); return c
C1 = cam('P1_detalle_tuberia', (IMPACT_X + 0.25, -0.35, 1.05), (IMPACT_X, 0.1, 1.15), 85)
C2 = cam('P2_cenital_oblicuo', (IMPACT_X + 0.05, -0.75, 0.75), (0.0, 0.0, 0.02), 50)
C2.location = (IMPACT_X + 0.05, -0.75, 0.75); C2.keyframe_insert('location', frame=61)
C2.location = (IMPACT_X + 0.02, -0.6, 0.6); C2.keyframe_insert('location', frame=132)  # push-in motivado por el frente
C3 = cam('P3_bajo_lateral', (0.5, -0.5, 0.14), (0.02, 0.0, 0.03), 40)
for f, c in ((1, C1), (61, C2), (133, C3)):
    m = sc.timeline_markers.new(c.name, frame=f); m.camera = c
sc.camera = C1

PLANOS = [{'plano': 'P1', 'ini_s': 0, 'fin_s': 2.5, 'camara': '85 mm, detalle, fija', 'accion': 'la gota se hincha y se suelta; su golpe se oye en 2,42 s, antes del corte'},
          {'plano': 'P2', 'ini_s': 2.5, 'fin_s': 5.5, 'camara': '50 mm, cenital oblicuo, push-in lento', 'accion': 'impacto en f64; el frente avanza 2,25 s con ease-in y convierte la llave en vidrio'},
          {'plano': 'P3', 'ini_s': 5.5, 'fin_s': 8.0, 'camara': '40 mm, bajo lateral, fija', 'accion': 'segunda gota en f160: suena a vidrio; imagen final, llave de vidrio en un taller de acero'}]
json.dump({'fps': FPS, 'impacto_f': F_START, 'frente_fin_f': F_END, 'gota2_f': 160, 'planos': PLANOS},
          open(os.path.join(OUT, 's13_montaje.json'), 'w'), ensure_ascii=False, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 's13_transformacion.blend'))

# Fotogramas clave en Cycles (pocas muestras) y animatic en Workbench
for name, f, c in (('K1_gota_suelta', 46, C1), ('K2_frente_a_mitad', 100, C2), ('K3_llave_de_vidrio', 186, C3)):
    sc.frame_set(f); sc.camera = c
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.filepath = os.path.join(OUT, f's13_{name}.jpg'); sc.render.image_settings.file_format = 'JPEG'
    bpy.ops.render.render(write_still=True)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_shadows = True; sh.show_cavity = True
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith('llave'):
        o.color = tuple(o.active_material.diffuse_color) if o.active_material else (0.5, 0.5, 0.5, 1)
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = os.path.join(OUT, 'frames', 'f_')
bpy.ops.render.render(animation=True)
print('OK')
