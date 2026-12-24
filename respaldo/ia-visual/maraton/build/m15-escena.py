# Bloque 1 (24-12): luces de Navidad en una calle de Natural Life RP.
# Uso: python3 m15-escena.py <salida_dir> <modo>
#   dof      f/1.8 enfocado en la corona a 1,5 m: bokeh real (pieza A)
#   dofsin   igual pero sin bombillas visibles (base del montaje «IA»)
#   nitido   todo enfocado, bombillas que iluminan (pieza B, real)
#   pegadas  todo enfocado, bombillas que solo ve la cámara (pieza B, «IA»)
import bpy, sys, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out, modo = sys.argv[1], sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 700, 875
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.010, 0.016, 0.040, 1)  # cielo azul noche
w.node_tree.nodes['Background'].inputs[1].default_value = 1.0

def mat(n, col, rough):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; return m
def caja(loc, dim, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.scale = dim; o.data.materials.append(m); return o

yeso = mat('yeso', (0.55, 0.52, 0.48), 0.85)
suelo = mat('adoquin', (0.035, 0.035, 0.04), 0.3)   # adoquín algo mojado
caja((0, 9, -0.05), (5, 22, 0.1), suelo)
for s in (-1, 1): caja((2.3*s, 9, 3), (0.2, 22, 6), yeso)
caja((0, 20, 3), (5, 0.2, 6), yeso)
# farola con corona (sujeto enfocado)
hierro = mat('hierro', (0.02, 0.02, 0.02), 0.5)
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=2.6, location=(-0.26, 1.06, 1.3)); bpy.context.object.data.materials.append(hierro)
bpy.ops.mesh.primitive_torus_add(major_radius=0.11, minor_radius=0.032, location=(-0.26, 1.0, 1.42), rotation=(math.radians(90), 0, 0))
cor = bpy.context.object; cor.data.materials.append(mat('pino', (0.03, 0.12, 0.05), 0.7))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(-0.26, 0.965, 1.32)); bpy.context.object.data.materials.append(mat('lazo', (0.5, 0.03, 0.03), 0.4))
# luz fría de ambiente (farola lejana, azulada) para tener contraste de color
bpy.ops.object.light_add(type='AREA', location=(0, 8, 5.8)); a = bpy.context.object
a.data.energy = 60; a.data.size = 3; a.data.color = (0.55, 0.7, 1.0); a.rotation_euler = (0, 0, 0)

# guirnaldas que cruzan la calle a varias profundidades, con caída en catenaria
calido = (1.0, 0.56, 0.24)
emi = bpy.data.materials.new('bombilla'); emi.use_nodes = True; nt = emi.node_tree
for x in list(nt.nodes): nt.nodes.remove(x)
e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
e.inputs['Color'].default_value = (*calido, 1); e.inputs['Strength'].default_value = 260
nt.links.new(e.outputs[0], o.inputs[0])
bombillas = []
if modo != 'dofsin':
    for y in (1.9, 2.6, 3.6, 5.0, 7.0, 10.0, 14.0):
        for x in [-2.0 + 0.5*i for i in range(9)]:
            z = 2.55 - 0.35*(1 - (x/2.0)**2)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(x, y, z)); b = bpy.context.object
            b.data.materials.append(emi); bombillas.append((x, y, z))
            if modo == 'pegadas':   # como un generador: se ven, pero no alumbran nada
                b.visible_diffuse = False; b.visible_glossy = False; b.visible_shadow = False
                b.visible_transmission = False; b.visible_volume_scatter = False

bpy.ops.object.camera_add(location=(0, 0, 1.5)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (Vector((0, 6, 1.75)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
if modo.startswith('dof'):
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 1.0
    cam.data.dof.aperture_fstop = 1.8; cam.data.dof.aperture_blades = 6
    cam.data.dof.aperture_rotation = math.radians(15)
sc.render.filepath = os.path.join(out, f'm15-{modo}.png'); bpy.ops.render.render(write_still=True)
W, H = sc.render.resolution_x, sc.render.resolution_y
pts = []
for v in bombillas:
    q = world_to_camera_view(sc, cam, Vector(v))
    d = (Vector(v) - cam.location).dot(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
    pts.append({'p': v, 'x': q.x*W, 'y': (1-q.y)*H, 'z': d})
json.dump({'bombillas': pts, 'W': W, 'H': H,
           'muro': [[world_to_camera_view(sc, cam, Vector(v)).x*W, (1-world_to_camera_view(sc, cam, Vector(v)).y)*H]
                    for v in [(-2.19, y, z) for y in (2.6, 3.1, 3.6) for z in (2.3, 1.6, 0.9)]]},
          open(os.path.join(out, f'm15-{modo}.json'), 'w'), indent=1)
print('OK', modo)
