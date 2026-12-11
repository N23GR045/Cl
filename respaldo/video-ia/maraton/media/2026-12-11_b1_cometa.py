# Fotogramas clave «La cometa del plátano» — 9:16, 2 planos (atrapada / libre). Blender 5.x (bpy)
import bpy, math, sys, os, random
OUT = sys.argv[sys.argv.index("--")+1]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; random.seed(4)

def mat(n, c, r=0.6, e=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r
    if e: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = e
    return m
corteza = mat("corteza", (0.2, 0.17, 0.13), 0.9); rojo = mat("rojo", (0.8, 0.06, 0.05)); blanco = mat("blanco", (0.9, 0.9, 0.88))
hojam = mat("hoja", (0.85, 0.6, 0.05)); teja = mat("teja", (0.55, 0.22, 0.12), 0.8); cuerda = mat("cuerda", (0.9, 0.85, 0.7))

def cyl(a, b, r, m):
    import mathutils
    a, b = mathutils.Vector(a), mathutils.Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); return o

def branch(p, d, l, r, depth):
    import mathutils
    end = mathutils.Vector(p) + mathutils.Vector(d).normalized() * l
    cyl(p, end, r, corteza)
    if depth == 0:
        bpy.ops.mesh.primitive_circle_add(vertices=6, radius=0.12, fill_type='NGON', location=end)
        bpy.context.object.data.materials.append(hojam); return
    for _ in range(2):
        nd = mathutils.Vector(d).normalized() + mathutils.Vector((random.uniform(-.8, .8), random.uniform(-.5, .5), random.uniform(0.1, .6)))
        branch(end, nd, l * 0.72, r * 0.62, depth - 1)

def kite(loc, rot, s=1):
    import bmesh
    me = bpy.data.meshes.new("cometa"); o = bpy.data.objects.new("cometa", me); sc.collection.objects.link(o)
    bm = bmesh.new(); v = [bm.verts.new(p) for p in [(0, 0, .9), (.45, 0, 0), (0, 0, -1.2), (-.45, 0, 0)]]
    c = bm.verts.new((0, 0, 0)); bm.faces.new([v[0], v[1], c]); bm.faces.new([v[2], v[3], c]); bm.faces.new([v[1], v[2], c]); bm.faces.new([v[3], v[0], c])
    bm.to_mesh(me); me.materials.append(rojo); me.materials.append(blanco)
    for i, f in enumerate(me.polygons): f.material_index = i % 2
    o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s)
    # cola con lazos
    import mathutils
    base = mathutils.Vector(loc) + mathutils.Vector((0, 0, -1.2 * s))
    for i in range(7):
        p = base + mathutils.Vector((math.sin(i * .9) * .25 * s, 0, -i * .35 * s))
        bpy.ops.mesh.primitive_cube_add(size=.12 * s, location=p); bpy.context.object.data.materials.append(rojo if i % 2 else blanco)
    return o

def cam(loc, target, lens):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.data.lens = lens; sc.camera = c
    t = c.constraints.new('TRACK_TO'); t.target = target; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'

w = bpy.data.worlds.new("cielo"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 432, 768

# Plano A: contrapicado, cometa atrapada en el árbol, cielo de tormenta
branch((0, 0, -6), (0, 0, 1), 4, .35, 5)
k = kite((0.6, 0, 1.6), (0, math.radians(18), 0), .8)
cyl((0.6, 0, 0.6), (0.9, -0.2, -2.5), .015, cuerda)  # cuerda rota colgando
bg.inputs[0].default_value = (0.22, 0.24, 0.27, 1); bg.inputs[1].default_value = 1.2
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30))); bpy.context.object.data.energy = 2
cam((2.2, -5.5, -4.5), k, 22)
sc.render.filepath = f"{OUT}/A_atrapada.png"; bpy.ops.render.render(write_still=True)

# Plano B: cenital de tejados, la cometa libre con luz cálida baja
for o in list(sc.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o)
for x in range(-4, 5):
    for y in range(-3, 9):
        h = random.uniform(0.6, 2.2)
        bpy.ops.mesh.primitive_cube_add(location=(x * 1.3, y * 1.3, h / 2 - 6)); o = bpy.context.object
        o.scale = (.6, .6, h / 2); o.data.materials.append(teja)
k = kite((0, 2, 2.5), (0, math.radians(-15), 0), 1.2)
for i in range(14):
    bpy.ops.mesh.primitive_circle_add(vertices=6, radius=.1, fill_type='NGON', location=(random.uniform(-2, 2), random.uniform(0, 4), random.uniform(0, 3)), rotation=(random.random() * 3, random.random() * 3, 0))
    bpy.context.object.data.materials.append(hojam)
bg.inputs[0].default_value = (0.45, 0.5, 0.6, 1); bg.inputs[1].default_value = 1.0
for o in sc.objects:
    if o.type == 'LIGHT': o.data.energy = 4; o.data.color = (1, .75, .5); o.rotation_euler = (math.radians(75), 0, math.radians(-70))
cam((1.2, -3.2, 3.6), k, 26)
sc.render.filepath = f"{OUT}/B_libre.png"; bpy.ops.render.render(write_still=True)
