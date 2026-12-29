# IA Visual · Sesión 19 — Plató del gancho (Blender 5.x por bpy, Cycles CPU)
# Maqueta original: una mano de bloques deja caer un disco de freno genérico sobre un banco.
# 9:16 a 540x960, 24 fps, 96 fotogramas (4 s). La mano entra en f20 y golpea en f34.
# Uso: python3 s19-gancho-blender.py SALIDA_DIR [--fotograma N]
import sys, math, os
import bpy

out = sys.argv[1] if len(sys.argv) > 1 else "s19-frames"
solo = int(sys.argv[sys.argv.index("--fotograma") + 1]) if "--fotograma" in sys.argv else None
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = 24; sc.frame_start, sc.frame_end = 0, 95
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.6
sc.render.image_settings.file_format = 'PNG'

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.007, 1)

def mat(nombre, color, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m

def ruido(m, escala=40, fuerza=0.35):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = escala
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value = 0.45; r.inputs[4].default_value = 0.45 + fuerza
    nt.links.new(n.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])

# Banco y pared
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0.6, 0))
banco = bpy.context.object; mb = mat("banco", (0.018, 0.017, 0.016), 0.5, 0.0); ruido(mb, 60, 0.4); banco.data.materials.append(mb)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 1.4, 1.0), rotation=(math.radians(90), 0, 0))
pared = bpy.context.object; pared.data.materials.append(mat("pared", (0.006, 0.007, 0.009), 0.95))

# Disco de freno genérico: pista + campana
mdisco = mat("disco", (0.16, 0.1, 0.07), 0.38, 0.9); ruido(mdisco, 25, 0.3)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.14, depth=0.026, location=(0, 0, 0))
pista = bpy.context.object; pista.data.materials.append(mdisco)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.075, depth=0.04, location=(0, 0, 0.03))
campana = bpy.context.object; campana.data.materials.append(mdisco); campana.parent = pista
for o in (pista, campana):
    bv = o.modifiers.new("b", 'BEVEL'); bv.width = 0.003; bv.segments = 2

# Mano de bloques (maqueta, no anatómica): palma + cuatro dedos + pulgar
mpiel = mat("piel", (0.42, 0.27, 0.2), 0.55); ruido(mpiel, 90, 0.2)
mano = bpy.data.objects.new("mano", None); sc.collection.objects.link(mano); mano.scale = (1.35, 1.35, 1.35)
def bloque(loc, esc, rot=(0, 0, 0), nivel=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object; o.scale = esc; o.parent = mano; o.data.materials.append(mpiel)
    m = o.modifiers.new("b", 'BEVEL'); m.width = min(esc) * 0.45; m.segments = 5
    bpy.ops.object.shade_smooth(); return o
bloque((0, 0, 0.022), (0.09, 0.095, 0.032))                       # palma
for x, largo in [(-0.031, 0.068), (-0.0105, 0.078), (0.0105, 0.074), (0.031, 0.06)]:
    bloque((x, 0.04 + largo / 2, 0.012), (0.019, largo, 0.019), (-14, 0, 0))   # dedos, un poco curvados
bloque((-0.052, 0.012, 0.012), (0.022, 0.055, 0.021), (0, 0, 38))  # pulgar
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.033, depth=0.3, location=(0, -0.19, 0.06), rotation=(math.radians(75), 0, 0))
brazo = bpy.context.object; brazo.parent = mano; brazo.data.materials.append(mpiel)
bpy.ops.object.shade_smooth()

def key(o, f, loc, rot=(0, 0, 0)):
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)

# Mano: fuera de cuadro hasta f20, entra rápida, golpea en f34, se queda y se retira
key(mano, 0, (0.75, -0.05, 0.62), (20, -10, 125)); key(mano, 20, (0.75, -0.05, 0.62), (20, -10, 125))
key(mano, 28, (0.16, 0.0, 0.2), (10, -6, 105)); key(mano, 34, (0.0, 0.02, 0.055), (0, 0, 98))
key(mano, 50, (0.0, 0.02, 0.058), (0, 0, 98)); key(mano, 62, (0.08, 0.0, 0.16), (8, 0, 104))
key(mano, 80, (0.7, -0.05, 0.55), (20, -10, 125)); key(mano, 95, (0.7, -0.05, 0.55), (20, -10, 125))
# Disco: viaja bajo la palma hasta el golpe y se queda con un rebote corto
key(pista, 0, (0.75, -0.05, 0.57), (14, -8, 30)); key(pista, 20, (0.75, -0.05, 0.57), (14, -8, 30))
key(pista, 28, (0.16, 0.0, 0.15), (7, -4, 12)); key(pista, 34, (0.0, 0.02, 0.013), (0, 0, 6))
key(pista, 37, (0.0, 0.02, 0.019), (0.8, 0, 6)); key(pista, 40, (0.0, 0.02, 0.013), (0, 0, 6)); key(pista, 95, (0.0, 0.02, 0.013), (0, 0, 6))
for o in (mano, pista):
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'

# Luces: dura cálida arriba a la izquierda, contra fría desde el fondo
bpy.ops.object.light_add(type='AREA', location=(-0.55, -0.2, 0.75)); k = bpy.context.object
k.data.energy = 22; k.data.size = 0.18; k.data.color = (1.0, 0.78, 0.52)
k.rotation_euler = (math.radians(45), math.radians(-40), 0)
bpy.ops.object.light_add(type='AREA', location=(0.4, 1.1, 0.5)); r = bpy.context.object
r.data.energy = 14; r.data.size = 0.8; r.data.color = (0.5, 0.68, 1.0)
r.rotation_euler = (math.radians(-60), math.radians(20), 0)

# Cámara baja, a ras de banco, 35 mm, con sacudida corta al golpe
cam_d = bpy.data.cameras.new("c"); cam_d.lens = 35; cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
foco = bpy.data.objects.new("foco", None); sc.collection.objects.link(foco); foco.location = (0, 0.02, 0.03)
cam_d.dof.focus_object = foco
base = (0.0, -0.72, 0.13)
t = cam.constraints.new('TRACK_TO'); obj = bpy.data.objects.new("mira", None); sc.collection.objects.link(obj)
obj.location = (0, 0.05, 0.16); t.target = obj
sacudida = {0: 0, 33: 0, 34: 0.008, 35: -0.006, 36: 0.004, 37: -0.002, 38: 0}
for f, dz in sacudida.items():
    cam.location = (base[0], base[1], base[2] + dz); cam.keyframe_insert("location", frame=f)

frames = [solo] if solo is not None else range(sc.frame_start, sc.frame_end + 1)
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
print("listo", out)
