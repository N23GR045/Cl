# Previs «El chillido que avisa» — Maratón Vídeo IA 2026-12-10 · Bloque 2
# Explicativo 9:16 de 15 s para Averías Comunes: la lámina chivata de la pastilla de freno.
# Uso: python3 frenos.py [workbench|eevee] [salida] [frame_inicial] [frame_final]
import bpy, math, sys
from mathutils import Vector

modo = sys.argv[1] if len(sys.argv) > 1 else "workbench"
out = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/work/b2/render/f_"
fa = int(sys.argv[3]) if len(sys.argv) > 3 else 1
fb = int(sys.argv[4]) if len(sys.argv) > 4 else 360
FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = fa, fb
sc.render.resolution_x, sc.render.resolution_y = 540, 960
W = sc.world = bpy.data.worlds.new("mundo")
W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.012, 0.014, 1)
W.color = (0.012, 0.012, 0.014)

def mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 0.0
    m.diffuse_color = (*rgb, 1)
    return m

M_disco = mat("acero_disco", (0.55, 0.55, 0.57), 0.32, 1.0)
M_buje = mat("buje", (0.18, 0.18, 0.2), 0.5, 1.0)
M_pinza = mat("pinza", (0.75, 0.1, 0.08), 0.4, 0.2)
M_pasti = mat("ferodo", (0.16, 0.14, 0.12), 0.9)
M_placa = mat("placa", (0.32, 0.33, 0.35), 0.4, 1.0)
M_chiva = mat("lamina", (1.0, 0.78, 0.24), 0.3, 1.0, emit=(1.0, 0.25, 0.1))
M_neum = mat("goma", (0.03, 0.03, 0.035), 0.85)
M_llanta = mat("llanta", (0.7, 0.7, 0.72), 0.25, 1.0)
M_suelo = mat("suelo", (0.06, 0.06, 0.07), 0.8)

def suave(o):
    for p in o.data.polygons: p.use_smooth = True

# Disco (eje Y): radio 1.4, grosor 0.14, con ranuras radiales como marca de giro
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.4, depth=0.14, rotation=(math.pi/2, 0, 0))
disco = bpy.context.object; disco.name = "disco"; disco.data.materials.append(M_disco); suave(disco)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
for i in range(6):
    a = i * math.pi / 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.05*math.cos(a), -0.075, 1.05*math.sin(a)))
    r = bpy.context.object; r.scale = (0.5, 0.012, 0.035); r.rotation_euler = (0, -a, 0)
    r.data.materials.append(M_buje); r.parent = disco
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.55, depth=0.3, rotation=(math.pi/2, 0, 0))
buje = bpy.context.object; buje.data.materials.append(M_buje); buje.parent = disco; suave(buje)
for i in range(5):
    a = i * 2*math.pi/5
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.06, depth=0.42, location=(0.32*math.cos(a), 0, 0.32*math.sin(a)), rotation=(math.pi/2, 0, 0))
    e = bpy.context.object; e.data.materials.append(M_llanta); e.parent = disco
disco.rotation_mode = "XYZ"
disco.keyframe_insert("rotation_euler", frame=1)
disco.rotation_euler = (0, -math.radians(360*9), 0)   # gira durante todo el clip
disco.keyframe_insert("rotation_euler", frame=360)
def lineal(o):
    try:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
    except Exception:
        for lay in o.animation_data.action.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "LINEAR"
lineal(disco)

# Pastilla exterior (lado -Y) arriba del disco, centrada en z=1.1
Z0 = 1.1
def pastilla_grosor(t):  # t en fotogramas → grosor del ferodo
    if t <= 120 or t >= 324: return 0.26
    if t >= 200: return 0.115
    u = (t - 120) / 80
    return 0.26 - (0.26 - 0.115) * (u*u*(3-2*u))
cara = -0.07  # cara exterior del disco
bpy.ops.mesh.primitive_cube_add(size=1)
ferodo = bpy.context.object; ferodo.name = "ferodo"; ferodo.data.materials.append(M_pasti)
bpy.ops.mesh.primitive_cube_add(size=1)
placa = bpy.context.object; placa.name = "placa"; placa.data.materials.append(M_placa)
bpy.ops.mesh.primitive_cube_add(size=1)
chiva = bpy.context.object; chiva.name = "lamina_chivata"; chiva.data.materials.append(M_chiva)
L_CHIVA = 0.12
for f in list(range(1, 361, 4)) + [200, 224, 226, 323, 324]:
    g = pastilla_grosor(f)
    ferodo.scale = (0.95, g, 0.42); ferodo.location = (0, cara - g/2, Z0)
    placa.scale = (1.05, 0.06, 0.5); placa.location = (0, cara - g - 0.03, Z0)
    # lámina: sale de la placa hacia el disco por el borde delantero de la pastilla
    chiva.scale = (0.035, L_CHIVA, 0.08); chiva.location = (0.5, cara - g + L_CHIVA/2 - 0.0, Z0 + 0.12)
    for o, props in ((ferodo, ("scale", "location")), (placa, ("location",)), (chiva, ("location",))):
        for p in props: o.keyframe_insert(p, frame=f)
chiva.scale = (0.035, L_CHIVA, 0.08)
# destello de la lámina al tocar (f 224-264) y en el gancho (f 1-24)
bsdf = M_chiva.node_tree.nodes["Principled BSDF"]
for f, v in ((1, 0), (4, 8), (20, 8), (24, 0), (224, 0), (226, 10), (262, 10), (264, 0)):
    bsdf.inputs["Emission Strength"].default_value = v
    bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    M_chiva.diffuse_color = (1.0, 0.15, 0.05, 1) if v else (1.0, 0.78, 0.24, 1)
    M_chiva.keyframe_insert("diffuse_color", frame=f)

# Pinza (se «vuelve rayos X» en el plano 3: se oculta)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, Z0 + 0.05))
pinza = bpy.context.object; pinza.name = "pinza"; pinza.scale = (1.25, 0.95, 0.75); pinza.data.materials.append(M_pinza)
bev = pinza.modifiers.new("bisel", "BEVEL"); bev.width = 0.12; bev.segments = 4
# Neumático y llanta
bpy.ops.mesh.primitive_torus_add(major_radius=2.15, minor_radius=0.55, major_segments=96, minor_segments=24, rotation=(math.pi/2, 0, 0), location=(0, -0.2, 0))
neum = bpy.context.object; neum.data.materials.append(M_neum); suave(neum)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.75, depth=0.08, rotation=(math.pi/2, 0, 0), location=(0, -0.62, 0))
cara_llanta = bpy.context.object; cara_llanta.data.materials.append(M_llanta)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
# radios de la llanta: aro con 5 huecos simulados por radios
for i in range(5):
    a = i*2*math.pi/5 + 0.3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.1*math.cos(a), -0.68, 1.1*math.sin(a)))
    r = bpy.context.object; r.scale = (1.3, 0.06, 0.32); r.rotation_euler = (0, -a, 0); r.data.materials.append(M_llanta)
    r.parent = cara_llanta; r.location.y = -0.06
cara_llanta.rotation_mode = "XYZ"
cara_llanta.keyframe_insert("rotation_euler", frame=1)
cara_llanta.rotation_euler = (0, -math.radians(360*9), 0)
cara_llanta.keyframe_insert("rotation_euler", frame=360)
lineal(cara_llanta)

def visible(o, desde, hasta):
    objs = [o] + list(o.children)
    for ob in objs:
        for f, h in ((1, not (desde <= 1 <= hasta)), (desde, False), (hasta + 1, True)):
            if f < 1: continue
            ob.hide_render = h; ob.hide_viewport = h
            ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
# Exterior visible en P1-P2 (1-72) y en la salida P8 (324-360) solo pinza
visible(neum, 25, 76)
visible(cara_llanta, 25, 76)
for ob in (pinza,):
    for f, h in ((1, True), (25, False), (77, True)):
        ob.hide_render = h; ob.hide_viewport = h
        ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2.75))
suelo = bpy.context.object; suelo.data.materials.append(M_suelo)

# Luces (para EEVEE): llave cálida rasante + contra fría
def luz(nombre, tipo, loc, energia, color, size=1.0):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == "AREA": d.size = size
    o = bpy.data.objects.new(nombre, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
luz("llave", "AREA", (-3.5, -4, 3.5), 900, (1.0, 0.78, 0.5), 2.5)
luz("contra", "AREA", (3, 3, 2.5), 500, (0.55, 0.7, 1.0), 3)
luz("relleno", "AREA", (2.5, -5, -0.5), 120, (1, 1, 1), 4)

# Cámaras: una por plano, ligadas con marcadores
def camara(nombre, loc, mira, lente):
    d = bpy.data.cameras.new(nombre); d.lens = lente
    o = bpy.data.objects.new(nombre, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
planos = [
    ("P1_gancho", 1,   (1.6, -1.5, Z0 + 0.55), (0.4, -0.15, Z0 + 0.05), 60),
    ("P2_rueda", 25,   (0.4, -9.5, 0.6), (0, 0, 0.1), 40),
    ("P3_rayosx", 73,  (3.2, -3.0, 1.9), (0, -0.1, 0.9), 45),
    ("P4_desgaste", 121, (2.0, -0.3, Z0 + 0.25), (0, -0.25, Z0 + 0.05), 55),
    ("P5_hueco", 201,  (1.9, -0.55, Z0 + 0.35), (0.5, -0.12, Z0 + 0.1), 85),
    ("P6_chillido", 225, (1.3, -1.6, Z0 + 0.5), (0.4, -0.15, Z0 + 0.1), 50),
    ("P7_veredicto", 265, (0.0, -6.5, 2.2), (0, 0, 0.5), 35),
    ("P8_salida", 325, (1.6, -1.5, Z0 + 0.55), (0.4, -0.15, Z0 + 0.05), 60),
]
cams = {}
for nombre, f, loc, mira, lente in planos:
    c = camara(nombre, loc, mira, lente); cams[nombre] = c
    m = sc.timeline_markers.new(nombre, frame=f); m.camera = c
sc.camera = cams["P1_gancho"]
# Movimientos con motivo: P2 empuja hacia la pinza (nos acercamos a la causa); P4 quieta (el tiempo es el que se mueve)
c = cams["P2_rueda"]; c.keyframe_insert("location", frame=25); c.location = (0.3, -6.8, 0.9); c.keyframe_insert("location", frame=72)
c = cams["P3_rayosx"]; c.keyframe_insert("location", frame=73); c.location = (2.5, -2.2, 1.6); c.keyframe_insert("location", frame=120)
c = cams["P7_veredicto"]; c.keyframe_insert("location", frame=265); c.location = (0.0, -7.5, 2.4); c.keyframe_insert("location", frame=324)

if modo == "eevee":
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"
    sh.show_cavity = True; sh.cavity_type = "BOTH"
    sh.show_shadows = True; sh.show_specular_highlight = True
    sh.background_type = "WORLD"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = out
bpy.ops.render.render(animation=True)
