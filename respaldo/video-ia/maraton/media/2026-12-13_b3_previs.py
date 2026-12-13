# Previs del bloque 3 — Maratón Vídeo IA 2026-12-13 («La luz como guion»: un cambio de luz motivado cuenta la historia).
# A «testigo»: 8 s 9:16, salpicadero de noche; todos los testigos se encienden y solo queda el ámbar (Averías Comunes).
# B «apagon»: 8 s 9:16 en bucle, calle con 6 farolas que se apagan hacia cámara y la del fondo vuelve (Natural Life RP).
# Blender 5.x (bpy), Cycles con pocas muestras. Uso: python3 2026-12-13_b3_previs.py -- <salida> <testigo|apagon>
import bpy, math, sys, os
args = sys.argv[sys.argv.index("--") + 1:]
OUT, PIEZA = args[0], args[1]
FPS, DUR = 8, 8
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 10)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.frame_start, sc.frame_end, sc.render.fps = 1, FPS * DUR, FPS
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.015, 0.035, 1)
wd.node_tree.nodes["Background"].inputs[1].default_value = 0.6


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


def caja(loc, size, m, name="c"):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.scale = size; o.name = name; o.data.materials.append(m); return o


def plano(loc, size, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0], size[1], 1); o.data.materials.append(m); return o


def luz(tipo, loc, energy, col, size=0.1, rot=(0, 0, 0)):
    d = bpy.data.lights.new("l", tipo); d.energy = energy; d.color = col
    if tipo == 'AREA': d.size = size
    elif tipo == 'SPOT': d.spot_size = math.radians(80); d.spot_blend = 0.6
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new("l", d); o.location = loc; o.rotation_euler = rot
    sc.collection.objects.link(o); return d


def paso(objeto, prop, t, antes, despues):
    """Cambio seco en el segundo t: clave en el fotograma anterior y en el siguiente."""
    f = 1 + round(t * FPS)
    setattr(objeto, prop, antes) if not hasattr(objeto, 'default_value') else None
    if hasattr(objeto, 'default_value'):
        objeto.default_value = antes; objeto.keyframe_insert("default_value", frame=f - 1)
        objeto.default_value = despues; objeto.keyframe_insert("default_value", frame=f)
    else:
        setattr(objeto, prop, antes); objeto.keyframe_insert(prop, frame=f - 1)
        setattr(objeto, prop, despues); objeto.keyframe_insert(prop, frame=f)


def camara(loc, mira, lente):
    cd = bpy.data.cameras.new("cam"); cd.lens = lente
    c = bpy.data.objects.new("cam", cd); sc.collection.objects.link(c); c.location = loc
    t = bpy.data.objects.new("mira", None); sc.collection.objects.link(t); t.location = mira
    k = c.constraints.new('TRACK_TO'); k.target = t
    sc.camera = c; return c, t


if PIEZA == 'testigo':
    negro = mat("salpicadero", (0.02, 0.02, 0.022), 0.55)
    caja((0, 0.3, -0.25), (2.2, 0.6, 0.3), negro)                     # salpicadero (bajado: no tapa el cuadro)
    caja((0, 0.05, 0.25), (0.75, 0.05, 0.28), mat("cuadro", (0.005, 0.005, 0.006), 0.2))  # cuadro
    # volante (toro) con borde que recoge luz: arreglo del «Qué mejorar» del bloque 1
    bpy.ops.mesh.primitive_torus_add(location=(0, -0.55, 0.05), rotation=(math.radians(70), 0, 0),
                                     major_radius=0.62, minor_radius=0.05)
    bpy.context.object.data.materials.append(mat("volante", (0.03, 0.03, 0.03), 0.3))
    plano((0, 1.6, 0.9), (2.4, 1.2), mat("parabrisas", (0.05, 0.07, 0.1), 0.05, 0.2), rot=(math.radians(60), 0, 0))
    # testigos: (x, z, color); el ámbar del motor es el del centro y el más grande
    testigos = [(-0.5, 0.38, (1, .1, .05)), (-0.3, 0.38, (1, .1, .05)), (0.3, 0.38, (.1, 1, .2)),
                (0.5, 0.38, (.1, .4, 1)), (-0.5, 0.12, (1, .55, .05)), (0.5, 0.12, (1, .1, .05))]
    for i, (x, z, col) in enumerate(testigos):
        m, s = emis(f"t{i}", col)
        plano((x, -0.005, z), (0.05, 0.05), m)
        paso(s, None, 3.0, 0.0, 14.0); paso(s, None, 4.6, 14.0, 0.0)
    m, ambar = emis("motor", (1.0, 0.55, 0.05))
    plano((0, -0.006, 0.2), (0.09, 0.07), m)
    paso(ambar, None, 3.0, 0.0, 22.0)
    luz_ambar = luz('POINT', (0, -0.25, 0.22), 0.0, (1, .6, .15), 0.05)
    paso(luz_ambar, 'energy', 3.0, 0.0, 6.0)
    # farola fría por la derecha + luz de borde para el volante
    farola = luz('AREA', (2.5, 2.2, 2.0), 260.0, (.45, .6, 1), 1.5, rot=(math.radians(-60), math.radians(40), 0))
    luz('AREA', (-1.6, -0.2, 1.3), 25.0, (.5, .65, 1), 0.6, rot=(0, math.radians(-60), 0))
    paso(farola, 'energy', 3.0, 260.0, 200.0)  # el arranque «come» un poco la noche
    c, t = camara((0.15, -2.4, 0.55), (0, 0, 0.2), 40)
    c.keyframe_insert("location", frame=1); c.location = (0.05, -1.75, 0.42); c.keyframe_insert("location", frame=FPS * DUR)
    c.data.dof.use_dof = True; c.data.dof.focus_object = t; c.data.dof.aperture_fstop = 2.0
else:
    suelo = mat("asfalto mojado", (0.02, 0.022, 0.025), 0.12)
    plano((0, 20, 0), (8, 30), suelo, rot=(0, 0, 0))
    acera = mat("acera", (0.06, 0.06, 0.065), 0.6)
    caja((2.2, 20, 0.08), (0.9, 30, 0.08), acera)
    fachada = mat("fachada", (0.07, 0.06, 0.055), 0.8)
    caja((-4.5, 20, 4), (1.5, 30, 4), fachada)
    caja((5.5, 20, 4), (1.5, 30, 4), fachada)
    for k, (y, z) in enumerate([(6, 2.2), (11, 3.6), (16, 2.2), (21, 5.0), (27, 3.6)]):
        m, s = emis(f"v{k}", (1, .7, .35), 3.0 if k == 2 else 0.0)  # una sola ventana encendida: la que resiste
        plano((-2.99, y, z), (0.6, 0.7), m, rot=(math.pi / 2, 0, math.pi / 2))
    farolas = []
    for i in range(6):
        y = 4 + i * 5
        caja((2.4, y, 2.2), (0.05, 0.05, 2.2), mat(f"poste{i}", (0.05, 0.05, 0.05), 0.4))
        m, s = emis(f"f{i}", (1, .62, .25), 18.0)
        caja((2.0, y, 4.35), (0.35, 0.12, 0.05), m)
        d = luz('SPOT', (2.0, y, 4.2), 900.0, (1, .62, .28), 0.2)
        farolas.append((y, s, d))
    # se apagan de la más lejana a la más cercana (el apagón viene hacia ti), una cada 0,6 s
    for n, (y, s, d) in enumerate(sorted(farolas, key=lambda f: -f[0])):
        t0 = 2.0 + n * 0.6
        paso(s, None, t0, 18.0, 0.0); paso(d, 'energy', t0, 900.0, 0.0)
        if n == 0:  # la del fondo parpadea y vuelve al final: el bucle empieza otra vez
            paso(s, None, 7.0, 0.0, 18.0); paso(d, 'energy', 7.0, 0.0, 900.0)
            paso(s, None, 7.25, 18.0, 0.0); paso(d, 'energy', 7.25, 900.0, 0.0)
            paso(s, None, 7.5, 0.0, 18.0); paso(d, 'energy', 7.5, 0.0, 900.0)
    luz('AREA', (0, 40, 12), 400.0, (.35, .45, 1), 20, rot=(math.radians(-110), 0, 0))  # cielo frío al fondo
    camara((0.6, -1.5, 1.1), (0.8, 18, 2.2), 28)

for f in range(1, FPS * DUR + 1):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
print("ok", PIEZA)
