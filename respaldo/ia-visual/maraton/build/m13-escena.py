# Escena nocturna NLRP: taller con persiana, bolardos, farola y charco espejo.
# Uso: python3 m13-escena.py <salida_dir> <real|falso>
import bpy, sys, math, json, os
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
out, modo = sys.argv[1], sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1200, 800
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.016, 0.03, 1)
def mat(n, col, rough=0.6, emit=None, metal=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
def caja(n, loc, dim, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = n
    o.scale = (dim[0]/2, dim[1]/2, dim[2]/2); o.data.materials.append(m); return o
# suelo con charcos (rugosidad por ruido)
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object
mg = bpy.data.materials.new('asfalto'); mg.use_nodes = True; nt = mg.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.025, 0.025, 0.027, 1)
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 6
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.50; cr.color_ramp.elements[1].position = 0.53
cr.color_ramp.elements[0].color = (0.015,)*3+(1,); cr.color_ramp.elements[1].color = (0.5,)*3+(1,)
nt.links.new(nz.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Roughness'])
g.data.materials.append(mg)
pared = mat('pared', (0.16, 0.15, 0.14), 0.85); metal = mat('persiana', (0.35, 0.36, 0.37), 0.35, metal=1)
caja('pared_i', (-3.25, 7, 2.2), (4.5, 0.4, 4.4), pared); caja('pared_d', (3.25, 7, 2.2), (4.5, 0.4, 4.4), pared)
caja('dintel', (0, 7, 3.6), (2, 0.4, 1.6), pared)
caja('persiana', (0, 6.85, 2.2), (2, 0.1, 1.2), metal)
caja('fondo', (0, 9, 1.4), (2.2, 0.2, 2.8), mat('interior', (0.4, 0.33, 0.25), 0.8))
bpy.ops.object.light_add(type='AREA', location=(0, 8.2, 2.6)); l = bpy.context.object; l.data.energy = 260
l.data.color = (1.0, 0.72, 0.42); l.data.size = 1.6
bpy.ops.object.light_add(type='AREA', location=(0, 8.6, 2.75)); l = bpy.context.object; l.data.energy = 60
l.data.color = (0.85, 0.95, 1.0); l.data.shape = 'RECTANGLE'; l.data.size = 1.2; l.data.size_y = 0.06
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30))); lu = bpy.context.object
lu.data.energy = 0.25; lu.data.color = (0.6, 0.7, 1.0); lu.data.angle = math.radians(2)
# bolardos y farola
bol = mat('bolardo', (0.5, 0.5, 0.48), 0.4, metal=0.6); tapa = mat('tapa', (0.8, 0.55, 0.05), 0.5)
puntos = {}
reales = []
for i, x in enumerate([-2.6, -1.1, 1.1, 2.6]):
    y = 3.0 + 0.25 * i
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.9, location=(x, y, 0.45)); c = bpy.context.object; c.data.materials.append(bol)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.095, depth=0.08, location=(x, y, 0.86)); t = bpy.context.object; t.data.materials.append(tapa)
    reales += [c, t]; puntos[f'bolardo{i+1}'] = (x, y, 0.9)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=4.2, location=(2.9, 4.2, 2.1)); f = bpy.context.object; f.data.materials.append(bol); reales.append(f)
bpy.ops.mesh.primitive_cube_add(location=(2.55, 4.2, 4.2)); bz = bpy.context.object; bz.scale = (0.4, 0.12, 0.06); bz.data.materials.append(bol); reales.append(bz)
bpy.ops.mesh.primitive_plane_add(size=0.5, location=(2.35, 4.2, 4.13)); bm = bpy.context.object; bm.scale = (1, 0.4, 1); bm.rotation_euler = (math.pi, 0, 0)
bm.data.materials.append(mat('bombilla', (1, 1, 1), 0.5, emit=((1.0, 0.62, 0.3), 25))); reales.append(bm)
bpy.ops.object.light_add(type='SPOT', location=(2.35, 4.2, 4.05)); s = bpy.context.object; s.data.energy = 2500
s.data.color = (1.0, 0.62, 0.3); s.data.spot_size = math.radians(110); s.data.shadow_soft_size = 0.15
puntos['farola'] = (2.9, 4.2, 4.2)
desfase = {}
if modo == 'falso':
    # el «reflejo de IA»: el charco refleja copias desplazadas e inclinadas, no los objetos
    for o in reales:
        d = o.copy(); d.data = o.data; bpy.context.collection.objects.link(d)
        o.visible_glossy = False
        d.location = o.location + Vector((0.35, 0.5, 0)); d.rotation_euler = Euler((o.rotation_euler.x, o.rotation_euler.y + math.radians(6), o.rotation_euler.z))
        d.visible_camera = False; d.visible_diffuse = False; d.visible_shadow = False; d.visible_transmission = False
    rot = Euler((0, math.radians(6), 0)).to_matrix()
    for k, p in puntos.items():
        base = Vector((p[0], p[1], 0))
        q = base + Vector((0.35, 0.5, 0)) + rot @ (Vector(p) - base)
        desfase[k] = tuple(q)
bpy.ops.object.camera_add(location=(-0.6, -7.5, 1.7), rotation=(math.radians(83), 0, math.radians(-3)))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 32
sc.render.filepath = os.path.join(out, f'm13-{modo}.png'); bpy.ops.render.render(write_still=True)
W, H = sc.render.resolution_x, sc.render.resolution_y
def px(v):
    c = world_to_camera_view(sc, cam, Vector(v)); return (c.x * W, (1 - c.y) * H)
datos = {'puntos': {}, 'vp': None}
for k, p in puntos.items():
    src = desfase.get(k, p)
    datos['puntos'][k] = {'P': px(p), 'refl': px((src[0], src[1], -src[2])), 'base': px((p[0], p[1], 0))}
# punto de fuga vertical: proyección de la dirección -Z
d = cam.matrix_world.to_3x3().inverted() @ Vector((0, 0, -1))
f = cam.data.lens / cam.data.sensor_width * W
datos['vp'] = (W / 2 + f * d.x / -d.z, H / 2 - f * d.y / -d.z)
json.dump(datos, open(os.path.join(out, f'm13-{modo}.json'), 'w'), indent=1)
print('OK', modo, datos['vp'])
