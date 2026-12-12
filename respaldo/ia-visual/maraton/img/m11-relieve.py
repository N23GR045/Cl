# Maratón IA Visual 2026-12-12 · Bloque 2 — Texto grabado en una pieza (Averías Comunes)
# Disco de freno con la marca de espesor mínimo en relieve (0,4 mm), MISMO material que el disco:
# solo la luz puede hacerla legible. Cinco luces: cenital, 45°, 20°, 8° (rasante) y 20° + relleno opuesto.
# Uso: python3 m11-relieve.py <salida>     (bpy 5.x como módulo, Cycles en CPU)
import bpy, math, sys, os
from mathutils import Vector
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1200, 800
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.02, 0.022, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0

def hierro(nombre, base=(0.30, 0.30, 0.31), rough=0.48, bump=0.25):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Metallic'].default_value = 0.85
    p.inputs['Roughness'].default_value = rough
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 6
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.0002
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m
M = hierro('fundicion')

# Disco: anillo de fricción + campana con 5 agujeros
bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=0.14, depth=0.024, location=(0, 0, 0.012)); disco = bpy.context.object
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.078, depth=0.05, location=(0, 0, 0.025)); campana = bpy.context.object
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.032, depth=0.2, location=(0, 0, 0)); centro = bpy.context.object
for o in (disco, campana):
    mod = o.modifiers.new('b', 'BOOLEAN'); mod.object = centro; mod.operation = 'DIFFERENCE'
agujeros = []
for k in range(5):
    a = k * 2 * math.pi / 5 + math.pi / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0065, depth=0.2, location=(0.052 * math.cos(a), 0.052 * math.sin(a), 0))
    h = bpy.context.object; agujeros.append(h)
    mod = campana.modifiers.new('h%d' % k, 'BOOLEAN'); mod.object = h; mod.operation = 'DIFFERENCE'
for h in agujeros + [centro]: h.hide_render = True; h.hide_viewport = True
for o in (disco, campana):
    o.data.materials.append(M)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth()

# Texto fundido: relieve de 0,4 mm sobre el anillo, mismo material
bpy.ops.object.text_add(location=(0, -0.109, 0.024)); t = bpy.context.object
t.data.body = 'MIN TH 22 MM'; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
t.data.size = 0.0125; t.data.extrude = 0.0002; t.data.bevel_depth = 0.00008
t.location.z = 0.024 + 0.0002
t.data.materials.append(M)
# Banco de taller
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); banco = bpy.context.object
banco.data.materials.append(hierro('banco', base=(0.06, 0.06, 0.065), rough=0.8, bump=0.6))

# Cámara macro sobre el texto, inclinada 35° respecto a la vertical
cam_d = bpy.data.cameras.new('c'); cam_d.lens = 100; cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 8; cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
target = Vector((0, -0.104, 0.024)); cam.location = target + Vector((0, -0.21, 0.30))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.focus_distance = (target - cam.location).length

def luz(nombre, elev, azim, energia, tam=0.06, dist=0.7):
    ld = bpy.data.lights.new(nombre, 'AREA'); ld.size = tam; ld.energy = energia
    o = bpy.data.objects.new(nombre, ld); sc.collection.objects.link(o)
    e, a = math.radians(elev), math.radians(azim)
    o.location = target + dist * Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    o.rotation_euler = (target - o.location).to_track_quat('-Z', 'Y').to_euler()
    return o

# Azimut 180° = desde la izquierda del encuadre (perpendicular a las letras, que corren en X)
# (nombre, elevación, azimut, relleno opuesto, distancia, tamaño, relleno frontal desde cámara)
VARIANTES = [('cenital', 90, 180, 0, .7, .06, 0), ('45', 45, 180, 0, .7, .06, 0), ('20', 20, 180, 0, .7, .06, 0),
             ('08', 8, 180, 0, .7, .06, 0), ('20-relleno', 20, 180, 0.6, .7, .06, 0),
             ('12-lejos', 12, 180, 0, 2.5, .25, 0), ('12-lejos-frontal', 12, 180, 0, 2.5, .25, 0.25)]
if os.environ.get('SOLO'): VARIANTES = [v for v in VARIANTES if v[0] in os.environ['SOLO'].split(',')]
for nombre, elev, azim, relleno, dist, tam, frontal in VARIANTES:
    for o in [o for o in sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    k = 1 / max(math.sin(math.radians(elev)), 0.35)   # compensa que la luz baja ilumina menos el plano
    k *= (dist / .7) ** 2                               # misma luz en el texto aunque se aleje
    luz('clave', elev, azim, 9 * k, tam, dist)
    if relleno: luz('relleno', elev, 0, 9 * k * relleno, tam, dist)
    if frontal: luz('frontal', 35, -90, 9 * k * frontal, 0.8, dist)   # tarjeta grande desde la cámara: rellena sin segunda sombra
    world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    sc.render.filepath = os.path.join(out, 'disco-%s.png' % nombre); bpy.ops.render.render(write_still=True)

# Máscara del texto (mismo encuadre): texto blanco emisivo, resto negro
mk = bpy.data.materials.new('mk'); mk.use_nodes = True
nt = mk.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 1
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o_.inputs[0])
negro = bpy.data.materials.new('negro'); negro.use_nodes = True
nt = negro.node_tree; nt.nodes.clear(); e2 = nt.nodes.new('ShaderNodeEmission'); e2.inputs[1].default_value = 0
o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e2.outputs[0], o2.inputs[0])
t.data.materials[0] = mk
for o in (disco, campana, banco): o.data.materials[0] = negro
for o in [o for o in sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
world.node_tree.nodes['Background'].inputs[1].default_value = 0
sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; cam_d.dof.use_dof = False
if os.environ.get('SOLO'): sys.exit(0)
sc.render.filepath = os.path.join(out, 'mask-texto.png'); bpy.ops.render.render(write_still=True)
print('OK')
