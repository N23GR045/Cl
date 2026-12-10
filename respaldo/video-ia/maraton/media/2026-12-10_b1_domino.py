# Previs «Bucle de dominó» — Maratón Vídeo IA 2026-12-10 · Bloque 1
# Uso: python3 domino.py [workbench|eevee] [salida]
import bpy, math, sys
from mathutils import Vector

modo = sys.argv[1] if len(sys.argv) > 1 else "workbench"
out = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/work/b1/render/f_"
FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 8 * FPS
sc.render.resolution_x, sc.render.resolution_y = 540, 960

def mat(name, rgb, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

M_mesa = mat("roble", (0.33, 0.2, 0.11), 0.6)
M_dom = mat("marfil", (0.86, 0.82, 0.72), 0.35)
M_taza = mat("ceramica", (0.92, 0.92, 0.9), 0.15)
M_cafe = mat("cafe", (0.05, 0.025, 0.01), 0.05)
M_suelo = mat("suelo", (0.12, 0.12, 0.13), 0.8)
M_pared = mat("pared", (0.55, 0.5, 0.45), 0.9)

def caja(name, size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    return o

# Mesa (borde delantero en y = -0.32), suelo 0.75 m más abajo, pared al fondo
caja("mesa", (1.4, 0.9, 0.04), (0, 0.13, -0.02), M_mesa)
caja("suelo", (6, 6, 0.01), (0, 0, -0.76), M_suelo)
caja("pared", (6, 0.05, 3), (0, 1.2, 0.7), M_pared)

# Dominó en casi círculo: hueco abajo (junto al borde) donde está la taza
R, N = 0.24, 44
a0, a1 = math.radians(-78), math.radians(258)
H, W, T = 0.1, 0.05, 0.016
fichas = []
for i in range(N):
    a = a0 + (a1 - a0) * i / (N - 1)
    p = Vector((R * math.cos(a), R * math.sin(a), 0))
    tang = Vector((-math.sin(a), math.cos(a), 0))  # sentido de caída (antihorario)
    piv = bpy.data.objects.new(f"piv{i}", None); sc.collection.objects.link(piv)
    piv.location = p + tang * (T / 2)
    piv.rotation_euler = (0, 0, a)  # eje X local = radial, Y local = tangente
    d = caja(f"ficha{i}", (W, T, H), (0, 0, 0), M_dom)
    d.parent = piv; d.location = (0, -T / 2, H / 2)
    fichas.append(piv)

# Tiempos de caída: intervalos que se acortan (0,13 s → 0,07 s): la escalera de ritmo
t, tiempos = 0.15, []
for i in range(N):
    tiempos.append(t)
    t += 0.13 - 0.06 * (i / (N - 1))
gap = 0.06
lean = math.degrees(math.asin(min(1, (gap - T) / H))) + 6
for i, piv in enumerate(fichas):
    f0 = 1 + tiempos[i] * FPS
    piv.rotation_euler = (0, 0, piv.rotation_euler.z)
    piv.keyframe_insert("rotation_euler", frame=f0)
    ang = 72 if i < N - 1 else 14  # la última solo se apoya en la taza
    dur = 0.22 if i < N - 1 else 0.3
    piv.rotation_euler = (math.radians(ang), 0, piv.rotation_euler.z)
    piv.keyframe_insert("rotation_euler", frame=f0 + dur * FPS)
f_ultima = 1 + tiempos[-1] * FPS

# Taza en el hueco, medio plato fuera de la mesa
taza = bpy.data.objects.new("taza_piv", None); sc.collection.objects.link(taza)
taza.location = (0, -0.285, 0)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.008, location=(0, 0, 0.004))
plato = bpy.context.object; plato.data.materials.append(M_taza); plato.parent = taza
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.085, location=(0, 0, 0.05))
cuerpo = bpy.context.object; cuerpo.data.materials.append(M_taza); cuerpo.parent = taza
bpy.ops.mesh.primitive_cylinder_add(radius=0.036, depth=0.002, location=(0, 0, 0.085))
cafe = bpy.context.object; cafe.data.materials.append(M_cafe); cafe.parent = taza
bpy.ops.mesh.primitive_torus_add(major_radius=0.02, minor_radius=0.006, location=(-0.055, 0, 0.05), rotation=(math.radians(90), 0, 0))
asa = bpy.context.object; asa.data.materials.append(M_taza); asa.parent = taza

# Pausa (silencio) 5,4–6,0 s; giro de la taza 6,0–7,0 s; el asa toca la primera ficha a 7,4 s
def kz(fr, z, tilt=0):
    taza.rotation_euler = (math.radians(tilt), 0, math.radians(z))
    taza.keyframe_insert("rotation_euler", frame=fr)
kz(1, 225); kz(6.0 * FPS, 225); kz(6.2 * FPS, 250, 4); kz(6.6 * FPS, 380, -3); kz(7.0 * FPS, 500, 1.5); kz(7.5 * FPS, 570, 0); kz(7.8 * FPS, 585, 0)
# Trampa de bucle: la ficha 1 se repone en el corte P6→P7 y el asa la vuelve a empujar (fotograma final = fotograma 1)
p0 = fichas[0]; z0 = p0.rotation_euler.z
for fr, ang in ((7.0 * FPS - 1, 72), (7.0 * FPS, 0), (7.82 * FPS, 0), (8 * FPS + 4, 30)):
    p0.rotation_euler = (math.radians(ang), 0, z0); p0.keyframe_insert("rotation_euler", frame=fr)

# Luz de ventana desde la izquierda + relleno frío
bpy.ops.object.light_add(type="AREA", location=(-1.2, -0.3, 0.9), rotation=(0, math.radians(-55), 0))
k = bpy.context.object; k.data.energy = 220; k.data.size = 1.2; k.data.color = (1, 0.9, 0.78)
bpy.ops.object.light_add(type="AREA", location=(1, -1, 0.6))
f = bpy.context.object; f.data.energy = 40; f.data.color = (0.75, 0.85, 1)
f.rotation_euler = (math.radians(60), 0, math.radians(45))

def cam(name, loc, mira, lente):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(c)
    c.location = loc; c.data.lens = lente
    d = Vector(mira) - Vector(loc); c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return c

pf = fichas[0].location; pu = fichas[-1].location
planos = [  # (segundo de inicio, cámara)
    (0.0, cam("P1_macro_gancho", (0.03, -0.06, 0.035), (0.015, -0.27, 0.03), 32)),
    (1.0, cam("P2_cenital", (0, -0.02, 1.0), (0, -0.02, 0), 32)),
    (3.0, cam("P3_travelling", (-0.12, 0.5, 0.11), (-0.12, 0.18, 0.03), 35)),
    (4.2, cam("P4_ultima", (-0.36, -0.52, 0.07), (-0.03, -0.26, 0.04), 55)),
    (6.0, cam("P6_borde", (0.0, -0.75, -0.05), (0, -0.28, 0.03), 60)),
    (7.0, cam("P7_bucle", (0.03, -0.06, 0.035), (0.015, -0.27, 0.03), 32)),
]
planos[1][1].rotation_euler = (0, 0, 0)  # cenital con el borde de la mesa abajo
# El P3 se mueve: acompaña la ola de caída por la izquierda del círculo (Track To a un objetivo animado)
c3 = planos[2][1]
obj = bpy.data.objects.new("P3_objetivo", None); sc.collection.objects.link(obj)
tc = c3.constraints.new("TRACK_TO"); tc.target = obj; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
for fr, cl, ol in ((3 * FPS, (-0.05, 0.55, 0.12), (-0.12, 0.2, 0.03)), (4.2 * FPS, (-0.55, 0.0, 0.1), (-0.23, -0.1, 0.03))):
    c3.location = cl; obj.location = ol
    c3.keyframe_insert("location", frame=fr); obj.keyframe_insert("location", frame=fr)
for s, c in planos:
    m = sc.timeline_markers.new(c.name, frame=int(1 + s * FPS)); m.camera = c
sc.camera = planos[0][1]
import os
if os.environ.get("CENITAL"):
    sc.timeline_markers.clear(); sc.camera = planos[1][1]

if modo == "eevee":
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"
    sh.show_shadows = True; sh.show_cavity = True
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = out
bpy.ops.wm.save_as_mainfile(filepath="/home/claude/work/b1/domino.blend")
if len(sys.argv) > 3:  # fotogramas sueltos
    for fr in map(int, sys.argv[3].split(",")):
        sc.frame_set(fr); sc.render.filepath = f"{out}{fr:04d}"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
