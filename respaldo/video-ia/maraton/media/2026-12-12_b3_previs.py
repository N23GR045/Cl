# Previs del bloque 3 — Maratón Vídeo IA 2026-12-12 («El sonido manda el corte»: J-cut, L-cut y raccord sonoro).
# Dos animatics 9:16: «El silbido que llega antes» (15 s, Averías Comunes) y «La lluvia se queda» (8 s en bucle, Natural Life RP).
# Blender 5.x (bpy), EEVEE. Uso: python3 2026-12-12_b3_previs.py -- <salida> <silbido|lluvia>
import bpy, math, sys, os, random
args = sys.argv[sys.argv.index("--") + 1:]
OUT, PIEZA = args[0], args[1]
FPS = 8  # Cycles a 2 núcleos con 8 muestras: ~3 s por fotograma
DUR = 15 if PIEZA == 'silbido' else 8
os.makedirs(OUT, exist_ok=True)
random.seed(3)


def nueva_escena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 8)); sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3  # EEVEE sin GPU va a 1 min/fotograma aquí; Cycles con pocas muestras es más rápido
    sc.render.resolution_x, sc.render.resolution_y = 360, 640
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.03, 0.06, 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    return sc


def mat(name, col, rough=0.5, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m


def obj(o, m): o.data.materials.append(m); return o


def cubo(loc, esc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.scale = esc; return obj(o, m)


def cil(loc, r, h, m, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); return obj(bpy.context.object, m)


def camara(loc, mira, lente=40):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.data.lens = lente
    d = bpy.data.objects.new("mira", None); bpy.context.collection.objects.link(d); d.location = mira
    t = c.constraints.new('TRACK_TO'); t.target = d; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    bpy.context.scene.camera = c; return c


def luz(tipo, loc, e, col=(1, 1, 1), size=1.0, rot=(0, 0, 0), mira=None):
    bpy.ops.object.light_add(type=tipo, location=loc, rotation=rot); l = bpy.context.object
    if mira is not None:  # apuntar la luz (por defecto mira a -Z y en la primera pasada se perdía)
        d = bpy.data.objects.new("mira_luz", None); bpy.context.collection.objects.link(d); d.location = mira
        c = l.constraints.new('TRACK_TO'); c.target = d; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    l.data.energy = e; l.data.color = col
    if tipo == 'AREA': l.data.size = size
    if tipo == 'SPOT': l.data.spot_size = math.radians(40); l.data.spot_blend = 0.6
    return l


def render(sc, f0, n, nombre_fn):
    """Renderiza n fotogramas de la escena actual con numeración global f0.."""
    sc.frame_start, sc.frame_end = 1, n
    for i in range(n):
        sc.frame_set(i + 1)
        nombre_fn(i)
        sc.render.filepath = f"{OUT}/f{f0 + i:04d}.png"
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- «El silbido que llega antes»
def plano_tablero(f0, n):
    """P1 0–1,5 s: cuadro oscuro, testigo de batería rojo que parpadea. El silbido YA suena (J-cut del P2)."""
    sc = nueva_escena()
    cubo((0, 0, 0), (2, 0.2, 1), mat("tablero", (0.03, 0.03, 0.035), 0.7))
    rojo = mat("testigo", (1, 0.08, 0.04), 0.3, 0)
    cubo((0, -0.25, 0.1), (0.16, 0.02, 0.1), rojo)
    for x in (-0.6, 0.6):  # esferas de relojes apagadas
        cil((x, -0.22, 0.1), 0.35, 0.05, mat("esfera", (0.06, 0.06, 0.07), 0.4), rot=(math.pi / 2, 0, 0))
    luz('AREA', (0, -2, 1.5), 15, (0.5, 0.6, 1), 2)
    c = camara((0.05, -2.2, 0.25), (0, 0, 0.1), 50)
    b = rojo.node_tree.nodes["Principled BSDF"]

    def cada(i):
        b.inputs["Emission Strength"].default_value = 18 if (i // 3) % 2 == 0 else 3
        c.location.y = -2.2 + i * 0.04  # empuje lento hacia el testigo
    render(sc, f0, n, cada)


def plano_polea(f0, n, rpm_sube=False):
    """P2 1,5–4 s y P5 10–13 s: polea del alternador y correa. El giro marca el tono del silbido."""
    sc = nueva_escena()
    alu = mat("alu", (0.55, 0.56, 0.58), 0.35, metal=1)
    cuerpo = cil((0, 0.3, 0), 0.9, 0.9, alu, rot=(math.pi / 2, 0, 0))
    for k in range(10):  # aletas
        a = k * math.pi / 5
        cubo((math.cos(a) * 0.92, 0.3, math.sin(a) * 0.92), (0.05, 0.42, 0.05), alu, rot=(0, -a, 0))
    polea = cil((0, -0.3, 0), 0.38, 0.3, mat("polea", (0.2, 0.2, 0.22), 0.3, metal=1), rot=(math.pi / 2, 0, 0), v=12)
    correa = mat("correa", (0.02, 0.02, 0.02), 0.8)
    cubo((0, -0.3, 0.4), (1.6, 0.12, 0.02), correa); cubo((0, -0.3, -0.4), (1.6, 0.12, 0.02), correa)
    marca = cubo((0.3, -0.46, 0), (0.06, 0.01, 0.06), mat("marca", (1, 0.78, 0.24), 0.4, 4))
    marca.parent = polea; marca.location = (0.25, 0.16, 0)  # local
    luz('SPOT', (-2, -3, 2.5), 900, (0.8, 0.85, 1), mira=(0, 0, 0)); luz('AREA', (2.5, -1, 1), 150, (1, 0.6, 0.3), 1.5, mira=(0, 0, 0))
    luz('AREA', (0, -3, -1.5), 40, (0.5, 0.6, 1), 2, mira=(0, 0, 0))
    cam = camara((0.7, -2.6, 0.5), (0, -0.2, 0), 40)

    def cada(i):
        vel = 0.9 + (i / n) * 1.8 if rpm_sube else 1.3
        polea.rotation_euler.y = sum(0.9 + (k / n) * 1.8 if rpm_sube else 1.3 for k in range(i)) if i else 0
        cam.location.x = 0.9 - i * 0.02
    render(sc, f0, n, cada)


def plano_pared(f0, n):
    """P3 4–7 s: faros contra la pared del garaje que bajan y parpadean. L-cut: el silbido sigue."""
    sc = nueva_escena()
    cubo((0, 2, 1), (3, 0.1, 2), mat("pared", (0.6, 0.6, 0.58), 0.9))
    luz('AREA', (0, -3, 3), 15, (0.5, 0.6, 1), 3, mira=(0, 0, 0))
    cubo((0, 0, -0.02), (3, 3, 0.02), mat("suelo", (0.08, 0.08, 0.08), 0.8))
    cubo((0, -1.4, 0.5), (1.2, 0.8, 0.4), mat("morro", (0.1, 0.12, 0.16), 0.3, metal=0.5))
    faros = [luz('SPOT', (x, -0.55, 0.55), 600, (1, 0.95, 0.85), mira=(x * 1.2, 2, 0.7)) for x in (-0.8, 0.8)]
    camara((2.2, -2.6, 1.6), (0, 1.5, 0.6), 32)

    def cada(i):
        e = 600 * (1 - 0.6 * i / n) * (0.15 if i in (10, 16, 20) else 1)
        for f in faros: f.data.energy = e
    render(sc, f0, n, cada)


def plano_multimetro(f0, n):
    """P4 7–10 s: multímetro en los bornes. El pitido del aparato entra 0,3 s antes del corte (J-cut)."""
    sc = nueva_escena()
    cubo((0, 0, 0.35), (0.9, 0.6, 0.35), mat("bateria", (0.05, 0.05, 0.05), 0.6))
    cil((-0.5, 0, 0.78), 0.09, 0.12, mat("rojo", (0.7, 0.05, 0.03), 0.4))
    cil((0.5, 0, 0.78), 0.09, 0.12, mat("negro", (0.02, 0.02, 0.02), 0.4))
    cubo((0, -0.9, 0.9), (0.32, 0.06, 0.5), mat("multi", (0.85, 0.65, 0.1), 0.5), rot=(math.radians(-20), 0, 0))
    cubo((0, -0.97, 1.05), (0.24, 0.02, 0.12), mat("pantalla", (0.55, 0.75, 0.55), 0.3, 1.2), rot=(math.radians(-20), 0, 0))
    luz('AREA', (0, -2, 2.5), 60, (1, 0.95, 0.9), 2)
    c = camara((1.2, -3.6, 2.4), (0, -0.3, 0.6), 38)
    render(sc, f0, n, lambda i: setattr(c.location, 'z', 1.6 - i * 0.01))


def plano_cartel(f0, n):
    """P6 13–15 s: fondo limpio para el rótulo final (lo pone el montaje)."""
    sc = nueva_escena()
    cubo((0, 1, 0), (3, 0.1, 3), mat("fondo", (0.02, 0.02, 0.02), 0.9))
    cil((0, 0.8, 0), 0.6, 0.05, mat("aro", (1, 0.78, 0.24), 0.3, 2), rot=(math.pi / 2, 0, 0), v=6)
    luz('AREA', (0, -2, 1), 20, (1, 1, 1), 3)
    camara((0, -4, 0), (0, 0, 0), 40)
    render(sc, f0, n, lambda i: None)


# ---------------------------------------------------------------- «La lluvia se queda»
def plano_calle(f0, n, inicio=0.0):
    """Calle mojada de noche, farola y coche que pasa. Se usa al principio y al final (bucle)."""
    sc = nueva_escena()
    cubo((0, 0, -0.02), (6, 10, 0.02), mat("asfalto", (0.03, 0.03, 0.035), 0.08, metal=0.3))
    cil((-1.6, 2, 1.8), 0.05, 3.6, mat("poste", (0.1, 0.1, 0.1), 0.5))
    cubo((-1.6, 2, 3.6), (0.25, 0.12, 0.06), mat("lampara", (1, 0.6, 0.2), 0.3, 25))
    luz('SPOT', (-1.6, 2, 3.5), 2500, (1, 0.6, 0.25), rot=(0, 0, 0))
    cubo((2.5, 5, 2.5), (0.6, 0.6, 3), mat("edificio", (0.04, 0.045, 0.06), 0.7))
    cubo((1.88, 5, 3.2), (0.01, 0.3, 0.35), mat("ventana", (1, 0.7, 0.35), 0.3, 6))
    coche = cubo((0, 0, 0.35), (0.45, 0.9, 0.3), mat("coche", (0.15, 0.04, 0.04), 0.25, metal=0.6))
    for x in (-0.3, 0.3): cubo((x, -0.9, 0.35), (0.08, 0.01, 0.05), mat("piloto", (1, 0.05, 0.02), 0.3, 30)).parent = coche
    gotas = []
    gm = mat("gota", (0.7, 0.8, 1), 0.1, 3)
    for k in range(60):
        g = cil((random.uniform(-2.5, 2.5), random.uniform(-1, 6), random.uniform(0, 4)), 0.006, 0.25, gm, v=6)
        gotas.append(g)
    cam = camara((0.3, -3.5, 0.35), (0, 4, 1.0), 28)

    def cada(i):
        t = inicio + i / FPS
        coche.location = (0.5, 1.5 + t * 1.6, 0.35)
        for g in gotas: g.location.z = (g.location.z - 0.5) % 4
    render(sc, f0, n, cada)


def plano_ventana(f0, n):
    """Interior cálido mirando a la ventana azul. L-cut: la lluvia de la calle sigue, más apagada."""
    sc = nueva_escena()
    cubo((0, 2, 1.5), (2, 0.05, 1.5), mat("pared", (0.35, 0.22, 0.14), 0.9))
    cubo((0, 1.94, 1.7), (0.7, 0.02, 0.8), mat("cristal", (0.05, 0.12, 0.3), 0.1, 1.2))
    for x in (-0.72, 0, 0.72): cubo((x, 1.9, 1.7), (0.03, 0.03, 0.82), mat("marco", (0.9, 0.9, 0.85), 0.6))
    cubo((0, 1.9, 1.7), (0.72, 0.03, 0.03), mat("marco2", (0.9, 0.9, 0.85), 0.6))
    gm = mat("reguero", (0.6, 0.75, 1), 0.1, 4)
    regueros = [cubo((random.uniform(-0.6, 0.6), 1.9, random.uniform(1, 2.4)), (0.006, 0.005, 0.05), gm) for _ in range(14)]
    luz('POINT', (1.2, 0.5, 1.2), 120, (1, 0.6, 0.3))
    cam = camara((-0.4, -1.5, 1.4), (0, 2, 1.7), 35)

    def cada(i):
        for r in regueros: r.location.z = 1.0 + ((r.location.z - 1.0 - 0.05) % 1.5)
        cam.location.x = -0.4 + i * 0.02
    render(sc, f0, n, cada)


def plano_tetera(f0, n):
    """Tetera en el fogón; el silbido entra antes de verla (J-cut) y se convierte en la bocina de la calle."""
    sc = nueva_escena()
    cubo((0, 0, 0.4), (1.2, 0.8, 0.4), mat("encimera", (0.2, 0.2, 0.22), 0.4))
    cil((0, 0, 0.82), 0.3, 0.02, mat("quemador", (1, 0.3, 0.05), 0.5, 6), v=24)
    tetera = cil((0, 0, 1.05), 0.32, 0.4, mat("tetera", (0.85, 0.15, 0.1), 0.25, metal=0.4))
    bpy.ops.mesh.primitive_cone_add(radius1=0.06, radius2=0.025, depth=0.4, location=(0.38, 0, 1.2), rotation=(0, math.radians(55), 0))
    obj(bpy.context.object, tetera.data.materials[0])
    vm = mat("vapor", (0.9, 0.9, 0.95), 0.9, 1.2)
    vapor = []
    for _ in range(6):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0.55, 0, 1.35)); vapor.append(obj(bpy.context.object, vm))
    luz('AREA', (-1, -1.5, 2.5), 80, (1, 0.8, 0.6), 2)
    cam = camara((0.3, -2.2, 1.3), (0.15, 0, 1.1), 45)

    def cada(i):
        for k, v in enumerate(vapor):
            s = ((i + k * 2) % 12) / 12
            v.location = (0.55 + s * 0.4, 0, 1.35 + s * 0.9); v.scale = [0.6 + s * 2.5] * 3
        cam.location.y = -2.2 + i * 0.05
    render(sc, f0, n, cada)


if PIEZA == 'silbido':
    tramos = [(plano_tablero, 0, 1.5, {}), (plano_polea, 1.5, 4, {}), (plano_pared, 4, 7, {}),
              (plano_multimetro, 7, 10, {}), (plano_polea, 10, 13, {'rpm_sube': True}), (plano_cartel, 13, 15, {})]
else:
    tramos = [(plano_calle, 0, 2, {}), (plano_ventana, 2, 4, {}), (plano_tetera, 4, 6, {}), (plano_calle, 6, 8, {'inicio': 2.0})]
for fn, a, b, kw in tramos:
    fn(int(round(a * FPS)) + 1, int(round((b - a) * FPS)), **kw)
print("ok", PIEZA)
