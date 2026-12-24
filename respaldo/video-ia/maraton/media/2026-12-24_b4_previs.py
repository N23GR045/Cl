# Previs del bloque 4 — Maratón Vídeo IA 2026-12-24 · «La calle se enciende».
# Tráiler 9:16 de 15 s para la apertura de Natural Life RP: la versión «al revés» de «Se apaga la calle» (13-12).
# P1 0–5 s: seis farolas se encienden de la más lejana a la más cercana (la luz llega hacia ti), lluvia visible.
# P2 5–10 s: pegamento de forma y color: el ámbar de la última farola casa con una ventana que se enciende.
# P3 10–15 s: picado: toda la calle encendida y una ventana más; el rótulo lo pone el montaje.
# Blender 5.x (pip bpy), Cycles con pocas muestras. Uso: python3 2026-12-24_b4_previs.py -- <salida> [solo_fotograma]
import bpy, math, sys, os, random
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; SOLO = int(args[1]) if len(args) > 1 else None
FPS, DUR = 8, 15
os.makedirs(OUT, exist_ok=True)
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 8)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.frame_start, sc.frame_end, sc.render.fps = 1, FPS * DUR, FPS
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.015, 0.04, 1)
wd.node_tree.nodes["Background"].inputs[1].default_value = 0.8
AMBAR = (1.0, 0.38, 0.06)   # 2700 K aprox.; intensidad a la mitad que el 13-12 para que se lea naranja y no blanco


def mat(name, col, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def emis(name, col, s=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s
    nt.links.new(e.outputs[0], o.inputs[0])
    return m, e.inputs[1]


def caja(loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.scale = size; o.data.materials.append(m); return o


def plano(loc, size, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0], size[1], 1); o.data.materials.append(m); return o


def luz(tipo, loc, energy, col, size=0.1, rot=(0, 0, 0)):
    d = bpy.data.lights.new("l", tipo); d.energy = energy; d.color = col
    if tipo == 'AREA': d.size = size
    elif tipo == 'SPOT': d.spot_size = math.radians(85); d.spot_blend = 0.6
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new("l", d); o.location = loc; o.rotation_euler = rot
    sc.collection.objects.link(o); return d


def paso(obj, prop, t, antes, despues):
    """Cambio seco en el segundo t."""
    f = 1 + round(t * FPS)
    if hasattr(obj, 'default_value'):
        obj.default_value = antes; obj.keyframe_insert("default_value", frame=f - 1)
        obj.default_value = despues; obj.keyframe_insert("default_value", frame=f)
    else:
        setattr(obj, prop, antes); obj.keyframe_insert(prop, frame=f - 1)
        setattr(obj, prop, despues); obj.keyframe_insert(prop, frame=f)


# --- calle (más estrecha y con fondo más claro que el 13-12: que el encendido lejano se lea en 9:16) ---
plano((0, 15, 0), (6, 22), mat("asfalto mojado", (0.02, 0.022, 0.025), 0.1), rot=(0, 0, 0))
caja((2.0, 15, 0.08), (0.8, 22, 0.08), mat("acera", (0.06, 0.06, 0.065), 0.6))
fach = mat("fachada", (0.09, 0.075, 0.065), 0.8)
caja((-4.0, 15, 4), (1.5, 22, 4), fach); caja((4.8, 15, 4), (1.5, 22, 4), fach)
ventanas = []
for k, (y, z) in enumerate([(5, 2.2), (9, 3.6), (13, 2.2), (17, 5.0), (22, 3.6)]):
    m, s = emis(f"v{k}", AMBAR, 0.0)
    plano((-2.49, y, z), (0.6, 0.75), m, rot=(math.pi / 2, 0, math.pi / 2))
    ventanas.append(s)
farolas = []
for i in range(6):
    y = 3 + i * 3.6
    caja((2.2, y, 2.2), (0.05, 0.05, 2.2), mat(f"poste{i}", (0.05, 0.05, 0.05), 0.4))
    m, s = emis(f"f{i}", AMBAR, 0.0)
    caja((1.85, y, 4.35), (0.35, 0.12, 0.05), m)
    d = luz('SPOT', (1.85, y, 4.2), 0.0, (1, .6, .3), 0.2, rot=(0, 0, 0))
    farolas.append((y, s, d))
# lluvia visible: gotas finas que caen (arreglo del «Qué mejorar» del 13-12)
gota = emis("gota", (0.6, 0.7, 0.9), 0.6)[0]
for _ in range(60):
    x, y, z = random.uniform(-1.5, 2.2), random.uniform(1.5, 14), random.uniform(0.5, 6)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.22, location=(x, y, z)); g = bpy.context.object
    g.data.materials.append(gota)
    g.keyframe_insert("location", frame=1); g.location = (x, y, z - 40); g.keyframe_insert("location", frame=FPS * DUR)
    for fc in g.animation_data.action.fcurves if hasattr(g.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    g.modifiers.new("ciclo", 'ARRAY')  # columna de gotas: siempre hay lluvia en cuadro
    g.modifiers["ciclo"].count = 12; g.modifiers["ciclo"].relative_offset_displace = (0, 0, 15)
luz('AREA', (0, 35, 12), 500.0, (.35, .45, 1), 20, rot=(math.radians(-110), 0, 0))   # cielo frío 6500 K
luz('AREA', (-1, 2, 8), 60.0, (.4, .5, 1), 6, rot=(0, 0, 0))                          # luna sobre las fachadas

# P1: se encienden de la más lejana a la más cercana, una cada 0,6 s desde el segundo 1
for n, (y, s, d) in enumerate(sorted(farolas, key=lambda f: -f[0])):
    t0 = 1.0 + n * 0.6
    if n == 0:  # la primera duda: parpadeo antes de quedarse
        paso(s, None, 0.6, 0, 3); paso(d, "energy", 0.6, 0, 1100); paso(s, None, 0.8, 3, 0); paso(d, "energy", 0.8, 1100, 0)
    paso(s, None, t0, 0.0, 3.0); paso(d, "energy", t0, 0.0, 1100.0)
# P2: la ventana del centro se enciende en 6,5 s (alguien ha llegado); P3: otra más en 12 s
paso(ventanas[2], None, 6.5, 0.0, 1.2)
paso(ventanas[2], None, 6.5, 0.0, 1.2)
paso(ventanas[3], None, 12.0, 0.0, 1.2)

# cámaras: tres planos con cortes secos (marcadores ligados a cámara)
def camara(nombre, loc, mira, lente):
    cd = bpy.data.cameras.new(nombre); cd.lens = lente
    c = bpy.data.objects.new(nombre, cd); sc.collection.objects.link(c); c.location = loc
    t = bpy.data.objects.new("m" + nombre, None); sc.collection.objects.link(t); t.location = mira
    c.constraints.new('TRACK_TO').target = t
    return c


c1 = camara("P1", (0.5, -1.2, 1.0), (0.9, 14, 2.6), 35)                  # menos abierto que el 13-12
c1.keyframe_insert("location", frame=1); c1.location = (0.5, 0.2, 1.05); c1.keyframe_insert("location", frame=5 * FPS)
c2 = camara("P2", (1.4, 8.0, 1.4), (-2.5, 13.6, 3.0), 30)                 # la ventana ocupa el sitio de la farola
c3 = camara("P3", (0.3, -4.0, 9.0), (0.3, 12, 0.5), 24)                  # picado de toda la calle
c3.keyframe_insert("location", frame=10 * FPS); c3.location = (0.3, -3.0, 10.5); c3.keyframe_insert("location", frame=DUR * FPS)
for f, c in [(1, c1), (5 * FPS + 1, c2), (10 * FPS + 1, c3)]:
    mk = sc.timeline_markers.new(c.name, frame=f); mk.camera = c
sc.camera = c1

marcos = [SOLO] if SOLO else range(1, FPS * DUR + 1)
for f in marcos:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
print("ok")
