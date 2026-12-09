# Laboratorio de Vídeo IA · Sesión 11 — Diálogo y labios en español
# Previs en Blender 5.x (bpy) de «La factura · Escena 2 · El tarro es prestado»:
# 4 planos buenos + 3 planos con un fallo de raccord cada uno (eje, atrezo, luz),
# mapa cenital con la línea de acción y comprobación automática de lados de pantalla.
# Uso: python3 s10_raccord_previs.py <carpeta_salida>
import bpy, math, sys, os, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, rgb, rough=0.6, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m

CLAY = mat('arcilla', (0.62, 0.6, 0.57)); SKIN_A = mat('piel_A', (0.55, 0.4, 0.3))
SKIN_B = mat('piel_B', (0.7, 0.58, 0.52)); RED = mat('panuelo_rojo', (0.6, 0.04, 0.05))
NAVY = mat('azul_trabajo', (0.08, 0.12, 0.22)); TWEED = mat('tweed', (0.32, 0.29, 0.25))
CORD = mat('pana_marron', (0.25, 0.15, 0.08)); WHITE = mat('bigote', (0.85, 0.85, 0.82))
HAIR = mat('rizos', (0.04, 0.03, 0.03)); STEEL = mat('acero', (0.45, 0.46, 0.48), 0.3)
GLASS = mat('tarro', (0.85, 0.6, 0.2), 0.1); FLOOR = mat('suelo', (0.2, 0.2, 0.21))
WALL = mat('pared_azul', (0.12, 0.22, 0.35)); RELAY = mat('rele_negro', (0.03, 0.03, 0.035), 0.4)
WIN = mat('ventana', (0.75, 0.85, 1.0), emit=2.0); LINE = mat('eje', (1.0, 0.78, 0.24), emit=4.0)
CAMOK = mat('cam_ok', (0.43, 0.83, 0.54), emit=3.0); CAMBAD = mat('cam_mal', (1.0, 0.48, 0.42), emit=3.0)

def add(kind, loc, scale=(1, 1, 1), m=None, rot=(0, 0, 0), parent=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.scale = scale
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    if kind in ('uv_sphere', 'cylinder', 'cone'): bpy.ops.object.shade_smooth()
    return o

def yaw_hacia(src, dst):  # el frente de la figura es -Y local
    dx, dy = dst[0] - src[0], dst[1] - src[1]
    return math.atan2(dx, -dy)

def figura(nombre, x, y, yaw, altura, piel, ropa, rasgos, **kw):
    root = bpy.data.objects.new(nombre, None); sc.collection.objects.link(root)
    root.location = (x, y, 0); root.rotation_euler = (0, 0, yaw)
    add('cylinder', (0, 0, altura * 0.42), (0.2, 0.14, altura * 0.42), ropa, parent=root, vertices=24)
    cab = add('uv_sphere', (0, 0, altura * 0.92), (0.1, 0.11, 0.13), piel, parent=root, segments=24, ring_count=16)
    add('uv_sphere', (0, -0.1, altura * 0.92), (0.025, 0.03, 0.035), piel, parent=root)  # nariz: marca el frente
    rasgos(root, altura, **kw)
    return root, cab

# Mano derecha = -X local (la figura mira hacia -Y). En la sesión 9 el trapo estaba en +X: mano izquierda.
def rasgos_A(r, h, mano='derecha'):
    add('uv_sphere', (0, 0.04, h * 0.95), (0.13, 0.13, 0.12), HAIR, parent=r)
    add('torus', (0, 0.0, h * 0.99), (0.11, 0.12, 0.1), RED, parent=r, rot=(math.radians(70), 0, 0), major_radius=1, minor_radius=0.28)
    add('uv_sphere', (0, -0.02, h * 1.07), (0.04, 0.03, 0.03), RED, parent=r)
    sx = -0.22 if mano == 'derecha' else 0.22
    add('cube', (sx, -0.1, h * 0.5), (0.05, 0.03, 0.09), RED, parent=r)   # trapo rojo

def rasgos_B(r, h, tarro=True):
    add('cylinder', (0, 0.01, h * 1.0), (0.12, 0.13, 0.04), TWEED, parent=r, vertices=24)
    add('cube', (0, -0.13, h * 0.985), (0.09, 0.05, 0.008), TWEED, parent=r)
    add('cube', (0, -0.11, h * 0.875), (0.045, 0.012, 0.01), WHITE, parent=r)
    if tarro: add('cylinder', (-0.22, -0.14, h * 0.55), (0.045, 0.045, 0.065), GLASS, parent=r)

def camara(nombre, loc, target, lens):
    c = bpy.data.cameras.new(nombre); c.lens = lens
    o = bpy.data.objects.new(nombre, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

# ---------- motor: EEVEE si hay GPU/contexto, si no Cycles con pocas muestras ----------
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
MOTOR = sc.render.engine
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.025, 0.03, 1)

# ---------- decorado (mismo taller que en las sesiones 8 y 9, banco recolocado) ----------
add('plane', (0, 0, 0), (6, 6, 1), FLOOR)
add('cube', (0, 3.0, 1.5), (5, 0.05, 1.5), WALL)
add('cube', (-3.0, 0, 1.5), (0.05, 3, 1.5), WALL)
add('cube', (-2.94, 0.6, 1.7), (0.02, 1.0, 0.6), WIN)                   # ventana en la pared izquierda
BANCO_Z = 0.9
add('cube', (0.3, 0.35, 0.45), (0.8, 0.3, 0.45), STEEL)                  # banco de acero
add('cube', (1.9, 2.1, 0.6), (1.0, 0.5, 0.35), CLAY)                     # coche con capó abierto
add('cube', (1.9, 1.55, 0.95), (0.9, 0.02, 0.35), CLAY, rot=(math.radians(-25), 0, 0))
rele = add('cube', (0.55, 0.4, BANCO_Z + 0.04), (0.04, 0.03, 0.04), RELAY)

PA, PB = (1.45, 0.95), (-0.75, -0.25)
mid = ((PA[0] + PB[0]) / 2, (PA[1] + PB[1]) / 2, 1.45)

def escena_personajes(mano_A='derecha', tarro_en_mano=True):
    for o in [o for o in sc.objects if o.name.split('.')[0] in ('A', 'B') or (o.parent and o.parent.name.split('.')[0] in ('A', 'B'))]:
        bpy.data.objects.remove(o, do_unlink=True)
    A, cA = figura('A', *PA, yaw_hacia(PA, PB), 1.66, SKIN_A, NAVY, rasgos_A, mano=mano_A)
    B, cB = figura('B', *PB, yaw_hacia(PB, PA), 1.70, SKIN_B, CORD, rasgos_B, tarro=tarro_en_mano)
    return cA, cB

tarro_banco = add('cylinder', (0.25, 0.42, BANCO_Z + 0.065), (0.045, 0.045, 0.065), GLASS)

# ---------- luz: llave fría desde la ventana (izquierda del decorado), relleno cálido del fluorescente ----------
def luces(llave='ventana'):
    for o in [o for o in sc.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o, do_unlink=True)
    def L(kind, loc, energy, rgb, rot, size=1.5):
        l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = rgb
        if kind == 'AREA': l.size = size
        o = bpy.data.objects.new(l.name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if llave == 'ventana':
        L('AREA', (-2.7, 0.6, 1.8), 900, (0.75, 0.86, 1.0), (0, math.radians(-80), 0), 2.0)   # 6500 K aprox.
    else:  # fallo: la llave salta al otro lado y se vuelve cálida
        L('AREA', (2.9, -0.8, 1.8), 900, (1.0, 0.72, 0.45), (0, math.radians(80), math.radians(-20)), 2.0)
    L('AREA', (0.4, 0.6, 3.0), 120, (1.0, 0.93, 0.8), (0, 0, 0), 3.0)                         # fluorescente

# lado de la línea: z del producto vectorial (B->A) x (B->P)

# =====================================================================
# SESIÓN 11 · P3 animado: B dice «El tarro es prestado» y baja el tarro.
# Boca con visemas por sílaba (castellano, voz de 80 años, ritmo calmado)
# para medir en fotogramas dónde cae cada sonido y el corte en acción a 6,0 s.
# =====================================================================
FPS = 24; sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 8 * FPS          # P3 0–6 s + P4 6–8 s
def F(t): return 1 + round(t * FPS)

# Visemas: (tiempo s, apertura 0–1, redondeo 0–1, etiqueta)
VISEMAS = [
    (0.00, 0.05, 0.0, 'reposo'), (1.46, 0.05, 0.0, 'toma aire'),
    (1.50, 0.45, 0.0, 'e'), (1.62, 0.30, 0.0, 'l'), (1.72, 0.22, 0.0, 't'),
    (1.80, 0.90, 0.0, 'Á (tónica)'), (1.98, 0.35, 0.0, 'rr'), (2.08, 0.50, 0.7, 'o'),
    (2.18, 0.45, 0.0, 'e'), (2.28, 0.18, 0.0, 's'), (2.36, 0.00, 0.3, 'P · cierre'),
    (2.44, 0.30, 0.0, 'r'), (2.50, 0.45, 0.0, 'e'), (2.60, 0.18, 0.0, 's'), (2.68, 0.22, 0.0, 't'),
    (2.78, 1.00, 0.0, 'Á (tónica)'), (2.95, 0.28, 0.0, 'd suave'), (3.05, 0.50, 0.8, 'o'),
    (3.30, 0.05, 0.0, 'reposo'), (8.00, 0.05, 0.0, 'reposo'),
]
SILABAS = [('El', 1.50), ('ta', 1.72), ('rro‿es', 1.98), ('pres', 2.28), ('ta', 2.68), ('do', 2.95)]

cA, cB = escena_personajes('derecha', tarro_en_mano=False)
tarro_banco.hide_render = True; tarro_banco.hide_viewport = True
luces('ventana')
B = bpy.data.objects['B']; A = bpy.data.objects['A']
MOUTH = mat('boca', (0.06, 0.02, 0.02), 0.8)
boca = add('uv_sphere', (0, -0.088, 1.468), (0.034, 0.02, 0.016), MOUTH, parent=B, segments=16, ring_count=8)
for t, ap, rd, _ in VISEMAS:
    boca.scale = (0.036 * (1 - 0.35 * rd), 0.02, 0.004 + 0.024 * ap)
    boca.keyframe_insert('scale', frame=F(t))

# B da un paso de 0,45 m hacia el banco entre 3,0 y 5,0 s (después de la frase)
P0 = Vector((PB[0], PB[1], 0)); dirv = (Vector((PA[0], PA[1], 0)) - P0).normalized(); P1 = P0 + dirv * 0.45
B.location = P0; B.keyframe_insert('location', frame=F(0)); B.keyframe_insert('location', frame=F(3.0))
B.location = P1; B.keyframe_insert('location', frame=F(5.0))

def mano_mundo(pos):
    m = Matrix.Translation(pos) @ Matrix.Rotation(B.rotation_euler.z, 4, 'Z')
    return m @ Vector((-0.22, -0.14, 1.70 * 0.55))
tarro = add('cylinder', (0, 0, 0), (0.045, 0.045, 0.065), GLASS)
BANCO_PT = Vector((0.25, 0.42, BANCO_Z + 0.065))
claves = [(0.0, mano_mundo(P0)), (0.6, mano_mundo(P0)), (1.2, mano_mundo(P0) + Vector((0, 0, 0.24))),
          (2.36, mano_mundo(P0) + Vector((0, 0, 0.24))),           # empieza a bajar en «prestado»
          (5.0, mano_mundo(P1) + Vector((0, 0, 0.03))),
          (6.0, BANCO_PT + Vector((0, 0, 0.02))),                   # corte: 2 cm sobre el acero
          (6.083, BANCO_PT), (8.0, BANCO_PT)]                       # toca a los 2 fotogramas del corte
for t, p in claves:
    tarro.location = p; tarro.keyframe_insert('location', frame=F(t))

# mano de A con el relé nuevo, entra por la derecha en el inserto
manoA = add('cube', (1.2, 0.55, BANCO_Z + 0.05), (0.07, 0.04, 0.03), SKIN_A)
rele.location = (1.2, 0.55, BANCO_Z + 0.09)
for t, x in [(0, 1.2), (6.5, 1.2), (7.4, 0.62), (8.0, 0.62)]:
    manoA.location.x = x; rele.location.x = x
    manoA.keyframe_insert('location', frame=F(t)); rele.keyframe_insert('location', frame=F(t))
manoA.location.x = 0.75; manoA.keyframe_insert('location', frame=F(8.0))   # suelta y se retira un poco

# cámaras: P3 tres cuartos 85→100 mm con Track To a la cabeza; P4 inserto picado 50 mm
def track(cam, target):
    c = cam.constraints.new('TRACK_TO'); c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
mira = bpy.data.objects.new('mira_B', None); sc.collection.objects.link(mira); mira.parent = B; mira.location = (0, 0, 1.47)
p3 = camara('cam_P3', (1.55, 0.05, 1.6), (-0.75, -0.25, 1.5), 52); track(p3, mira)
p3.data.lens = 52; p3.data.keyframe_insert('lens', frame=F(0)); p3.data.lens = 58; p3.data.keyframe_insert('lens', frame=F(6.0))
p4 = camara('cam_P4', (0.85, -0.25, 1.55), (0.42, 0.45, BANCO_Z + 0.03), 40)
for fc in [a.fcurves for a in [] ]: pass
m1 = sc.timeline_markers.new('P3', frame=F(0)); m1.camera = p3
m2 = sc.timeline_markers.new('P4', frame=F(6.0)); m2.camera = p4
sc.camera = p3

modo = sys.argv[sys.argv.index('--modo') + 1] if '--modo' in sys.argv else 'anim'
def workbench():
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True
    sc.display.render_aa = 'FXAA'
STILLS = {'s11_F1_A_tonica_1': 1.80, 's11_F2_P_cierre': 2.36, 's11_F3_A_tonica_2': 2.78, 's11_F4_corte_P3': 5.958, 's11_F5_entra_P4': 6.0}
if modo in ('test', 'stills'):
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    for nombre, t in (STILLS.items() if modo == 'stills' else [('test', 2.78)]):
        sc.frame_set(F(t)); sc.render.filepath = os.path.join(OUT, nombre + '.png'); bpy.ops.render.render(write_still=True)
else:
    workbench()
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    sc.render.filepath = os.path.join(OUT, 'frames', 'f_')
    bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 's11_taller_dialogo.blend'))
json.dump({'fps': FPS, 'visemas': VISEMAS, 'silabas': SILABAS, 'motor': sc.render.engine},
          open(os.path.join(OUT, 's11_visemas.json'), 'w'), ensure_ascii=False, indent=1)
