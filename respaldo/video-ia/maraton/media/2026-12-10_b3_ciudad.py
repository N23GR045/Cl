# «La 18 es tuya» — previs del tráiler de Natural Life RP · Maratón Vídeo IA 2026-12-10 · Bloque 3
# Ciudad vacía de noche, 18 farolas violetas que se encienden en cadena; la 18 se queda apagada.
# Uso: python3 ciudad.py <salida_dir> <h|v> [frames:all|keys] [paso]
#   h = 16:9 (tráiler 15 s)   v = 9:16 (teaser 8 s)
import bpy, math, sys, os
from mathutils import Vector

out = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/b3/h/"
fmt = sys.argv[2] if len(sys.argv) > 2 else "h"
modo = sys.argv[3] if len(sys.argv) > 3 else "all"
paso = int(sys.argv[4]) if len(sys.argv) > 4 else 2
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
W = sc.world = bpy.data.worlds.new("noche"); W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.004, 0.012, 1)
W.node_tree.nodes["Background"].inputs[1].default_value = 1.0

bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
VIOLETA = (0.36, 0.10, 0.95)   # #7B3FE4 (morado de la marca del servidor)
def mat(n, rgb, rough=0.5, metal=0.0, emis=None, fuerza=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = fuerza
    return m
M_asfalto = mat("asfalto_mojado", (0.02, 0.02, 0.025), 0.12)      # rugosidad baja = reflejos de lluvia
M_acera = mat("acera", (0.06, 0.06, 0.065), 0.6)
M_edif = mat("edificio", (0.025, 0.025, 0.03), 0.8)
M_poste = mat("poste", (0.05, 0.05, 0.055), 0.4, 0.9)
M_linea = mat("linea_vial", (0.5, 0.5, 0.48), 0.4)
M_coche = mat("coche_sin_marca", (0.03, 0.03, 0.035), 0.2, 0.6)
M_ventana = mat("ventana", (0.0, 0.0, 0.0), 0.3, emis=(1.0, 0.62, 0.25), fuerza=1.2)
M_ambar = mat("semaforo_ambar", (0.1, 0.06, 0.0), 0.3, emis=(1.0, 0.55, 0.05), fuerza=0.0)

def caja(n, loc, dim, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = n
    o.scale = (dim[0]/2, dim[1]/2, dim[2]/2); o.data.materials.append(m); return o

# calle a lo largo de Y (hacia el fondo), ancho 10 m
caja("asfalto", (0, 60, -0.05), (10, 160, 0.1), M_asfalto)
for s in (-1, 1):
    caja("acera", (s*7, 60, 0.05), (4, 160, 0.3), M_acera)
for i in range(40):
    caja("linea", (0, -10 + i*4, 0.005), (0.15, 2, 0.01), M_linea)
# edificios con ventanas sueltas encendidas (pocas: ciudad vacía)
import random; random.seed(18)
for s in (-1, 1):
    y = -12
    while y < 140:
        w = random.uniform(8, 14); h = random.uniform(10, 34)
        caja("edif", (s*(11 + 2.5), y + w/2, h/2), (5, w - 0.6, h), M_edif)
        for k in range(random.randint(0, 3)):
            caja("ventana", (s*(8.95), y + random.uniform(1, w - 1.5), random.uniform(3, h - 2)), (0.05, 1.0, 1.4), M_ventana)
        y += w

# 18 farolas: 9 por lado, alternas, cada 7 m; orden de encendido = de cerca a lejos
farolas = []
for n in range(18):
    s = -1 if n % 2 == 0 else 1
    y = 2 + n * 3.6
    x = s * 5.6
    caja("poste", (x, y, 3), (0.18, 0.18, 6), M_poste)
    caja("brazo", (x - s*0.7, y, 6), (1.4, 0.14, 0.14), M_poste)
    mb = mat(f"bombilla_{n+1}", (0.05, 0.03, 0.08), 0.3, emis=VIOLETA, fuerza=0.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(x - s*1.3, y, 5.85))
    bom = bpy.context.object; bom.data.materials.append(mb)
    bpy.ops.object.light_add(type="POINT", location=(x - s*1.3, y, 5.4))
    luz = bpy.context.object; luz.data.color = VIOLETA; luz.data.energy = 0.0; luz.data.shadow_soft_size = 0.3
    farolas.append((mb, luz))

def enciende(n, f, parpadeo=True):
    """farola n (0..16) se enciende en el frame f con un parpadeo de fluorescente"""
    mb, luz = farolas[n]
    em = mb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    pasos = [(f-1, 0), (f, 8), (f+2, 1), (f+3, 8), (f+5, 5)] if parpadeo else [(f-1, 0), (f, 5)]
    for fr, v in pasos:
        em.default_value = v; em.keyframe_insert("default_value", frame=fr)
        luz.data.energy = v * 160; luz.data.keyframe_insert("energy", frame=fr)

# semáforo ámbar intermitente al fondo (cruce)
caja("semaforo_poste", (4.5, 70, 2.5), (0.15, 0.15, 5), M_poste)
caja("semaforo_caja", (4.5, 70, 5.2), (0.4, 0.4, 1.0), M_poste)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(4.5, 69.78, 5.2)); bpy.context.object.data.materials.append(M_ambar)
am = M_ambar.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for fr in range(0, 400, 24):
    am.default_value = 8; am.keyframe_insert("default_value", frame=fr)
    am.default_value = 0; am.keyframe_insert("default_value", frame=fr + 12)

# coche sin marca aparcado, puerta del conductor abierta (alguien espera)
caja("coche", (3.6, 22, 0.75), (2.0, 4.4, 1.0), M_coche)
caja("cabina", (3.6, 21.6, 1.55), (1.8, 2.4, 0.7), M_coche)
puerta = caja("puerta", (2.3, 22.6, 1.0), (0.08, 1.2, 0.9), M_coche); puerta.rotation_euler.z = math.radians(-40)

# --- guion de encendido (24 fps) ---
H = fmt == "h"
if H:
    # P1 0–36 macro farola 1 | P2 36–108 general, cadena 2..9 | P3 108–156 coche+semáforo, 10..12
    # P4 156–216 lateral, 13..17 a ritmo creciente | P5 216–252 cenital, silencio | P6 252–288 la 18 parpadea y muere | P7 288–360 título
    enciende(0, 14)
    for i, f in enumerate(range(48, 104, 7)): enciende(1 + i, f, parpadeo=False)
    for i, f in enumerate((116, 130, 144)): enciende(9 + i, f, parpadeo=False)
    for i, f in enumerate((160, 176, 188, 198, 206)): enciende(12 + i, f)
    mb, luz = farolas[17]; em = mb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for fr, v in [(258, 0), (262, 6), (264, 0), (270, 3), (271, 0)]:
        em.default_value = v; em.keyframe_insert("default_value", frame=fr)
        luz.data.energy = v*160; luz.data.keyframe_insert("energy", frame=fr)
    sc.frame_start, sc.frame_end = 1, 360
else:
    # teaser vertical 8 s: V1 0–24 gancho (la 18 parpadea y muere, texto 18) | V2 24–96 cadena rápida 1..17 | V3 96–144 pausa + «la 18 es tuya» | V4 144–192 título
    mb, luz = farolas[17]; em = mb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for fr, v in [(1, 7), (6, 0), (9, 6), (11, 0), (16, 3), (17, 0), (96, 0), (126, 0)]:
        em.default_value = v; em.keyframe_insert("default_value", frame=fr)
        luz.data.energy = v*160; luz.data.keyframe_insert("energy", frame=fr)
    for i in range(17): enciende(i, 28 + i*4, parpadeo=(i % 4 == 0))
    sc.frame_start, sc.frame_end = 1, 192

# --- cámaras por plano ---
def cam(n, loc, mira, lente):
    d = bpy.data.cameras.new(n); d.lens = lente; d.clip_end = 400
    o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); o.location = loc
    dirv = Vector(mira) - Vector(loc); o.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler(); return o
def anima(o, f0, f1, loc0, loc1, mira0, mira1):
    for f, l, m in ((f0, loc0, mira0), (f1, loc1, mira1)):
        o.location = l; o.rotation_euler = (Vector(m) - Vector(l)).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)

bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
if H:
    planos = []
    c = cam("P1_macro", (-1.0, -3.0, 4.6), (-4.3, 2, 5.85), 85); anima(c, 1, 36, (-1.0, -3.2, 4.6), (-1.3, -2.4, 4.8), (-4.3, 2, 5.85), (-4.3, 2, 5.85)); planos.append((1, c))
    c = cam("P2_general", (0, -8, 1.2), (0, 40, 3), 24); anima(c, 37, 108, (0, -8, 1.0), (0, -2, 1.3), (0, 40, 3), (0, 46, 3.2)); planos.append((37, c))
    c = cam("P3_coche", (1.2, 14, 0.6), (4.5, 70, 4), 50); anima(c, 109, 156, (1.0, 14, 0.6), (1.4, 15.5, 0.7), (4.5, 70, 4), (4.5, 70, 4.5)); planos.append((109, c))
    c = cam("P4_lateral", (-3.5, 30, 1.4), (5.6, 60, 5), 35); anima(c, 157, 216, (-3.5, 28, 1.4), (-3.0, 40, 1.6), (5.6, 54, 5), (5.6, 66, 5)); planos.append((157, c))
    c = cam("P5_cenital", (0, 58, 40), (0, 62, 0), 28); anima(c, 217, 252, (0, 58, 40), (0, 59, 36), (0, 62, 0), (0, 62, 0)); planos.append((217, c))
    c = cam("P6_la18", (-1, 56, 4.5), (5.6 - 1.3, 63.2, 5.85), 70); anima(c, 253, 288, (-1, 55.5, 4.4), (0.8, 59.5, 5.0), (4.3, 63.2, 5.85), (4.3, 63.2, 5.85)); planos.append((253, c))
    c = cam("P7_titulo", (0, -6, 9), (0, 60, 2), 30); anima(c, 289, 360, (0, -6, 9), (0, -6, 12), (0, 60, 2), (0, 60, 0)); planos.append((289, c))
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
else:
    planos = []
    c = cam("V1_gancho", (2.4, 60.5, 4.8), (4.3, 63.2, 5.85), 60); anima(c, 1, 24, (2.4, 60.5, 4.8), (2.6, 61.2, 5.0), (4.3, 63.2, 5.85), (4.3, 63.2, 5.85)); planos.append((1, c))
    c = cam("V2_cadena", (0, -6, 1.0), (0, 40, 4), 20); anima(c, 25, 96, (0, -6, 1.0), (0, 4, 1.6), (0, 40, 4), (0, 50, 4)); planos.append((25, c))
    c = cam("V3_pausa", (1.0, 57, 2.0), (4.3, 63.2, 5.85), 40); anima(c, 97, 144, (1.0, 57, 2.0), (1.6, 58.6, 2.4), (4.3, 63.2, 5.85), (4.3, 63.2, 5.85)); planos.append((97, c))
    c = cam("V4_titulo", (0, -6, 10), (0, 60, 2), 24); anima(c, 145, 192, (0, -6, 10), (0, -6, 13), (0, 60, 2), (0, 60, 0)); planos.append((145, c))
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
for f, c in planos:
    m = sc.timeline_markers.new(c.name, frame=f); m.camera = c

# --- render ---
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
ee = sc.eevee
for a, v in (("taa_render_samples", int(os.environ.get("MUESTRAS", "8"))), ("use_bloom", True), ("use_raytracing", True)):
    if hasattr(ee, a):
        try: setattr(ee, a, v)
        except Exception: pass
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items] else "None"
sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 85
# niebla ligera: volumen en el mundo
vol = W.node_tree.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = 0.0025
W.node_tree.links.new(vol.outputs[0], W.node_tree.nodes["World Output"].inputs["Volume"])

if modo == "keys":
    fr = [p[0] + 18 for p in planos] if H else [12, 60, 120, 170]
    if H: fr = [20, 90, 140, 205, 240, 266, 330]
else:
    fr = list(range(sc.frame_start, sc.frame_end + 1, paso))
for f in fr:
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
print("OK", len(fr))
