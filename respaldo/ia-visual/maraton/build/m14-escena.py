# Bloque 3 (13-12): pistón cromado para Averías Comunes.
# Uso: python3 m14-escena.py <salida_dir> <modo>
#   luz:   caja | tiras | degradado          (pieza A: el cromo enseña el estudio)
#   apoyo: apoyada | hueco | flota | falsa    (pieza B: la pieza que flota)
import bpy, sys, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out, modo = sys.argv[1], sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 800, 1000
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.0, 0.0, 0.0, 1)

def principled(n, col, rough, metal=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; return m

def emisor(n, fuerza, degradado=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Strength'].default_value = fuerza
    if degradado:  # tira que se apaga de arriba abajo: la luz «dibuja» el volumen
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        r = nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1)
        r.color_ramp.elements[1].position = 1.0; r.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], r.inputs[0])
        nt.links.new(r.outputs[0], e.inputs['Color'])
    nt.links.new(e.outputs[0], o.inputs['Surface']); return m

def panel(n, loc, tam, mira, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); p = bpy.context.object; p.name = n
    p.scale = (tam[0], tam[1], 1)
    d = Vector(mira) - Vector(loc); p.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    p.data.materials.append(m); p.visible_camera = False; return p

# fondo infinito gris oscuro (suelo + curva + pared)
suelo = principled('fondo', (0.035, 0.035, 0.038), 0.7)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0.6, 0)); bpy.context.object.data.materials.append(suelo)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 1.2, 1), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(suelo)

# pistón: falda, tres ranuras de segmentos, bulón
cromo = principled('cromo', (0.92, 0.92, 0.93), 0.06, metal=1.0)
oscuro = principled('ranura', (0.05, 0.05, 0.05), 0.4, metal=1.0)
R, Hh = 0.043, 0.088
z0 = 0.004 if modo == 'hueco' else 0.0
bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=Hh, vertices=128, location=(0, 0, z0 + Hh/2))
pz = bpy.context.object; pz.data.materials.append(cromo); bpy.ops.object.shade_smooth()
piezas = [pz]
for i, zz in enumerate([0.078, 0.072, 0.066]):
    bpy.ops.mesh.primitive_cylinder_add(radius=R + 0.0004, depth=0.0018, vertices=128, location=(0, 0, z0 + zz))
    o = bpy.context.object; o.data.materials.append(oscuro); bpy.ops.object.shade_smooth(); piezas.append(o)

# iluminación (emisores invisibles a cámara: solo se ven en el cromo)
c = (0, 0, 0.044)
if modo == 'caja':
    panel('caja', (0.05, -0.55, 0.35), (0.9, 0.9), c, emisor('e', 6))
elif modo == 'tiras':
    for s in (-1, 1): panel(f'tira{s}', (0.32*s, -0.12, 0.18), (0.06, 0.6), c, emisor('e', 14))
else:  # degradado + apoyo: tiras que se apagan hacia abajo y contra de borde
    for s in (-1, 1): panel(f'tira{s}', (0.32*s, -0.12, 0.18), (0.06, 0.6), c, emisor(f'e{s}', 16, degradado=True))
    panel('contra', (0, 0.45, 0.35), (0.5, 0.05), c, emisor('ec', 5))
# luz principal que proyecta la sombra (desde arriba a la izquierda) en todos los modos
bpy.ops.object.light_add(type='AREA', location=(-0.42, 0.0, 0.26)); k = bpy.context.object
k.data.energy = 7; k.data.size = 0.25; k.rotation_euler = (Vector(c) - k.location).to_track_quat('-Z', 'Y').to_euler()
k.visible_glossy = False
if modo == 'flota':  # recorte «pegado»: la pieza no proyecta sombra ni oclusión
    for o in piezas: o.visible_shadow = False; o.visible_diffuse = False
# 'falsa' = render 'flota' + óvalo genérico pintado después (m14-falsa.py), como hace un generador
bpy.ops.object.camera_add(location=(0, -0.40, 0.13)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (Vector((0, 0, 0.040)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 85
sc.render.filepath = os.path.join(out, f'm14-{modo}.png'); bpy.ops.render.render(write_still=True)
W, H = sc.render.resolution_x, sc.render.resolution_y
def px(v):
    q = world_to_camera_view(sc, cam, Vector(v)); return (q.x * W, (1 - q.y) * H)
d = {'fila_izq': px((-R, 0, 0.035)), 'fila_der': px((R, 0, 0.035)),
     'contacto': [px((R*math.cos(a) * 1.08, R*math.sin(a) * 1.08, 0)) for a in [math.radians(t) for t in range(200, 341, 10)]],
     'lejos': [px((x, -0.12, 0)) for x in (-0.12, -0.10, 0.10, 0.12)],
     'sombra_lado': [px((0.065 + 0.01*i, 0.0, 0)) for i in range(4)], 'centro': px((0, 0, 0)), 'borde_d': px((R, 0, 0)), 'frente': px((0, -R, 0))}
json.dump(d, open(os.path.join(out, f'm14-{modo}.json'), 'w'), indent=1)
print('OK', modo)
