# Previs del bloque 2 — Maratón Vídeo IA 2026-12-12 («Hilo invisible: cortes por color y por movimiento»).
# Dos animatics 9:16 de 15 s: «Seis manchas» (corte por color, Averías Comunes) y «Todo cae» (corte por movimiento, Natural Life RP).
# Blender 5.x (bpy), Cycles con pocas muestras. Uso: python3 2026-12-12_b2_previs.py -- <salida> <manchas|cae>
import bpy, math, sys, os
args = sys.argv[sys.argv.index("--") + 1:]
OUT, PIEZA = args[0], args[1]
FPS = 8; DUR = 15
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 6)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[1].default_value = 0.25


def mat(name, col, rough=0.6, emit=0.0, metal=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    b.inputs["Transmission Weight"].default_value = trans
    return m


def cemento(name, col):
    """Hormigón con textura de ruido (lo que pedía el «Qué mejorar» del bloque 1: materiales menos lisos)."""
    m = mat(name, col, 0.85); nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 40; tex.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (col[0] * 0.6, col[1] * 0.6, col[2] * 0.6, 1)
    ramp.color_ramp.elements[1].color = (min(1, col[0] * 1.3), min(1, col[1] * 1.3), min(1, col[2] * 1.3), 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def obj(kind, name, loc, scale=(1, 1, 1), m=None, rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.name = name; o.scale = scale
    if m: o.data.materials.append(m)
    return o


def cam(loc, target, lens=35):
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c)
    c.location = loc; c.data.lens = lens
    e = bpy.data.objects.new("cam_t", None); sc.collection.objects.link(e); e.location = target
    tc = c.constraints.new('TRACK_TO'); tc.target = e
    sc.camera = c
    return c, e


def luz(kind, loc, energy, col=(1, 1, 1), size=1.0, rot=(0, 0, 0)):
    l = bpy.data.lights.new("l", kind); l.energy = energy; l.color = col
    if kind == 'AREA': l.size = size
    o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o


def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)


def render(frame_fn):
    a, b = int(os.environ.get('DESDE', 0)), int(os.environ.get('HASTA', FPS * DUR))
    paso = int(os.environ.get('PASO', 1))  # PASO=2: renderiza 1 de cada 2 fotogramas (el montaje rellena)
    for f in range(a, b, paso):
        if os.path.exists(f"{OUT}/f{f:04d}.png") and os.environ.get('SALTAR'): continue
        frame_fn(f / FPS)
        sc.render.filepath = f"{OUT}/f{f:04d}.png"
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------
if PIEZA == "manchas":
    # Encuadre FIJO (es la regla del corte por color: todo igual salvo el color).
    bg.inputs[0].default_value = (0.03, 0.03, 0.035, 1)
    obj("plane", "suelo", (0, 0, 0), (4, 4, 1), cemento("hormigon", (0.16, 0.155, 0.15)))
    M_bajos = mat("bajos", (0.04, 0.04, 0.045), 0.5, metal=0.6)
    obj("cube", "bajos", (0, 0.4, 0.55), (1.6, 1.2, 0.12), M_bajos)           # bajos del coche
    obj("cube", "carter", (0, 0.1, 0.4), (0.35, 0.3, 0.06), M_bajos)
    M_rueda = mat("rueda", (0.02, 0.02, 0.02), 0.8)
    for x in (-1.25, 1.25):
        obj("cylinder", "rueda", (x, -0.4, 0.32), (0.32, 0.32, 0.18), M_rueda, rot=(0, math.pi / 2, 0))
    COLORES = {  # nombre: (color, rugosidad, transmisión)
        "intriga": ((0.05, 0.05, 0.05), 0.05, 0.0),
        "transparente": ((0.9, 0.95, 1.0), 0.02, 1.0),
        "azul": ((0.05, 0.35, 0.95), 0.03, 0.4),
        "marron": ((0.12, 0.05, 0.015), 0.08, 0.0),
        "verde": ((0.1, 0.85, 0.15), 0.03, 0.35),
        "rojo": ((0.65, 0.02, 0.03), 0.04, 0.3),
        "amarillo": ((0.95, 0.75, 0.25), 0.03, 0.5),
    }
    MATS = {k: mat("liq_" + k, *v[:2], trans=v[2]) for k, v in COLORES.items()}
    charco = obj("uv_sphere", "charco", (0, 0.05, 0.005), (0.4, 0.3, 0.012), MATS["intriga"], segments=48, ring_count=16)
    gota = obj("uv_sphere", "gota", (0, 0.05, 0.38), (0.035, 0.035, 0.05), MATS["intriga"])
    carton = obj("plane", "carton", (0, 0.05, 0.002), (0.6, 0.45, 1), mat("carton", (0.92, 0.9, 0.85), 0.9))
    luz('AREA', (0, -1.5, 1.4), 45, (1.0, 0.82, 0.6), 2.0, (math.radians(60), 0, 0))   # luz de garaje cálida
    luz('AREA', (1.5, 1, 0.25), 30, (0.6, 0.7, 1.0), 1.0, (0, math.radians(90), 0))     # rebote frío lateral
    c, e = cam((0, -1.05, 0.42), (0, 0.1, 0.03), 30)
    ORDEN = ["transparente", "azul", "marron", "verde", "rojo", "amarillo"]   # escalada: de tranquilo a «no lo muevas»

    def frame(t):
        if t < 1.5: clave, tl = "intriga", t
        elif t < 13.5: i = int((t - 1.5) // 2); clave, tl = ORDEN[i], (t - 1.5) % 2
        else: clave, tl = "amarillo", t - 13.5
        charco.data.materials[0] = MATS[clave]; gota.data.materials[0] = MATS[clave]
        # la gota cae justo en el corte (0,0 s de cada plano toca el charco): el ojo sigue el impacto y el color cambia
        ciclo = (t % 2) if t >= 1.5 else t / 1.5 * 2
        gota.location.z = 0.38 - 0.37 * ease(min(1, ciclo / 1.2)) if ciclo < 1.2 else 0.38
        gota.hide_render = ciclo >= 1.2 and ciclo < 1.4
        s = 1 + 0.06 * math.sin(min(1, ciclo / 0.3) * math.pi) if ciclo < 0.3 else 1   # ondita del impacto
        charco.scale = (0.4 * s, 0.3 * s, 0.012)
        carton.hide_render = t < 13.5
        charco.location.z = 0.006 if t >= 13.5 else 0.005
        # empuje lento dentro de cada plano (2 s): da vida sin mover el encuadre en el corte
        c.location.y = -1.05 + 0.12 * ease(tl / 2)
    render(frame)

else:  # «Todo cae»: corte por movimiento; el objeto cae siempre por el centro y a la misma velocidad en pantalla
    PLANOS = [  # (inicio, fin, fondo, luz, nombre)
        (0.0, 3.5, (0.12, 0.13, 0.15), (1.0, 0.95, 0.85), "llaves"),
        (3.5, 7.0, (0.25, 0.2, 0.12), (1.0, 0.75, 0.45), "moneda"),
        (7.0, 10.5, (0.02, 0.03, 0.08), (0.4, 0.6, 1.0), "gota"),
        (10.5, 13.0, (0.1, 0.07, 0.06), (1.0, 0.85, 0.7), "mochila"),
        (13.0, 15.0, (0.0, 0.0, 0.0), (1.0, 0.78, 0.24), "titulo"),
    ]
    fondo = obj("plane", "fondo", (0, 1.5, 1.2), (3, 3, 1), mat("fondo", (0.5, 0.5, 0.5), 0.8), rot=(math.pi / 2, 0, 0))
    base = obj("cube", "base", (0, 0.2, -0.15), (1.4, 0.8, 0.15), mat("base", (0.3, 0.3, 0.3), 0.6))
    M_oro = mat("oro", (0.9, 0.7, 0.3), 0.25, metal=1.0)
    M_vidrio = mat("vidrio", (0.8, 0.9, 1.0), 0.02, trans=1.0)
    M_mochila = mat("mochila", (0.15, 0.3, 0.2), 0.8)
    M_neon = mat("neon", (1.0, 0.2, 0.6), 0.5, emit=6)
    M_amar = mat("acento", (1.0, 0.78, 0.24), 0.4, emit=4)
    llave = obj("cube", "llave", (0, 0, 2), (0.08, 0.025, 0.26), M_oro)
    moneda = obj("cylinder", "moneda", (0, 0, 2), (0.16, 0.16, 0.02), M_oro, rot=(math.pi / 2, 0, 0))
    gota = obj("uv_sphere", "gota", (0, 0, 2), (0.1, 0.1, 0.13), M_vidrio)
    mochila = obj("cube", "mochila", (0, 0, 2), (0.22, 0.12, 0.28), M_mochila)
    ranura = obj("cube", "parquimetro", (0, 0.1, 0.25), (0.25, 0.15, 0.25), mat("gris", (0.35, 0.37, 0.4), 0.4, metal=0.7))
    cristal = obj("plane", "parabrisas", (0, 0.2, 0.05), (1.2, 0.8, 1), M_vidrio, rot=(math.radians(-25), 0, 0))
    neon = obj("cube", "neon", (0.7, 1.4, 1.6), (0.5, 0.03, 0.06), M_neon)
    cama = obj("cube", "cama", (0, 0.2, 0.05), (0.9, 0.6, 0.1), mat("colcha", (0.75, 0.72, 0.68), 0.9))
    barra = obj("cube", "barra", (0, 0.3, 1.0), (0.9, 0.02, 0.02), M_amar)
    principal = luz('AREA', (0.8, -1.5, 2.2), 160, (1, 1, 1), 1.5, (math.radians(50), 0, math.radians(20)))
    c, e = cam((0, -3.2, 1.0), (0, 0, 0.9), 40)
    OBJ = {"llaves": llave, "moneda": moneda, "gota": gota, "mochila": mochila}
    EXTRA = {"moneda": [ranura], "gota": [cristal, neon], "mochila": [cama], "titulo": [barra]}
    TODOS = [ranura, cristal, neon, cama, barra]

    def frame(t):
        for ini, fin, fcol, lcol, nombre in PLANOS:
            if ini <= t < fin or (nombre == "titulo" and t >= fin - 0.01):
                break
        tl, d = t - ini, fin - ini
        fondo.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*fcol, 1)
        bg.inputs[0].default_value = (*fcol, 1)
        principal.data.color = lcol
        for o in TODOS: o.hide_render = o not in EXTRA.get(nombre, [])
        base.hide_render = nombre in ("titulo", "gota")
        for k, o in OBJ.items():
            o.hide_render = k != nombre
        if nombre in OBJ:
            o = OBJ[nombre]
            # Caída continua entre planos: entra arriba ya en movimiento (velocidad heredada del plano anterior),
            # cruza el centro del encuadre a mitad de plano y aterriza al final. El corte cae a media caída.
            k = tl / d
            z = lerp(2.1, 0.2 if nombre != "gota" else 0.12, k ** 1.6)
            o.location = (0, 0, z)
            o.rotation_euler.z = tl * 2.5
        barra.scale.x = 0.9 * ease((t - 13.0) / 0.6) + 0.001 if nombre == "titulo" else 0.9
        c.location.z = 1.0 - 0.08 * ease(tl / d)   # mínima grúa abajo: acompaña la caída
    render(frame)
