# Maratón IA Visual 2026-12-12 · Bloque 2 — Rótulo en perspectiva para la web de Natural Life RP (16:9)
# Fachada de taller con un letrero EN BLANCO, visto en escorzo, con farola cálida. El texto NO se renderiza:
# se pega después (m11-pegar.py) con las esquinas que exporta este script.
# Uso: python3 m11-rotulo.py <salida>
import bpy, math, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.018, 0.035, 1)

def mat(nombre, color, rough, ruido=0.0, escala=40):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = rough
    if ruido:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 8
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = tuple(c * (1 - ruido) for c in color) + (1,)
        r.color_ramp.elements[1].color = (*color, 1)
        nt.links.new(n.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs['Base Color'])
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.35
        nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    else:
        p.inputs['Base Color'].default_value = (*color, 1)
    return m

def caja(nombre, loc, dims, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = nombre
    o.scale = (dims[0] / 2, dims[1] / 2, dims[2] / 2); o.data.materials.append(m); return o

caja('fachada', (0, 0.1, 2.5), (14, 0.2, 5), mat('revoco', (0.42, 0.36, 0.30), 0.9, 0.45, 18))
caja('acera', (0, -2, -0.05), (14, 6, 0.1), mat('acera', (0.16, 0.16, 0.17), 0.7, 0.5, 6))
caja('persiana', (0.6, -0.02, 1.35), (3.4, 0.06, 2.7), mat('persiana', (0.20, 0.22, 0.24), 0.45, 0.3, 3))
caja('marco', (0.6, -0.035, 3.35), (3.7, 0.05, 0.9), mat('marco', (0.08, 0.08, 0.09), 0.5))
letrero = caja('letrero', (0.6, -0.065, 3.35), (3.5, 0.02, 0.72), mat('pintura', (0.80, 0.76, 0.66), 0.6, 0.12, 25))

# Farola cálida arriba a la izquierda + cielo azul de hora azul
ld = bpy.data.lights.new('farola', 'POINT'); ld.energy = 900; ld.color = (1.0, 0.72, 0.42); ld.shadow_soft_size = 0.15
o = bpy.data.objects.new('farola', ld); sc.collection.objects.link(o); o.location = (-3.2, -1.6, 4.6)
ld2 = bpy.data.lights.new('cielo', 'SUN'); ld2.energy = 0.6; ld2.color = (0.55, 0.68, 1.0)
o2 = bpy.data.objects.new('cielo', ld2); sc.collection.objects.link(o2); o2.rotation_euler = (math.radians(50), 0, math.radians(-30))

cd = bpy.data.cameras.new('c'); cd.lens = 32; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (4.6, -5.4, 1.7)
t = Vector((0.3, 0, 2.6)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
bpy.context.view_layer.update()

# Esquinas del letrero (cara delantera) en píxeles: arriba-izq, arriba-der, abajo-der, abajo-izq
ys = letrero.location.y - 0.011; cx, cz = letrero.location.x, letrero.location.z; hw, hh = 1.75, 0.36
pts = []
for x, z in [(cx - hw, cz + hh), (cx + hw, cz + hh), (cx + hw, cz - hh), (cx - hw, cz - hh)]:
    p = world_to_camera_view(sc, cam, Vector((x, ys, z)))
    pts.append([round(p.x * 1600, 1), round((1 - p.y) * 900, 1)])
json.dump({'esquinas': pts}, open(os.path.join(out, 'esquinas.json'), 'w'))
sc.render.filepath = os.path.join(out, 'fachada.png'); bpy.ops.render.render(write_still=True)
print('OK', pts)
