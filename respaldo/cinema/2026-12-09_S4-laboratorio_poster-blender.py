import bpy, math, sys
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 64
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 720, 900
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.002, 0.008, 1)

# Metaball: monolith (cube element) + droplets rising upward, impossible gravity
mb = bpy.data.metaballs.new('obj'); mb.resolution = 0.04; mb.render_resolution = 0.025; mb.threshold = 0.6
o = bpy.data.objects.new('obj', mb); sc.collection.objects.link(o)
e = mb.elements.new(type='CUBE'); e.co = (0, 0, -0.55); e.size_x = 0.55; e.size_y = 0.32; e.size_z = 0.75; e.radius = 0.9
drops = [(0.0, 0.62, 0.55), (-0.18, 1.05, 0.36), (0.22, 1.25, 0.30), (0.0, 1.62, 0.42), (-0.3, 1.95, 0.2), (0.25, 2.2, 0.16), (0.02, 2.55, 0.26)]
for x, z, r in drops:
    b = mb.elements.new(type='BALL'); b.co = (x, 0, z); b.radius = r
glass = bpy.data.materials.new('glass'); glass.use_nodes = True
nt = glass.node_tree; nt.nodes.clear()
g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = (0.86, 0.74, 1.0, 1); g.inputs['IOR'].default_value = 1.45; g.inputs['Roughness'].default_value = 0.02
outn = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(g.outputs[0], outn.inputs[0])
mb.materials.append(glass)

# Background: big outlined words to refract, as emissive text
def text(body, loc, size, strength, col):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0
    t = bpy.data.objects.new('t', cu); sc.collection.objects.link(t); t.location = loc; t.rotation_euler = (math.radians(90), 0, 0)
    m = bpy.data.materials.new('e'); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = col; em.inputs[1].default_value = strength
    oo = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(em.outputs[0], oo.inputs[0]); cu.materials.append(m)
text('NATURAL', (0, 3, 1.35), 1.25, 2.2, (0.55, 0.3, 1.0, 1))
text('LIFE', (0, 3, -0.05), 1.6, 3.0, (0.7, 0.45, 1.0, 1))
text('RP', (0, 3, -1.35), 1.2, 1.2, (0.35, 0.2, 0.8, 1))
# Floor glow
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -1.4))
fl = bpy.context.active_object; fm = bpy.data.materials.new('f'); fm.use_nodes = True
fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.01, 0.006, 0.02, 1)
fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
fl.data.materials.append(fm)
# Lights
def area(loc, rot, size, energy, col):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = energy; l.color = col
    lo = bpy.data.objects.new('a', l); lo.location = loc; lo.rotation_euler = rot; sc.collection.objects.link(lo)
area((2.5, -2, 3.5), (math.radians(50), 0, math.radians(35)), 2, 300, (0.8, 0.7, 1))
area((-3, -1, 1), (math.radians(80), 0, math.radians(-70)), 1.5, 200, (0.6, 0.3, 1))
area((0, 1.2, 4.5), (0, 0, 0), 1, 150, (1, 0.9, 1))
cam = bpy.data.cameras.new('c'); cam.lens = 50
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -7.2, 0.55); co.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = out
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
