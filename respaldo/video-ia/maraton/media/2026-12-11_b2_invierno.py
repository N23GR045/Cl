# Previs «Invierno» — Maratón Vídeo IA 2026-12-11, bloque 2. Blender 5.x (bpy), 9:16, 12 fps.
# Uso: python3 invierno.py -- <salida> <pieza: frio|escarcha> [--stills]
import bpy, math, sys, os, random
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["/tmp/inv", "frio"]
OUT, PIEZA = args[0], args[1]
STILLS = "--stills" in sys.argv
os.makedirs(OUT, exist_ok=True)
random.seed(7)

def nueva():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 12
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 10)); sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 288, 512
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.035, 0.07, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    return sc

def mat(name, col, rough=0.5, metal=0.0, emit=None, trans=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if trans: b.inputs["Transmission Weight"].default_value = trans
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m

def box(loc, size, m, name="caja"):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m); return o

def cyl(loc, r, d, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.data.materials.append(m); return o

def luz(tipo, loc, energia, col, rot=(0, 0, 0), size=1.0):
    bpy.ops.object.light_add(type=tipo, location=loc, rotation=rot)
    l = bpy.context.object; l.data.energy = energia; l.data.color = col
    if tipo == 'AREA': l.data.size = size
    return l

def camara(loc, mira, lens=50):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object; c.data.lens = lens
    t = bpy.data.objects.new("mira", None); bpy.context.collection.objects.link(t); t.location = mira
    k = c.constraints.new('TRACK_TO'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    bpy.context.scene.camera = c; return c, t

def kf(o, f, path, val):
    setattr(o, path, val); o.keyframe_insert(path, frame=f)

def render(sc, nombre, n):
    sc.frame_start, sc.frame_end = 1, n
    sc.frame_step = int(os.environ.get('STEP', 1))
    if STILLS:
        sc.frame_set(n // 2); sc.render.filepath = f"{OUT}/{nombre}.png"
        bpy.ops.render.render(write_still=True); return
    sc.render.filepath = f"{OUT}/{nombre}_"; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(animation=True)

negro = lambda: mat("negro", (0.015, 0.015, 0.018), rough=0.4)
escarcha = lambda: mat("escarcha", (0.85, 0.9, 0.95), rough=0.9)
amarillo = lambda: mat("amarillo", (1.0, 0.62, 0.05), rough=0.35)

# ---------------- PIEZA A · El clic del frío (15 s) ----------------
def frio():
    # P1 (0–2 s): salpicadero, testigo rojo que parpadea, llave que gira y vuelve
    sc = nueva()
    box((0, 0, 0), (1.2, 0.1, 0.5), negro(), "salpicadero")
    test = box((-0.25, -0.11, 0.12), (0.03, 0.01, 0.02), mat("test", (1, 0.05, 0.02), emit=((1, 0.05, 0.02), 0)))
    m = test.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(1, 25):
        m.default_value = 25 if (f // 2) % 2 == 0 else 0; m.keyframe_insert("default_value", frame=f)
    llave = box((0.25, -0.2, -0.1), (0.015, 0.12, 0.04), mat("llave", (0.7, 0.7, 0.72), rough=0.2, metal=1))
    cyl((0.25, -0.1, -0.1), 0.06, 0.04, mat("bombin", (0.3, 0.3, 0.32), metal=1, rough=0.3), rot=(math.pi/2, 0, 0))
    for f, a in [(1, 0), (6, 0.9), (20, 0.9), (24, 0)]: kf(llave, f, "rotation_euler", (0, a, 0))
    luz('AREA', (-1, -1.5, 1.2), 120, (0.5, 0.65, 1), size=2)
    luz('AREA', (0.6, -1.2, -0.4), 40, (1, 0.6, 0.3), size=1)
    camara((0.0, -1.4, 0.15), (0, -0.1, 0.0), lens=40)
    render(sc, "a1", 24)
    # P2 (2–5 s): batería con escarcha; empuje lento (la amenaza crece)
    sc = nueva()
    box((0, 0, 0), (0.35, 0.2, 0.2), negro(), "bateria")
    box((0, 0, 0.205), (0.34, 0.19, 0.008), escarcha(), "escarcha")
    for x, c in [(-0.24, (0.8, 0.05, 0.03)), (0.24, (0.05, 0.05, 0.05))]:
        cyl((x, 0.1, 0.24), 0.025, 0.06, mat("borne", (0.55, 0.55, 0.5), metal=1, rough=0.4))
        cyl((x, 0.25, 0.25), 0.018, 0.3, mat("cable", c, rough=0.6), rot=(math.pi/2, 0, 0))
    random.seed(3)
    e = escarcha()
    for i in range(140):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006,
            location=(random.uniform(-0.33, 0.33), random.uniform(-0.18, 0.18), 0.215))
        bpy.context.object.data.materials.append(e)
    luz('AREA', (-0.8, -0.6, 1.0), 40, (0.55, 0.7, 1), size=1.5)
    luz('POINT', (0.6, 0.6, 0.6), 15, (1, 0.55, 0.2))
    c, t = camara((0, -1.1, 0.75), (0, 0, 0.15), lens=45)
    kf(c, 1, "location", (0, -1.1, 0.75)); kf(c, 36, "location", (0, -0.75, 0.55))
    render(sc, "a2", 36)
    # P3 (5–9 s): corte de la batería: placas, burbujas lentas y barras de capacidad 100 / 80 / 55
    sc = nueva()
    box((0, 0, 0), (0.35, 0.2, 0.2), mat("caja", (0.4, 0.5, 0.6), rough=0.1, trans=1.0), "caja")
    for i in range(6):
        box((-0.28 + i * 0.112, 0, -0.02), (0.008, 0.16, 0.15), mat("placa", (0.35, 0.33, 0.3), metal=0.6, rough=0.5))
    bm = mat("burbuja", (0.9, 0.95, 1), emit=((0.6, 0.8, 1), 3))
    for i in range(20):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(random.uniform(-0.3, 0.3), random.uniform(-0.12, 0.12), -0.15))
        b = bpy.context.object; b.data.materials.append(bm)
        z0 = -0.15; d = random.randint(1, 30)
        kf(b, d, "location", (b.location.x, b.location.y, z0))
        kf(b, d + 40, "location", (b.location.x, b.location.y, z0 + 0.12))  # suben despacio: reacción lenta
    acc = mat("acc", (1, 0.78, 0.24), emit=((1, 0.78, 0.24), 2))
    for i, (h, f0) in enumerate([(1.0, 4), (0.8, 14), (0.55, 26)]):
        bpy.ops.mesh.primitive_cube_add(location=(0.55 + i * 0.12, 0, -0.2))
        o = bpy.context.object; o.data.materials.append(acc)
        bpy.context.scene.cursor.location = (0.55 + i * 0.12, 0, -0.2)
        o.scale = (0.04, 0.04, 0.001); o.keyframe_insert("scale", frame=f0)
        o.scale = (0.04, 0.04, 0.2 * h); o.keyframe_insert("scale", frame=f0 + 8)
        o.location.z = -0.2; o.keyframe_insert("location", frame=f0)
        o.location.z = -0.2 + 0.2 * h; o.keyframe_insert("location", frame=f0 + 8)
    luz('AREA', (0, -1, 1), 50, (0.6, 0.75, 1), size=2)
    camara((0.3, -2.2, 0.15), (0.3, 0, -0.02), lens=32)
    render(sc, "a3", 48)
    # P4 (9–12 s): varilla con gota de aceite que se estira despacio
    sc = nueva()
    cyl((0, 0, 0.4), 0.008, 0.8, mat("varilla", (0.7, 0.7, 0.72), metal=1, rough=0.25))
    aceite = mat("aceite", (0.55, 0.3, 0.03), rough=0.05, trans=0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, location=(0, 0, -0.01))
    g = bpy.context.object; g.data.materials.append(aceite)
    kf(g, 1, "scale", (1, 1, 1)); kf(g, 30, "scale", (0.8, 0.8, 2.6))
    kf(g, 1, "location", (0, 0, -0.01)); kf(g, 30, "location", (0, 0, -0.045))
    luz('AREA', (-0.5, -0.5, 0.4), 20, (0.6, 0.7, 1), size=1)
    luz('POINT', (0.25, -0.1, 0.05), 6, (1, 0.75, 0.25))
    camara((0, -0.45, 0.02), (0, 0, 0.0), lens=85)
    render(sc, "a4", 36)
    # P5 (12–15 s): multímetro y, al final, el coche arranca (luz cálida que sube)
    sc = nueva()
    box((0, 0, 0), (0.12, 0.04, 0.2), amarillo(), "multimetro")
    pant = box((0, -0.041, 0.08), (0.09, 0.002, 0.05), mat("pantalla", (0.6, 0.8, 0.6), emit=((0.6, 0.9, 0.7), 1.5)))
    calida = luz('POINT', (0.4, -0.3, 0.3), 0, (1, 0.6, 0.25))
    kf(calida.data, 1, "energy", 0); kf(calida.data, 24, "energy", 0); kf(calida.data, 32, "energy", 60)
    luz('AREA', (-0.6, -0.8, 0.6), 30, (0.55, 0.7, 1), size=1.5)
    camara((0, -0.7, 0.05), (0, 0, 0.02), lens=50)
    render(sc, "a5", 36)

# ---------------- PIEZA B · La escarcha que cruje (8 s) ----------------
def escena_cristal(interior=True):
    sc = nueva()
    box((0, 0.02, 0), (1.2, 0.005, 0.7), mat("cristal", (0.8, 0.85, 0.9), rough=0.02, trans=1.0), "cristal")
    if interior:  # salpicadero cálido detrás del cristal
        box((0, 0.5, -0.1), (1.3, 0.01, 0.8), mat("interior", (1, 0.6, 0.2), emit=((1, 0.5, 0.15), 3)))
    e = escarcha(); tiles = []
    for ix in range(48):
        for iz in range(16):
            x = -1.15 + ix * 0.048; z = -0.36 + iz * 0.045
            bpy.ops.mesh.primitive_cube_add(location=(x, 0.0, z))
            o = bpy.context.object; o.scale = (0.025, 0.012 + random.uniform(0, 0.006), 0.024)
            o.data.materials.append(e); tiles.append(o)
    return sc, tiles

def pasada(tiles, rasc, z0, z1, f0, f1, x0=-1.15, x1=1.1):
    """El rascador barre de x0 a x1 en la banda z0..z1; las teselas desaparecen a su paso y dejan virutas."""
    kf(rasc, f0, "location", (x0, -0.03, (z0 + z1) / 2)); kf(rasc, f1, "location", (x1, -0.03, (z0 + z1) / 2))
    vir = escarcha()
    for o in tiles:
        if z0 <= o.location.z <= z1 and x0 <= o.location.x <= x1:
            f = f0 + (o.location.x - x0) / (x1 - x0) * (f1 - f0)
            o.keyframe_insert("scale", frame=max(1, int(f) - 1))
            o.scale = (0.025, 0.001, 0.001); o.keyframe_insert("scale", frame=int(f) + 1)
            if random.random() < 0.25:
                bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.004,
                    location=(o.location.x + 0.03, -0.03, o.location.z + random.uniform(-0.02, 0.02)))
                v = bpy.context.object; v.data.materials.append(vir)
                v.scale = (0.001, 0.001, 0.001); v.keyframe_insert("scale", frame=int(f))
                v.scale = (1, 1, 1); v.keyframe_insert("scale", frame=int(f) + 2)

def escarcha_pieza():
    # B1 (0–3 s): macro, el rascador YA está mordiendo la escarcha en el fotograma 1
    sc, tiles = escena_cristal(False)
    r = box((0, -0.04, 0), (0.02, 0.03, 0.13), amarillo(), "rascador")
    pasada(tiles, r, -0.02, 0.2, 1, 36, x0=-0.45, x1=0.45)
    luz('SPOT', (0.6, 0.8, 0.5), 300, (1, 0.55, 0.2), rot=(math.radians(-110), 0, math.radians(30)))
    luz('AREA', (-0.5, -0.8, 0.6), 25, (0.5, 0.65, 1), size=1)
    c, t = camara((-0.25, -0.45, 0.3), (0, 0, 0.09), lens=70)
    kf(t, 1, "location", (-0.2, 0, 0.09)); kf(t, 36, "location", (0.3, 0, 0.09))  # la cámara sigue al rascador
    render(sc, "b1", 36)
    # B2 (3–6 s): plano medio, segunda pasada con contraluz de amanecer
    sc, tiles = escena_cristal(True)
    r = box((0, -0.04, 0), (0.02, 0.03, 0.13), amarillo(), "rascador")
    for o in tiles:  # la primera franja ya está limpia
        if -0.02 <= o.location.z <= 0.2 and -0.45 <= o.location.x <= 0.45: o.scale = (0.025, 0.001, 0.001)
    pasada(tiles, r, -0.24, -0.02, 1, 36, x0=-0.45, x1=0.45)
    luz('SPOT', (0.2, 1.2, 0.4), 500, (1, 0.5, 0.18), rot=(math.radians(-100), 0, math.radians(170)))
    luz('AREA', (-0.5, -1.2, 0.8), 30, (0.5, 0.65, 1), size=2)
    camara((0, -1.6, 0.1), (0, 0, 0.0), lens=50)
    render(sc, "b2", 36)
    # B3 (6–8 s): plano general quieto: la franja limpia deja ver el interior cálido (pago y bucle)
    sc, tiles = escena_cristal(True)
    for o in tiles:
        if -0.24 <= o.location.z <= 0.2 and -0.45 <= o.location.x <= 0.45: o.scale = (0.025, 0.001, 0.001)
    r = box((0.5, -0.04, -0.3), (0.02, 0.03, 0.13), amarillo(), "rascador"); r.rotation_euler = (0, 0.6, 0)
    luz('AREA', (-0.5, -1.5, 1), 30, (0.5, 0.65, 1), size=3)
    camara((0, -3.0, 0.2), (0, 0, 0), lens=45)
    render(sc, "b3", 24)

frio() if PIEZA == "frio" else escarcha_pieza()
