# Previs «El barquito y la alcantarilla» — 8 s, 24 fps, 3 planos. Blender 5.x (bpy)
import bpy, math, sys, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "/tmp/barquito"
STILLS = "--stills" in sys.argv
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 192

def mat(name, col, rough=0.5, metal=0.0, emit=None, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if trans: b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m

def box(name, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    return o

# Calle: asfalto, bordillo, cuneta con agua (el agua corre de izquierda a derecha, +X)
asf = mat("asfalto", (0.03, 0.035, 0.045), rough=0.15)
piedra = mat("piedra", (0.25, 0.25, 0.27), rough=0.6)
agua = mat("agua", (0.05, 0.09, 0.14), rough=0.03, trans=0.3)
hierro = mat("hierro", (0.02, 0.02, 0.02), rough=0.35, metal=0.9)
papel = mat("papel", (0.92, 0.92, 0.88), rough=0.8)
rojo = mat("raya", (0.75, 0.05, 0.04), rough=0.7)
hoja = mat("hoja", (0.85, 0.6, 0.05), rough=0.6)
farola = mat("farola", (1, 0.6, 0.25), emit=((1, 0.55, 0.2), 40))

box("asfalto", (0, 1.5, -0.06), (12, 2, 0.05), asf)
box("bordillo", (0, -0.55, 0.08), (12, 0.25, 0.2), piedra)
box("cuneta", (0, 0, -0.05), (12, 0.35, 0.03), piedra)
water = box("agua", (0, 0, -0.005), (12, 0.33, 0.004), agua)
# Rejilla de la alcantarilla en x = 2.2 (agujero oscuro + barrotes)
box("hueco", (2.2, 0, -0.012), (0.45, 0.34, 0.006), mat("negro", (0, 0, 0), rough=1))
for i in range(9):
    box(f"barra{i}", (2.2 - 0.4 + i * 0.1, 0, 0.0), (0.018, 0.34, 0.012), hierro)

# Barquito de papel: casco en cuña + vela triangular + raya roja
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.09, radius2=0.05, depth=0.05, location=(0, 0, 0))
boat = bpy.context.object; boat.name = "barquito"; boat.rotation_euler = (math.pi, 0, math.pi/4)
boat.scale = (1.6, 0.8, 1); boat.data.materials.append(papel)
bpy.ops.object.transform_apply(rotation=True, scale=True)
bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.06, depth=0.11, location=(0, 0, 0.07))
vela = bpy.context.object; vela.scale = (1.2, 0.08, 1); vela.data.materials.append(papel); vela.parent = boat
box("raya", (0, -0.065, 0.005), (0.09, 0.003, 0.008), rojo).parent = boat
# Hoja-balsa
bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.16, fill_type='NGON', location=(0, 0, 0.004))
leaf = bpy.context.object; leaf.name = "hoja"; leaf.scale = (1.4, 0.8, 1); leaf.data.materials.append(hoja)

def key(o, f, loc=None, rot=None):
    if loc: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)

# Barco: deriva y gira (gancho), acelera hacia la rejilla, se inclina en el borde (grieta),
# la hoja se mete debajo (impacto) y pasan juntos por encima (calma)
key(boat, 1, (-1.2, 0.03, 0.02), (0, 0, 0))
key(boat, 60, (-0.6, -0.02, 0.02), (0, 0, math.radians(200)))
key(boat, 120, (1.65, 0.0, 0.02), (0, 0, math.radians(360)))
key(boat, 140, (1.85, 0.0, -0.005), (0, math.radians(14), math.radians(362)))  # proa cae
key(boat, 152, (1.95, 0.0, 0.03), (0, 0, math.radians(362)))                 # la hoja la levanta
key(boat, 192, (3.1, 0.02, 0.03), (0, 0, math.radians(380)))
key(leaf, 1, (-1.7, 0.27, 0.004)); key(leaf, 118, (1.05, 0.26, 0.004))
key(leaf, 146, (1.95, 0.0, 0.006)); key(leaf, 192, (3.1, 0.02, 0.006))
for o in (boat, leaf):
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'

# Luz: cielo azul frío + farola ámbar al fondo
w = bpy.data.worlds.new("cielo"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.08, 0.14, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(5, 2.5, 1.2)); bpy.context.object.data.materials.append(farola)
bpy.ops.object.light_add(type='AREA', location=(0, 1, 3)); L = bpy.context.object; L.data.energy = 120; L.data.color = (0.6, 0.75, 1)
bpy.ops.object.light_add(type='POINT', location=(4.5, 2, 1)); bpy.context.object.data.energy = 60; bpy.context.object.data.color = (1, 0.6, 0.3)

def cam(name, loc, target, lens, f0, track=None):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.name = name; c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 2.0
    t = track or boat; c.data.dof.focus_object = t
    con = c.constraints.new('TRACK_TO'); con.target = t; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    m = sc.timeline_markers.new(name, frame=f0); m.camera = c
    return c
c1 = cam("P1_macro", (-1.8, 0.45, 0.16), None, 85, 1)           # gancho: macro, el barco gira
c2 = cam("P2_bajo", (-0.3, 0.9, 0.18), None, 28, 61)             # contexto+presión: se ve la rejilla delante
c3 = cam("P3_lateral", (2.0, 0.7, 0.14), None, 50, 133)          # grieta+impacto+calma
key(c1, 1, (-1.8, 0.45, 0.16)); key(c1, 60, (-1.1, 0.38, 0.12))
key(c2, 61, (-0.3, 0.9, 0.18)); key(c2, 132, (0.6, 0.8, 0.12))   # push-in: la amenaza se acerca
key(c3, 133, (2.0, 0.7, 0.14)); key(c3, 192, (2.9, 0.7, 0.16))

sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l for l in []] else sc.view_settings.look
if STILLS:
    for f in (30, 100, 140, 175):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/still_{f:03d}.png"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = f"{OUT}/f_"; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(animation=True)
