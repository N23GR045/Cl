"""CINEMA · S4 · Entrega — póster estático (Blender, Cycles en CPU).
Momento «Órbita»: el monolito de vidrio con el techo hundido, un hilo de gotas
y la esfera flotando arriba, con sombra de contacto real sobre el suelo.
Uso: python3 poster_blender.py salida.png
"""
import bpy, math, sys
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 72
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 10
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.003, 0.0015, 0.007, 1)

mb = bpy.data.metaballs.new('obj'); mb.resolution = 0.035; mb.render_resolution = 0.02; mb.threshold = 0.6
o = bpy.data.objects.new('obj', mb); sc.collection.objects.link(o)
# monolito con el techo hundido (deshielo)
e = mb.elements.new(type='CUBE'); e.co = (0, 0, -0.62); e.size_x = 0.58; e.size_y = 0.34; e.size_z = 0.62; e.radius = 0.9
# hilo de gotas que sube y la esfera en órbita
for x, z, r in [(0.06, 0.42, 0.30), (0.12, 0.78, 0.2), (0.05, 1.12, 0.15), (-0.04, 1.42, 0.13)]:
    b = mb.elements.new(type='BALL'); b.co = (x, 0, z); b.radius = r
sph = mb.elements.new(type='BALL'); sph.co = (-0.05, 0, 2.05); sph.radius = 0.78

glass = bpy.data.materials.new('glass'); glass.use_nodes = True
nt = glass.node_tree; nt.nodes.clear()
g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = (0.88, 0.78, 1.0, 1)
g.inputs['IOR'].default_value = 1.45; g.inputs['Roughness'].default_value = 0.015
outn = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(g.outputs[0], outn.inputs[0])
mb.materials.append(glass)

def text(body, loc, size, strength, col):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    t = bpy.data.objects.new('t', cu); sc.collection.objects.link(t)
    t.location = loc; t.rotation_euler = (math.radians(90), 0, 0)
    m = bpy.data.materials.new('e'); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = col; em.inputs[1].default_value = strength
    oo = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(em.outputs[0], oo.inputs[0]); cu.materials.append(m)

text('NATURAL', (0, 3.4, 1.55), 1.35, 2.0, (0.55, 0.3, 1.0, 1))
text('LIFE', (0, 3.4, 0.1), 1.75, 2.8, (0.72, 0.48, 1.0, 1))

# suelo brillante: recoge la sombra de contacto y el reflejo
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -1.24))
fl = bpy.context.active_object; fm = bpy.data.materials.new('f'); fm.use_nodes = True
p = fm.node_tree.nodes['Principled BSDF']
p.inputs['Base Color'].default_value = (0.05, 0.035, 0.08, 1); p.inputs['Roughness'].default_value = 0.32
fl.data.materials.append(fm)

def area(loc, rot, size, energy, col):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = energy; l.color = col
    lo = bpy.data.objects.new('a', l); lo.location = loc; lo.rotation_euler = rot; sc.collection.objects.link(lo)

# luz cenital dura: la que dibuja la sombra de contacto y la cáustica
area((0.3, 0.2, 6.0), (0, 0, 0), 0.6, 520, (1, 0.92, 1))
area((2.6, -2.2, 3.2), (math.radians(55), 0, math.radians(38)), 2.2, 260, (0.8, 0.7, 1))
area((-3.2, -1.2, 1.0), (math.radians(80), 0, math.radians(-70)), 1.6, 180, (0.55, 0.3, 1))

cam = bpy.data.cameras.new('c'); cam.lens = 46
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -8.4, 0.75); co.rotation_euler = (math.radians(88.5), 0, 0)
sc.render.filepath = out
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('OK', out)
