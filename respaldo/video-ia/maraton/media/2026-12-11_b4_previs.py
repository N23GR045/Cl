# Previs del bloque 4 — Maratón Vídeo IA 2026-12-11 · «La mañana que no arrancó» (pieza final del día).
# Blender 5.x (bpy), Cycles con pocas muestras. 9:16, 24 s = 3 clips de 8 s. Render fotograma a fotograma.
# Uso: python3 2026-12-11_b4_previs.py -- <salida> [--stills]
import bpy, math, sys, os
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/b4"]
OUT = args[0]; STILLS = "--stills" in sys.argv
FPS = 8; DUR = 24
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 5)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]


def mat(name, col, rough=0.6, emit=0.0, metal=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Transmission Weight"].default_value = trans
    return m


def emis(m, s): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = s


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


def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))
def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)


# --- Materiales -------------------------------------------------------------
M_suelo = mat("asfalto", (0.12, 0.13, 0.16), 0.35)
M_esc = mat("escarcha", (0.75, 0.85, 0.95), 0.25)
M_coche = mat("carroceria", (0.55, 0.12, 0.10), 0.3, metal=0.4)
M_cristal = mat("cristal", (0.05, 0.07, 0.1), 0.05, trans=0.6)
M_hielo = mat("hielo_parabrisas", (0.85, 0.92, 1.0), 0.5)
M_faro = mat("faro", (1.0, 0.7, 0.35), 0.2, emit=0.0)
M_testigo = mat("testigo", (1.0, 0.45, 0.05), 0.3, emit=0.0)
M_chaq = mat("chaqueta", (0.06, 0.09, 0.2), 0.8)
M_gorro = mat("gorro_mostaza", (0.85, 0.6, 0.08), 0.9)
M_reflec = mat("raya_naranja", (1.0, 0.4, 0.05), 0.4, emit=0.8)
M_piel = mat("piel", (0.75, 0.52, 0.4), 0.6)
M_bat = mat("bateria", (0.08, 0.08, 0.08), 0.5)
M_rojo = mat("pinza_roja", (0.9, 0.05, 0.03), 0.4)
M_negro = mat("pinza_negra", (0.02, 0.02, 0.02), 0.4)
M_lcd = mat("multimetro", (0.3, 1.0, 0.4), 0.3, emit=0.0)
M_farola = mat("farola", (1.0, 0.75, 0.45), 0.3, emit=6.0)
M_casa = mat("fachada", (0.25, 0.25, 0.3), 0.8)
M_ventana = mat("ventana", (1.0, 0.7, 0.4), 0.5, emit=2.0)

# --- Mundo ------------------------------------------------------------------
obj("plane", "suelo", (0, 0, 0), (30, 30, 1), M_suelo)
obj("plane", "acera_escarcha", (0, 3.2, 0.02), (30, 1.4, 1), M_esc)
for i in range(6):
    obj("cube", f"casa{i}", (-12 + i * 5, 7, 2.5), (2.2, 1.5, 2.5), M_casa)
    obj("plane", f"ventana{i}", (-12 + i * 5 + 0.6, 5.48, 2.6), (0.4, 0.5, 1), M_ventana, rot=(math.pi / 2, 0, 0))
obj("cylinder", "poste", (2.6, 2.6, 2.2), (0.06, 0.06, 2.2), M_casa, vertices=12)
obj("uv_sphere", "farola", (2.6, 2.6, 4.4), (0.25, 0.25, 0.18), M_farola, segments=16, ring_count=8)
lf = bpy.data.lights.new("lf", 'POINT'); lf.energy = 300; lf.color = (1, 0.72, 0.45)
lfo = bpy.data.objects.new("lf", lf); sc.collection.objects.link(lfo); lfo.location = (2.6, 2.6, 4.1)

# Sol de amanecer (sube y se calienta en el clip 3)
sol = bpy.data.lights.new("sol", 'SUN'); solo = bpy.data.objects.new("sol", sol); sc.collection.objects.link(solo)
solo.rotation_euler = (math.radians(82), 0, math.radians(-60))

# --- Coche (el agua/acción va siempre de derecha a izquierda; morro hacia la izquierda) --
coche = bpy.data.objects.new("coche", None); sc.collection.objects.link(coche)
obj("cube", "chasis", (0, 0, 0.55), (2.0, 0.85, 0.35), M_coche, parent=coche)
cab = obj("cube", "cabina", (0.35, 0, 1.15), (1.15, 0.8, 0.32), M_coche, parent=coche)
techo = obj("cube", "techo_esc", (0.35, 0, 1.49), (1.15, 0.8, 0.03), M_esc, parent=coche)
para = obj("cube", "parabrisas", (-0.85, 0, 1.15), (0.04, 0.74, 0.28), M_cristal, rot=(0, math.radians(-28), 0), parent=coche)
hielo = obj("cube", "hielo", (-0.88, 0, 1.15), (0.03, 0.75, 0.29), M_hielo, rot=(0, math.radians(-28), 0), parent=coche)
capo_piv = bpy.data.objects.new("capo_piv", None); sc.collection.objects.link(capo_piv); capo_piv.parent = coche
capo_piv.location = (-0.75, 0, 0.92)
capo = obj("cube", "capo", (-0.62, 0, 0.0), (0.62, 0.84, 0.03), M_coche, parent=capo_piv)
obj("cube", "capo_esc", (-0.62, 0, 0.035), (0.62, 0.84, 0.01), M_esc, parent=capo_piv)
for y in (-0.6, 0.6):
    obj("cube", f"faro{y}", (-2.01, y, 0.65), (0.02, 0.18, 0.08), M_faro, parent=coche)
    for x in (-1.3, 1.3):
        obj("cylinder", f"rueda{x}{y}", (x, y * 1.45, 0.32), (0.32, 0.32, 0.12), M_negro, rot=(math.pi / 2, 0, 0), parent=coche, vertices=16)
bat = obj("cube", "bateria", (-1.3, 0.35, 0.82), (0.2, 0.13, 0.12), M_bat, parent=coche)
borne_r = obj("cylinder", "borne_rojo", (-1.3, 0.25, 0.97), (0.03, 0.03, 0.03), M_rojo, parent=coche, vertices=10)
obj("cylinder", "borne_negro", (-1.3, 0.45, 0.97), (0.03, 0.03, 0.03), M_negro, parent=coche, vertices=10)
# Salpicadero (visto desde dentro)
dash = obj("cube", "salpicadero", (-0.55, 0, 0.98), (0.12, 0.7, 0.08), M_bat, parent=coche)
testigos = [obj("cube", f"testigo{i}", (-0.425, -0.3 + i * 0.12, 1.0), (0.012, 0.045, 0.03), M_testigo, parent=coche) for i in range(5)]
llave = obj("cube", "llave", (-0.41, -0.42, 0.95), (0.03, 0.01, 0.05), M_reflec, parent=coche)
lfaro = bpy.data.lights.new("lfaro", 'SPOT'); lfaro.spot_size = math.radians(55); lfaro.color = (1, 0.75, 0.4)
lfo2 = bpy.data.objects.new("lfaro", lfaro); sc.collection.objects.link(lfo2); lfo2.location = (-2.2, 0, 0.7)
lfo2.rotation_euler = (0, math.radians(-90), 0)

lt = bpy.data.lights.new("trabajo", 'POINT'); lt.color = (0.85, 0.9, 1.0)
luz_trabajo = lt; lto = bpy.data.objects.new("trabajo", lt); sc.collection.objects.link(lto); lto.location = (-1.6, -0.2, 1.6)

li = bpy.data.lights.new("interior", 'POINT'); li.color = (0.6, 0.75, 1.0)
lio = bpy.data.objects.new("interior", li); sc.collection.objects.link(lio); lio.location = (0.0, -0.2, 1.35)

# --- Lola (personaje inventado): firma asimétrica = raya naranja SOLO en la manga derecha, trapo rojo en bolsillo izquierdo
lola = bpy.data.objects.new("lola", None); sc.collection.objects.link(lola)
obj("cylinder", "cuerpo", (0, 0, 0.95), (0.22, 0.16, 0.45), M_chaq, parent=lola, vertices=16)
obj("cylinder", "piernas", (0, 0, 0.3), (0.18, 0.13, 0.3), M_negro, parent=lola, vertices=12)
obj("uv_sphere", "cabeza", (0, 0, 1.6), (0.14, 0.14, 0.16), M_piel, parent=lola, segments=16, ring_count=8)
obj("uv_sphere", "gorro", (0, 0, 1.7), (0.15, 0.15, 0.1), M_gorro, parent=lola, segments=16, ring_count=8)
brazo_d = obj("cylinder", "brazo_der", (0, -0.27, 1.0), (0.06, 0.06, 0.32), M_chaq, parent=lola, vertices=10)
obj("cylinder", "raya", (0, -0.27, 1.05), (0.065, 0.065, 0.04), M_reflec, parent=lola, vertices=10)
brazo_i = obj("cylinder", "brazo_izq", (0, 0.27, 1.0), (0.06, 0.06, 0.32), M_chaq, parent=lola, vertices=10)
obj("cube", "trapo_rojo", (0.15, 0.12, 0.55), (0.03, 0.06, 0.1), M_rojo, parent=lola)
rasq = obj("cube", "rasqueta", (-0.3, -0.3, 1.25), (0.02, 0.1, 0.06), M_gorro, parent=lola)
pinza = obj("cube", "pinza", (-0.25, 0.3, 0.8), (0.04, 0.02, 0.03), M_rojo, parent=lola)
vaho = obj("uv_sphere", "vaho", (-0.25, 0, 1.58), (0.08, 0.08, 0.06), mat("vaho", (0.9, 0.95, 1), 0.9, alpha=0.4), parent=lola, segments=8, ring_count=6)

# --- Cámaras ----------------------------------------------------------------
cams = {
    "P1": cam("P1", (0.35, -0.15, 1.25), (-0.7, -0.15, 1.0), 24),       # dentro: llave + testigos
    "P2": cam("P2", (-1.0, -6.5, 1.5), (0.2, 0, 1.0), 30),             # exterior medio, Lola entra por la derecha
    "P3": cam("P3", (-4.2, -3.0, 1.7), (-0.9, -0.6, 1.1), 28),          # llega al parabrisas, rasqueta en alto (handoff 1)
    "P4": cam("P4", (-2.3, -0.7, 1.75), (-0.88, -0.1, 1.15), 38),       # rasqueta ASMR macro
    "P5": cam("P5", (-1.8, 0.0, 1.6), (-1.3, 0.35, 0.85), 45),         # batería + multímetro
    "P6": cam("P6", (-3.2, -1.6, 1.4), (-1.3, 0.2, 0.9), 32),          # saca las pinzas (handoff 2)
    "P7": cam("P7", (-1.55, 0.05, 1.25), (-1.3, 0.25, 0.97), 55),      # pinza roja primero
    "P8": cam("P8", (0.3, -0.2, 1.25), (-0.7, -0.4, 0.98), 30),        # pausa: mano en la llave
    "P9": cam("P9", (-7.5, -4.5, 1.2), (-1.0, 0, 0.9), 26),            # gran plano final: faros y amanecer
}
# Guion de planos (inicio en s)
PLANOS = [(0, "P1"), (1.0, "P2"), (4.0, "P3"), (8.0, "P4"), (11.0, "P5"), (14.0, "P6"), (16.0, "P7"), (19.0, "P8"), (20.5, "P9")]


def plano(t):
    p = PLANOS[0][1]
    for ini, n in PLANOS:
        if t >= ini: p = n
    return p


def estado(t):
    # cielo: azul frío → amanecer cálido en el clip 3
    k = ease((t - 20.5) / 3.5)
    bg.inputs[0].default_value = (*lerp3((0.02, 0.035, 0.08), (0.25, 0.13, 0.07), k), 1)
    bg.inputs[1].default_value = lerp(0.6, 1.2, k)
    sol.energy = lerp(0.4, 3.0, k); sol.color = lerp3((0.6, 0.75, 1.0), (1.0, 0.65, 0.35), k)
    solo.rotation_euler = (math.radians(lerp(84, 74, k)), 0, math.radians(-60))
    # testigos: parpadean con cada «clic» en el gancho (0–1 s) y en el intento de P8
    clic = (t < 1.0 and (t * 4) % 1 < 0.4) or (19.5 < t < 20.3 and (t * 4) % 1 < 0.4)
    for m in (M_testigo,): emis(m, 18.0 if clic else (1.2 if t < 20.5 else 6.0))
    li.energy = 6 if plano(t) in ('P1', 'P8') else 0
    arranca = t >= 20.5
    emis(M_faro, 25.0 if arranca else 0.0); lfaro.energy = 900 if arranca else 0
    llave.rotation_euler = (math.radians(30 if (clic or (19.5 < t < 20.7)) else 0), 0, 0)
    # Lola: entra de derecha a izquierda (1–4 s), se queda delante del capó
    if t < 1.0:
        lola.location = (6, -1.6, 0)
    else:
        lola.location = lerp3((5.5, -1.6, 0), (-1.1, -1.2, 0), ease((t - 1.0) / 3.0)) if t < 11 else (-1.6, -1.15, 0)
    lola.rotation_euler = (0, 0, math.radians(90 if t < 4 else 20))
    # capó: se abre 5–7 s
    capo_piv.rotation_euler = (0, math.radians(lerp(0, 55, ease((t - 11.0) / 1.0))), 0)
    luz_trabajo.energy = 40 if t >= 11 else 0
    cab.hide_render = plano(t) in ('P1', 'P8'); techo.hide_render = cab.hide_render
    # rasqueta y hielo (8–11 s): tres pasadas, el hielo se encoge desde un lado
    if 8 <= t < 11:
        s = (t - 8) / 3
        rasq.location = (-0.3, -0.3 + 0.25 * math.sin(s * math.pi * 6), 1.25)
        hielo.scale = (0.03, 0.75 * (1 - 0.8 * s), 0.29); hielo.location = (-0.88, 0.75 * 0.8 * s, 1.15)
    elif t >= 11:
        hielo.scale = (0.03, 0.15, 0.29); hielo.location = (-0.88, 0.6, 1.15)
    # multímetro: se enciende a los 12 s (11,9 V se rotula en montaje)
    emis(M_lcd, 3.0 if 12 <= t < 16 else 0.0)
    # pinza roja: va al borne rojo 16–18.5 s
    if t >= 16:
        pinza.location = lerp3((-0.25, 0.3, 0.8), (0.1, 1.45, 0.97), ease((t - 16) / 2.5))
    # vaho: respira cada 2 s; en el plano final más denso
    r = 0.5 + 0.5 * math.sin(t * math.pi)
    vaho.scale = (0.08 + 0.08 * r, 0.08 + 0.05 * r, 0.06 + 0.04 * r)
    sc.camera = cams[plano(t)][0]


if STILLS:
    for t in (0.1, 3.0, 6.5, 9.5, 12.5, 15.0, 17.5, 19.8, 23.5):
        estado(t); sc.render.filepath = f"{OUT}/still_{t:04.1f}.png"; bpy.ops.render.render(write_still=True)
else:
    for f in range(DUR * FPS):
        t = f / FPS; estado(t)
        sc.render.filepath = f"{OUT}/f_{f:04d}.png"; bpy.ops.render.render(write_still=True)
print("OK")
