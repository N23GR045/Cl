# Previs del bloque 1 — Maratón Vídeo IA 2026-12-12.
# Dos animatics 9:16 de 8 s: «El último turrón» (gancho mudo, patrón catástrofe) y «Todo gira» (cortes por forma en rotación).
# Blender 5.x (bpy), Cycles con pocas muestras. Uso: python3 2026-12-12_b1_previs.py -- <salida> <turron|gira>
import bpy, math, sys, os
args = sys.argv[sys.argv.index("--") + 1:]
OUT, PIEZA = args[0], args[1]
FPS = 8; DUR = 8
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 6)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[1].default_value = 0.3


def mat(name, col, rough=0.6, emit=0.0, metal=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    b.inputs["Transmission Weight"].default_value = trans
    return m


def obj(kind, name, loc, scale=(1, 1, 1), m=None, rot=(0, 0, 0), parent=None, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.name = name; o.scale = scale
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o


def cam(name, loc, target, lens=35):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(c)
    c.location = loc; c.data.lens = lens
    e = bpy.data.objects.new(name + "_t", None); sc.collection.objects.link(e); e.location = target
    tc = c.constraints.new('TRACK_TO'); tc.target = e
    return c, e


def luz(kind, loc, energy, col=(1, 1, 1), size=1.0, rot=(0, 0, 0)):
    l = bpy.data.lights.new("l", kind); l.energy = energy; l.color = col
    if kind == 'AREA': l.size = size
    o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o


def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))
def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)


def render(frame_fn):
    a, b = int(os.environ.get('DESDE', 0)), int(os.environ.get('HASTA', FPS * DUR))
    for f in range(a, b):
        t = f / FPS
        frame_fn(t)
        sc.render.filepath = f"{OUT}/f{f:04d}.png"
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------
if PIEZA == "turron":
    bg.inputs[0].default_value = (0.05, 0.035, 0.03, 1)
    M_mesa = mat("mantel", (0.45, 0.07, 0.06), 0.8)          # mantel rojo de Navidad
    M_plato = mat("plato", (0.92, 0.9, 0.85), 0.25)
    M_turron = mat("turron", (0.85, 0.72, 0.5), 0.55)
    M_alm = mat("almendra", (0.55, 0.35, 0.18), 0.5)
    M_tenedor = mat("tenedor", (0.8, 0.8, 0.82), 0.2, metal=1.0)
    M_mano_a = mat("manga_azul", (0.1, 0.2, 0.45), 0.7)
    M_mano_b = mat("manga_verde", (0.12, 0.35, 0.18), 0.7)
    M_mano_c = mat("manga_mostaza", (0.75, 0.55, 0.12), 0.7)
    M_suelo = mat("suelo", (0.3, 0.22, 0.15), 0.6)

    obj("plane", "mesa", (0, 0, 0), (1.2, 0.8, 1), M_mesa)
    obj("plane", "suelo", (0, 0, -0.9), (4, 4, 1), M_suelo)
    obj("cylinder", "plato", (0.55, 0, 0.012), (0.22, 0.22, 0.012), M_plato, vertices=48)
    turron = obj("cube", "turron", (0.68, 0, 0.06), (0.07, 0.025, 0.04), M_turron)
    for i, (x, z) in enumerate([(-0.4, 0.3), (0.3, -0.2), (0.0, 0.5), (-0.6, -0.5)]):
        obj("uv_sphere", f"alm{i}", (x, 1.02, z), (0.18, 0.05, 0.14), M_alm, parent=turron)
    # tenedores con manga (brazo) — A entra por la izquierda, B por la derecha
    def brazo(nombre, m):
        g = bpy.data.objects.new(nombre, None); sc.collection.objects.link(g)
        obj("cube", nombre + "_t", (0, 0, 0), (0.14, 0.014, 0.006), M_tenedor, parent=g)
        obj("cylinder", nombre + "_m", (-0.5, 0, 0.03), (0.06, 0.06, 0.38), m, rot=(0, math.pi / 2, 0), parent=g)
        return g
    A = brazo("A", M_mano_a); B = brazo("B", M_mano_b); B.rotation_euler = (0, 0, math.pi)
    # tercer plato (la abuela) que entra desde abajo
    C = bpy.data.objects.new("C", None); sc.collection.objects.link(C)
    obj("cylinder", "C_plato", (0, 0, 0), (0.18, 0.18, 0.01), M_plato, parent=C, vertices=48)
    obj("cylinder", "C_m", (0.5, 0, -0.03), (0.06, 0.06, 0.38), M_mano_c, rot=(0, math.pi / 2, 0), parent=C)
    luz('AREA', (0.4, -0.6, 1.4), 45, (1, 0.85, 0.65), 1.2, rot=(0.5, 0, 0))   # lámpara cálida del comedor
    luz('AREA', (-1.2, 1, 0.8), 15, (0.6, 0.7, 1), 1.5, rot=(-1, -0.6, 0))      # ventana fría de diciembre

    c1, e1 = cam("macro", (1.15, -0.45, 0.14), (0.7, 0, 0.04), 70)         # 0–1 s
    c2, e2 = cam("medio", (0.55, -1.3, 0.75), (0.55, 0, 0.05), 40)         # 1–4 s
    c3, e3 = cam("bajo", (2.0, -1.3, -0.55), (1.32, 0, -0.3), 45)
    luz('POINT', (1.7, -0.7, -0.2), 25, (1, 0.8, 0.55))   # rebote cálido bajo la mesa          # 4–5,5 s
    c4, e4 = cam("cierre", (0.55, -1.1, 0.55), (0.55, 0, 0.03), 45)        # 5,5–8 s

    def paso(t):
        # brazo A y B: avanzan 1→2,5 s, chocan en 2,6
        ka = ease((t - 1.0) / 1.5)
        A.location = lerp3((-0.6, -0.05, 0.08), (0.48, -0.03, 0.07), ka)
        B.location = lerp3((1.7, 0.05, 0.08), (0.8, 0.03, 0.07), ka)
        if 2.5 < t < 5.5: A.location.z += 0.02 * math.sin(t * 40) * max(0, 1 - (t - 2.5))
        # turrón: tambalea al borde (gancho), resbala con el choque, cae, aterriza en el plato C
        if t < 2.6:
            turron.location = (0.68, 0, 0.06); turron.rotation_euler = (0, 0.18 + 0.08 * math.sin(t * 7), 0)
        elif t < 4.0:
            k = (t - 2.6) / 1.4
            turron.location = (lerp(0.68, 1.25, k), 0, 0.06 + 0.05 * math.sin(k * math.pi) - 0.0)
            turron.rotation_euler = (0, lerp(0.26, 1.2, k), 0)
        elif t < 5.0:
            k = (t - 4.0) / 1.0
            turron.location = (lerp(1.25, 1.35, k), 0, lerp(0.06, -0.38, k * k))
            turron.rotation_euler = (0, lerp(1.2, 0.0, ease(k)), 0)
        else:
            k = ease((t - 5.0) / 0.5)
            turron.location = (1.35, 0, -0.38 + 0.03 * math.sin(min(1, (t - 5.0) / 0.3) * math.pi))
            turron.rotation_euler = (0, 0, 0)
        # plato C: entra 4,2 → 4,9 y se va con el turrón 6,0 → 7,2
        if t < 6.0:
            C.location = lerp3((2.2, 0, -0.43), (1.35, 0, -0.43), ease((t - 4.2) / 0.7))
        else:
            C.location = lerp3((1.35, 0, -0.43), (2.4, 0, -0.43), ease((t - 6.0) / 1.2))
            turron.location = (C.location.x, C.location.y, -0.36)
        sc.camera = c1 if t < 1 else c2 if t < 4 else c3 if t < 5.5 else c4
        if 4 <= t < 5.5: B.location.z += 1.5; A.location.z += 1.5   # fuera del plano bajo (trampa de rodaje)
        if t >= 5.5: e4.location = (0.62, 0, 0.03)
        if t < 1: c1.location = (1.15 - 0.06 * t, -0.45, 0.14)                         # empuje mínimo
    render(paso)

# ---------------------------------------------------------------------------
else:  # «Todo gira»: 4 planos de 2 s, el círculo SIEMPRE en el mismo sitio y la marca roja girando en continuo
    M_negro = mat("vinilo", (0.02, 0.02, 0.025), 0.25)
    M_surco = mat("surco", (0.06, 0.06, 0.07), 0.15)
    M_rojo = mat("rojo", (0.9, 0.08, 0.06), 0.4, emit=0.6)
    M_blanco = mat("blanco", (0.9, 0.9, 0.88), 0.4)
    M_gris = mat("gris", (0.55, 0.57, 0.6), 0.3, metal=0.6)
    M_vidrio = mat("vidrio", (0.2, 0.3, 0.35), 0.05, trans=0.5)
    M_goma = mat("goma", (0.03, 0.03, 0.03), 0.7)
    M_ropa = mat("ropa", (0.25, 0.4, 0.7), 0.8)
    R = 0.9   # radio común de los cuatro círculos
    W = 2 * math.pi * 3 / 8   # 3 vueltas exactas en 8 s (0,375 v/s): el último fotograma enlaza con el primero

    def grupo(nombre):
        g = bpy.data.objects.new(nombre, None); sc.collection.objects.link(g); return g
    # 1 · Vinilo
    g1 = grupo("vinilo"); r1 = grupo("vinilo_rot"); r1.parent = g1
    obj("cylinder", "disco", (0, 0, 0), (R, R, 0.01), M_negro, rot=(math.pi / 2, 0, 0), parent=r1, vertices=96)
    for k in range(5):
        obj("torus", f"surco{k}", (0, -0.012, 0), (1, 1, 1), M_surco, rot=(math.pi / 2, 0, 0), parent=r1,
            major_radius=0.4 + k * 0.1, minor_radius=0.004)
    obj("cylinder", "etiqueta", (0, -0.015, 0), (0.3, 0.3, 0.005), M_blanco, rot=(math.pi / 2, 0, 0), parent=r1, vertices=48)
    obj("uv_sphere", "marca1", (0, -0.03, 0.62), (0.09, 0.02, 0.09), M_rojo, parent=r1)
    # 2 · Lavadora (puerta redonda, calcetín rojo dando vueltas)
    g2 = grupo("lavadora"); r2 = grupo("lav_rot"); r2.parent = g2
    obj("cube", "carcasa", (0, 0.2, 0), (1.3, 0.1, 1.6), M_blanco, parent=g2)
    obj("torus", "aro", (0, -0.02, 0), (1, 1, 1), M_gris, rot=(math.pi / 2, 0, 0), parent=g2, major_radius=R, minor_radius=0.07)
    # sin disco de cristal: en Cycles a pocas muestras tapaba el tambor; el aro basta para leer «puerta»
    obj("cylinder", "tambor", (0, 0.12, 0), (R - 0.05, R - 0.05, 0.01), M_gris, rot=(math.pi / 2, 0, 0), parent=r2, vertices=64)
    for k in range(4):
        a = k * math.pi / 2 + 0.6
        obj("uv_sphere", f"ropa{k}", (0.45 * math.sin(a), 0.08, 0.45 * math.cos(a)), (0.22, 0.05, 0.15), M_ropa, parent=r2)
    obj("uv_sphere", "marca2", (0, 0.02, 0.62), (0.15, 0.05, 0.1), M_rojo, parent=r2)
    # 3 · Rueda de bici de noche (catadióptrico rojo)
    g3 = grupo("rueda"); r3 = grupo("rueda_rot"); r3.parent = g3
    obj("torus", "cubierta", (0, 0, 0), (1, 1, 1), M_goma, rot=(math.pi / 2, 0, 0), parent=r3, major_radius=R - 0.04, minor_radius=0.05)
    for k in range(12):
        obj("cylinder", f"radio{k}", (0, 0, 0), (0.006, 0.006, R - 0.05), M_gris, rot=(0, k * math.pi / 6, 0), parent=r3)
    obj("cylinder", "buje", (0, 0, 0), (0.08, 0.08, 0.06), M_gris, rot=(math.pi / 2, 0, 0), parent=r3)
    obj("cube", "marca3", (0, -0.02, 0.62), (0.06, 0.02, 0.1), M_rojo, parent=r3)
    # 4 · Reloj de cocina (segundero rojo) — y vuelta al vinilo: bucle
    g4 = grupo("reloj"); r4 = grupo("reloj_rot"); r4.parent = g4
    obj("cylinder", "esfera", (0, 0.02, 0), (R, R, 0.01), M_blanco, rot=(math.pi / 2, 0, 0), parent=g4, vertices=96)
    obj("torus", "bisel", (0, 0, 0), (1, 1, 1), M_gris, rot=(math.pi / 2, 0, 0), parent=g4, major_radius=R, minor_radius=0.05)
    for k in range(12):
        a = k * math.pi / 6
        obj("cube", f"h{k}", (0.78 * math.sin(a), -0.0, 0.78 * math.cos(a)), (0.012, 0.01, 0.05), M_negro, rot=(0, a, 0), parent=g4)
    obj("cube", "segundero", (0, -0.03, 0.32), (0.012, 0.01, 0.34), M_rojo, parent=r4)
    obj("uv_sphere", "marca4", (0, -0.035, 0.62), (0.06, 0.02, 0.06), M_rojo, parent=r4)

    grupos = [g1, g2, g3, g4]; rots = [r1, r2, r3, r4]
    fondos = [(0.25, 0.16, 0.1), (0.75, 0.8, 0.85), (0.02, 0.03, 0.08), (0.85, 0.75, 0.55)]
    luz('AREA', (0.6, -2.5, 1.6), 260, (1, 0.95, 0.9), 2.5, rot=(1.0, 0, 0.2))
    luz('AREA', (-1.5, -1, -1), 60, (0.6, 0.7, 1), 2, rot=(1.9, 0, -0.6))
    c, e = cam("frontal", (0, -5.2, 0), (0, 0, 0), 50); sc.camera = c

    def paso(t):
        i = min(3, int(t // 2))
        for k, g in enumerate(grupos):
            g.location = (0, 0, 0) if k == i else (0, 0, 50)
        ang = W * t                                  # ángulo continuo a través de los cortes
        for r in rots: r.rotation_euler = (0, ang, 0)
        bg.inputs[0].default_value = (*fondos[i], 1)
        c.location = (0, -5.2 + 0.25 * ((t % 2) / 2), 0)   # empuje lento dentro de cada plano, reinicia en el corte
    render(paso)
