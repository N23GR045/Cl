# Previs del bloque 3 — Maratón Vídeo IA 2026-12-11. Blender 5.x (bpy), Cycles con pocas muestras.
# Uso: python3 2026-12-11_b3_previs.py -- <salida> <pieza: carta|mecanica|mapa> [--stills]
# carta    = «La última carta» (16:9, 24 s, 3 clips de 8 s, continuidad de personaje y dirección de pantalla)
# mecanica = «Se busca mecánica» (9:16, 15 s, anuncio de Natural Life RP)
# mapa     = planta cenital de «La última carta» con el eje de 180° y las cámaras
import bpy, math, sys, os, random
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/b3", "carta"]
OUT, PIEZA = args[0], args[1]
STILLS = "--stills" in sys.argv
FPS = 8
os.makedirs(OUT, exist_ok=True)
random.seed(3)


def escena(w, h, cielo=(0.05, 0.05, 0.1)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 6)); sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (*cielo, 1)
    return sc


def mat(name, col, rough=0.6, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = emit
    return m


def emis(m, s): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = s


def obj(kind, name, loc, scale=(1, 1, 1), m=None, rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.name = name; o.scale = scale
    if m: o.data.materials.append(m)
    return o


def cam(name, loc, target, lens=35):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); bpy.context.scene.collection.objects.link(c)
    c.location = loc; c.data.lens = lens
    e = bpy.data.objects.new(name + "_t", None); bpy.context.scene.collection.objects.link(e); e.location = target
    tc = c.constraints.new('TRACK_TO'); tc.target = e
    return c, e


def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))


def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))


def render(sc, n, fn):
    for i in range(n):
        t = i / FPS
        if STILLS and not fn(t, still_check=True): continue
        fn(t)
        sc.render.filepath = f"{OUT}/f_{i:04d}.png"
        bpy.ops.render.render(write_still=True)


# ---------- Personaje: la cartera (siempre igual) ----------
def cartera(x=0, y=0):
    amarillo = mat("chubasquero", (0.95, 0.68, 0.08), 0.45)
    plata = mat("franja", (0.85, 0.85, 0.9), 0.2, metal=1)
    pelo = mat("pelo", (0.02, 0.02, 0.02), 0.5)
    cuero = mat("cartera", (0.35, 0.17, 0.06), 0.55)
    marino = mat("pantalon", (0.03, 0.05, 0.14), 0.7)
    g = bpy.data.objects.new("cartera", None); bpy.context.scene.collection.objects.link(g)
    partes = [
        obj("cylinder", "cuerpo", (0, 0, 1.15), (0.28, 0.22, 0.45), amarillo),
        obj("cylinder", "franja", (0, 0, 1.33), (0.285, 0.225, 0.03), plata),
        obj("cylinder", "piernas", (0, 0, 0.42), (0.2, 0.15, 0.42), marino),
        obj("uv_sphere", "cabeza", (0, 0, 1.82), (0.2, 0.2, 0.23), pelo),
        obj("cube", "bolsa", (0.05, -0.3, 0.95), (0.18, 0.07, 0.15), cuero),   # siempre a SU derecha (-Y si mira a +X)
    ]
    for p in partes: p.parent = g
    g.location = (x, y, 0)
    return g


# ======================= LA ÚLTIMA CARTA =======================
def carta():
    sc = escena(384, 216, (0.9, 0.55, 0.3))
    bg = sc.world.node_tree.nodes["Background"]
    obj("plane", "suelo", (0, 0, 0), (60, 30, 1), mat("arena", (0.32, 0.27, 0.2), 0.9))
    obj("plane", "mar", (0, 22, 0.02), (60, 10, 1), mat("mar", (0.04, 0.12, 0.22), 0.15))
    obj("plane", "camino", (0, 0, 0.01), (30, 1.4, 1), mat("camino", (0.15, 0.14, 0.13), 0.8))
    blanco = mat("faro", (0.85, 0.85, 0.82), 0.6); rojo = mat("banda", (0.6, 0.05, 0.04), 0.6)
    obj("cylinder", "faro", (14, 2.5, 5), (1.4, 1.4, 5), blanco)
    obj("cylinder", "banda", (14, 2.5, 6.5), (1.42, 1.42, 0.6), rojo)
    lamp_m = mat("lampara", (1.0, 0.75, 0.35), 0.3)
    obj("uv_sphere", "lampara", (14, 2.5, 10.6), (0.9, 0.9, 0.7), lamp_m)
    puerta = obj("cube", "puerta", (14, 1.05, 1.1), (0.55, 0.06, 1.1), mat("puerta", (0.18, 0.1, 0.05), 0.6))
    haz_m = mat("haz", (1.0, 0.8, 0.45), 0.3)
    haz = obj("cone", "haz", (14, 2.5, 10.6), (0.8, 0.8, 9), haz_m, rot=(0, math.pi / 2, 0))
    haz.hide_render = True
    sobre = obj("cube", "sobre", (0, 0, 0), (0.12, 0.01, 0.08), mat("sobre", (0.95, 0.9, 0.78), 0.7))
    sello = obj("cylinder", "sello", (0, 0, 0), (0.03, 0.03, 0.01), mat("lacre", (0.7, 0.02, 0.02), 0.4), rot=(math.pi / 2, 0, 0))
    sello.parent = sobre; sello.location = (0, -1.2, 0)
    bici = [obj("torus", "rueda1", (0, 0, 0.35), (0.35, 0.35, 0.35), mat("rueda", (0.05, 0.05, 0.05)), rot=(math.pi / 2, 0, 0)),
            obj("torus", "rueda2", (0, 0, 0.35), (0.35, 0.35, 0.35), mat("rueda2", (0.05, 0.05, 0.05)), rot=(math.pi / 2, 0, 0))]
    ella = cartera()
    sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", 'SUN')); sc.collection.objects.link(sol)
    sol.rotation_euler = (math.radians(70), 0, math.radians(110))  # luz desde la DERECHA de cuadro (detrás del faro)
    gotas = [obj("cylinder", f"gota{i}", (random.uniform(-15, 18), random.uniform(-6, 6), random.uniform(0, 6)), (0.008, 0.008, 0.18),
                 mat(f"g{i}", (0.7, 0.75, 0.85), 0.1, 0.6)) for i in range(120)]

    rendija = bpy.data.objects.new("rendija", bpy.data.lights.new("rendija", 'POINT')); sc.collection.objects.link(rendija)
    rendija.location = (13.6, 0.3, 0.4); rendija.data.color = (1, 0.8, 0.5)
    cams = {
        "1a": cam("c1a", (-8, -16, 2.2), (-6, 2, 1.5), 30),     # plano general, bici L→R
        "1b": cam("c1b", (-1.6, -3.4, 1.6), (-3.8, 0, 1.4), 40),  # plano medio: mira el sobre y luego a la derecha
        "2a": cam("c2a", (5, -9, 1.8), (9, 1, 1.4), 32),         # camina L→R hacia el faro
        "2b": cam("c2b", (11.6, -2.2, 1.7), (13.3, 1, 1.3), 50),  # en la puerta
        "3a": cam("c3a", (13.2, -0.6, 0.25), (14, 1.0, 0.1), 40),  # sobre bajo la puerta, a ras de suelo
        "3b": cam("c3b", (8, -9, 0.6), (13, 2, 6), 24),           # contrapicado: se enciende la lámpara
    }
    sc.render.film_transparent = False

    def plano(t):
        return "1a" if t < 4 else "1b" if t < 8 else "2a" if t < 12 else "2b" if t < 16 else "3a" if t < 19 else "3b"

    def estado(t, still_check=False):
        p = plano(t)
        if still_check: return abs(t - {"1a": 2, "1b": 6.5, "2a": 10, "2b": 14.5, "3a": 17.5, "3b": 22.5}[p]) < 0.07
        sc.camera = cams[p][0]
        # luz: dorado (clip 1) → hora azul (clip 2) → azul y lámpara cálida (clip 3)
        clip = 0 if t < 8 else 1 if t < 16 else 2
        cielo = [(0.95, 0.55, 0.28), (0.18, 0.25, 0.5), (0.06, 0.09, 0.22)][clip]
        bg.inputs[0].default_value = (*cielo, 1); bg.inputs[1].default_value = [1.0, 0.7, 0.45][clip]
        sol.data.energy = [3.5, 1.2, 0.4][clip]; sol.data.color = [(1, 0.7, 0.4), (0.6, 0.7, 1), (0.5, 0.6, 1)][clip]
        for g in gotas: g.hide_render = clip == 0
        # personaje siempre de izquierda a derecha
        cabeza = bpy.data.objects['cabeza']
        if t < 4:
            x = lerp(-14, -4, t / 4); ella.location = (x, 0, 0.35)
            for i, b in enumerate(bici): b.hide_render = False; b.location = (x - 0.55 + i * 1.1, 0, 0.35)
            sobre.hide_render = True
        elif t < 8:
            ella.location = (-4, 0, 0)
            for b in bici: b.hide_render = False; b.location = (b.location.x, 0, 0.35)
            bici[0].location = (-4.9, 0.5, 0.35); bici[1].location = (-3.8, 0.5, 0.35)
            sobre.hide_render = False; sobre.location = (-3.75, -0.35, lerp(1.0, 1.45, (t - 4) / 1.5)); sobre.rotation_euler = (0, 0, 0)
            cabeza.location = (lerp(0, 0.06, (t - 6) / 1), 0, 1.82)  # al final mira a la derecha (hacia el faro)
        elif t < 16:
            for b in bici: b.hide_render = True
            x = lerp(4, 9, (t - 8) / 4) if t < 12 else lerp(12.2, 13.0, (t - 12) / 2)
            ella.location = (x, 0.2 if t >= 12 else 0, 0)
            sobre.hide_render = t < 12; sobre.location = (x + 0.3, -0.3, 1.2)
        else:
            if t < 19:
                ella.location = (13.0, 0.2, 0)
                sobre.hide_render = False; sobre.rotation_euler = (math.pi / 2, 0, 0)
                sobre.location = (14, lerp(0.75, 1.15, (t - 16) / 2.5), 0.03)
            else:
                sobre.hide_render = True
                ella.location = (lerp(13.0, 11.6, (t - 19) / 2), lerp(0.2, -0.6, (t - 19) / 2), 0)
        rendija.data.energy = 60 if 16 <= t < 19 else 0
        on = t >= 20.5
        emis(lamp_m, 25 if on else 0.0); haz.hide_render = not on
        emis(haz_m, 2.5)
        haz.rotation_euler = (0, math.pi / 2 - 0.15, math.radians(-90 + (t - 20.5) * 40))
        return True

    render(sc, 24 * FPS, estado)


# ======================= MAPA DE CÁMARAS =======================
def mapa():
    carta_nada = None
    sc = escena(640, 360, (0.02, 0.02, 0.02))
    obj("plane", "suelo", (3, 0, 0), (22, 9, 1), mat("arena", (0.07, 0.07, 0.07)))
    obj("plane", "camino", (0, 0, 0.01), (20, 0.25, 1), mat("eje", (1.0, 0.78, 0.24), 0.5, 3))
    obj("cylinder", "faro", (14, 2.5, 0.1), (1.4, 1.4, 0.1), mat("faro", (0.9, 0.9, 0.9), 0.5, 1))
    for x in (-14, -9, -4, 4, 9, 13):
        obj("cone", f"flecha{x}", (x, 0.9, 0.05), (0.35, 0.35, 0.05), mat(f"fl{x}", (0.4, 0.9, 0.55), 0.5, 2), rot=(0, math.pi / 2, 0))
    pos = {"1a": (-8, -16), "1b": (-2.2, -2.6), "2a": (5, -9), "2b": (11.6, -2.2), "3a": (13.2, -0.6), "3b": (8, -9)}
    for k, (x, y) in pos.items():
        obj("cube", "cam" + k, (x, max(y, -8.3), 0.1), (0.45, 0.3, 0.1), mat("c" + k, (0.3, 0.6, 1.0), 0.5, 3))
    obj("plane", "prohibido", (3, 5, 0.005), (22, 4, 1), mat("prohibido", (0.35, 0.03, 0.03), 0.9, 0.4))
    c = bpy.data.objects.new("top", bpy.data.cameras.new("top")); sc.collection.objects.link(c)
    c.location = (3, -1.5, 40); c.data.type = 'ORTHO'; c.data.ortho_scale = 34; sc.camera = c
    sc.render.filepath = f"{OUT}/mapa.png"; bpy.ops.render.render(write_still=True)


# ======================= SE BUSCA MECÁNICA =======================
def mecanica():
    sc = escena(216, 384, (0.08, 0.02, 0.14))
    obj("plane", "asfalto", (0, 0, 0), (40, 40, 1), mat("asfalto", (0.03, 0.03, 0.035), 0.35))
    obj("plane", "acera", (0, 4.2, 0.08), (40, 1.2, 1), mat("acera", (0.12, 0.11, 0.13), 0.8))
    violeta = mat("farola", (0.62, 0.3, 1.0), 0.3, 18)
    for i in range(8):
        x = -14 + i * 4
        obj("cylinder", f"poste{i}", (x, 4.6, 2.5), (0.07, 0.07, 2.5), mat(f"p{i}", (0.1, 0.1, 0.1)))
        obj("uv_sphere", f"luz{i}", (x, 4.3, 5.0), (0.25, 0.25, 0.12), violeta)
        l = bpy.data.objects.new(f"pl{i}", bpy.data.lights.new(f"pl{i}", 'POINT')); sc.collection.objects.link(l)
        l.location = (x, 4.0, 4.7); l.data.energy = 250; l.data.color = (0.65, 0.35, 1)
    carroceria = mat("coche", (0.55, 0.56, 0.6), 0.3, metal=0.6)

    def coche(n, x, y, col=None):
        m = col or carroceria
        b = obj("cube", n, (x, y, 0.55), (1.9, 0.85, 0.35), m)
        cab = obj("cube", n + "c", (x - 0.2, y, 1.15), (1.0, 0.78, 0.3), mat(n + "v", (0.05, 0.07, 0.1), 0.1)); cab.parent = None
        intermit = [obj("uv_sphere", n + f"i{k}", (x + sx * 1.92, y + sy * 0.7, 0.6), (0.08, 0.08, 0.08), mat(n + f"im{k}", (1.0, 0.45, 0.02), 0.3, 0))
                    for k, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
        faros = [obj("uv_sphere", n + f"f{k}", (x + 1.93, y + sy * 0.5, 0.65), (0.07, 0.12, 0.08), mat(n + f"fm{k}", (1, 0.95, 0.85), 0.2, 0))
                 for k, sy in enumerate((1, -1))]
        capo = obj("cube", n + "capo", (x + 1.2, y, 0.92), (0.72, 0.84, 0.03), m)
        return dict(cuerpo=[b, cab, capo] + intermit + faros, intermit=intermit, faros=faros, capo=capo, x=x)

    roto = coche("roto", 0, 2.6)
    otros = [coche(f"otro{i}", x, 2.6, mat(f"oc{i}", c, 0.3, metal=0.5)) for i, (x, c) in
             enumerate(((-12, (0.5, 0.08, 0.08)), (9, (0.08, 0.2, 0.5)), (16, (0.1, 0.35, 0.15))))]
    humo = [obj("ico_sphere", f"humo{i}", (1.3, 2.6, 1.0), (0.2, 0.2, 0.2), mat(f"h{i}", (0.42, 0.42, 0.46), 1.0, 0.15), subdivisions=1) for i in range(5)]
    naranja = mat("mono", (1.0, 0.42, 0.05), 0.6)
    meca = bpy.data.objects.new("mecanica", None); sc.collection.objects.link(meca)
    for p in (obj("cylinder", "mcuerpo", (0, 0, 0.95), (0.27, 0.21, 0.75), naranja),
              obj("uv_sphere", "mcabeza", (0, 0, 1.9), (0.19, 0.19, 0.22), mat("gorra", (0.1, 0.1, 0.12))),
              obj("cylinder", "llave", (0.35, -0.2, 1.2), (0.03, 0.03, 0.3), mat("llave", (0.8, 0.8, 0.85), 0.2, metal=1), rot=(0, 0.6, 0))):
        p.parent = meca
    obj("cube", "motor", (1.25, 2.6, 0.82), (0.5, 0.55, 0.15), mat("bloque", (0.12, 0.12, 0.13), 0.5, metal=0.7))
    testigo_m = mat("testigo", (1, 0.05, 0.02), 0.3, 8)
    testigo = obj("uv_sphere", "testigo", (1.3, 2.6, 0.95), (0.1, 0.1, 0.1), testigo_m)
    cams = {
        "1": cam("k1", (4.5, -1.2, 0.5), (0, 2.6, 0.9), 26),    # gancho: coche muerto bajo la farola, humo
        "2": cam("k2", (3.0, -4.5, 1.6), (0.5, 2.4, 1.1), 28),  # entra la mecánica por la izquierda
        "3": cam("k3", (2.9, 1.6, 2.6), (1.25, 2.6, 0.95), 32),   # motor: testigo rojo → verde (picado sobre el motor)
        "4": cam("k4", (2, -6, 1.3), (2, 2.6, 1.0), 24),        # arranca y se va L→R
        "5": cam("k5", (2, -13, 4.5), (2, 3, 1.0), 22),         # la calle: más coches con averías
    }

    def plano(t): return "1" if t < 1.5 else "2" if t < 4 else "3" if t < 7.5 else "4" if t < 10.5 else "5"

    def estado(t, still_check=False):
        p = plano(t)
        if still_check: return abs(t - {"1": 0.75, "2": 3.0, "3": 6.5, "4": 9.5, "5": 12.0}[p]) < 0.07
        sc.camera = cams[p][0]
        parpadeo = 6 if int(t * 2) % 2 == 0 else 0
        arreglado = t >= 6.5
        for i_ in roto["intermit"]: emis(i_.data.materials[0], 0 if arreglado else parpadeo)
        for f_ in roto["faros"]: emis(f_.data.materials[0], 20 if arreglado else 0)
        for o in otros:
            for i_ in o["intermit"]: emis(i_.data.materials[0], parpadeo if t >= 10.5 else 0)
        for i, h in enumerate(humo):
            k = (t * 0.6 + i / 6) % 1
            h.location = (1.3 + k * 0.4, 2.6, 1.0 + k * 2.2); h.scale = (0.12 + k * 0.32,) * 3; h.location.y = 2.6 + math.sin(i * 2.1) * 0.25; h.hide_render = arreglado
        emis(testigo_m, 8); testigo_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = \
            ((0.1, 1, 0.2, 1) if arreglado else (1, 0.05, 0.02, 1))
        roto["capo"].rotation_euler = (0, math.radians(-55) if 2.6 <= t < 8.5 else 0, 0)
        roto["capo"].location.z = 1.35 if 2.6 <= t < 8.5 else 0.92
        roto["capo"].location.x = 1.55 if 2.6 <= t < 8.5 else 1.2
        dx = 0
        if t >= 8.5: dx = (t - 8.5) ** 2 * 1.6
        for o in roto["cuerpo"]:
            if not hasattr(o, "_x0"): pass
        for o in roto["cuerpo"] + [testigo]:
            o["x0"] = o.get("x0", o.location.x); o.location.x = o["x0"] + dx
        mx = lerp(-3.5, 1.6, (t - 1.5) / 1.6) if t < 8.5 else lerp(1.6, 0.6, (t - 8.5) / 1.5)
        meca.location = (mx, 1.3, 0); meca.hide_render = t < 1.5
        bpy.data.objects['llave'].rotation_euler = (0, 0.6 + (math.sin(t * 9) * 0.6 if 4 <= t < 7.5 else 0), 0)
        return True

    render(sc, int(12.5 * FPS) + 1, estado)  # 12,5–15 s es el cartel final (se hace en el montaje)


{"carta": carta, "mecanica": mecanica, "mapa": mapa}[PIEZA]()
