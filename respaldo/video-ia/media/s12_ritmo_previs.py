# Laboratorio de Vídeo IA · Sesión 12 — Sonido, música y ritmo de montaje
# Animatic v2 de «La factura · Escena 2»: 15 s = 16 tiempos a 64 BPM (4 compases).
# Cortes en medio compás (45 fotogramas a 24 fps). La gotera del taller cae en cada tiempo
# y es el metrónomo diegético. P3 cortado a 3,75 s y corte en acción con el tarro en el aire.
# Uso: python3 s12_ritmo_previs.py <carpeta_salida> [--modo anim|stills]
# Necesita el módulo bpy (pip install bpy). Reutiliza el decorado de las sesiones 10 y 11.
import bpy, math, sys, os, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 's12_base_escena.py')).read())

# =====================================================================
FPS = 24; sc.render.fps = FPS
BPM = 64; TIEMPO = 60 / BPM                       # 0,9375 s = 22,5 fotogramas
DUR = 16 * TIEMPO                                  # 15,0 s
sc.frame_start, sc.frame_end = 1, round(DUR * FPS)
def F(t): return 1 + round(t * FPS)

# Montaje (segundos de la línea de tiempo final), todos los cortes en tiempos pares
CORTES = [('P1', 0.0, 6 * TIEMPO), ('P2', 6 * TIEMPO, 8 * TIEMPO),
          ('P3', 8 * TIEMPO, 12 * TIEMPO), ('P4', 12 * TIEMPO, DUR)]
OFF = 5.5                                          # la frase de B empieza a 7,0 s (J-cut de 0,5 s sobre P2)

VIS11 = [(0.00, 0.05, 0.0, 'reposo'), (1.46, 0.05, 0.0, 'toma aire'),
    (1.50, 0.45, 0.0, 'e'), (1.62, 0.30, 0.0, 'l'), (1.72, 0.22, 0.0, 't'),
    (1.80, 0.90, 0.0, 'Á (tónica)'), (1.98, 0.35, 0.0, 'rr'), (2.08, 0.50, 0.7, 'o'),
    (2.18, 0.45, 0.0, 'e'), (2.28, 0.18, 0.0, 's'), (2.36, 0.00, 0.3, 'P · cierre'),
    (2.44, 0.30, 0.0, 'r'), (2.50, 0.45, 0.0, 'e'), (2.60, 0.18, 0.0, 's'), (2.68, 0.22, 0.0, 't'),
    (2.78, 1.00, 0.0, 'Á (tónica)'), (2.95, 0.28, 0.0, 'd suave'), (3.05, 0.50, 0.8, 'o'),
    (3.30, 0.05, 0.0, 'reposo')]
VISEMAS = [(0.0, 0.05, 0.0, 'reposo')] + [(t + OFF, a, r, e) for t, a, r, e in VIS11[1:]] + [(DUR, 0.05, 0.0, 'reposo')]

cA, cB = escena_personajes('derecha', tarro_en_mano=False)
tarro_banco.hide_render = True; tarro_banco.hide_viewport = True
luces('ventana')
B = bpy.data.objects['B']; A = bpy.data.objects['A']
MOUTH = mat('boca', (0.06, 0.02, 0.02), 0.8)
boca = add('uv_sphere', (0, -0.088, 1.468), (0.034, 0.02, 0.016), MOUTH, parent=B, segments=16, ring_count=8)
for t, ap, rd, _ in VISEMAS:
    boca.scale = (0.036 * (1 - 0.35 * rd), 0.02, 0.004 + 0.024 * ap)
    boca.keyframe_insert('scale', frame=F(t))

# B da un paso hacia el banco después de la frase (8,9–10,6 s)
P0 = Vector((PB[0], PB[1], 0)); dirv = (Vector((PA[0], PA[1], 0)) - P0).normalized(); P1v = P0 + dirv * 0.45
B.location = P0; B.keyframe_insert('location', frame=F(0)); B.keyframe_insert('location', frame=F(8.9))
B.location = P1v; B.keyframe_insert('location', frame=F(10.6))

def mano_mundo(pos):
    m = Matrix.Translation(pos) @ Matrix.Rotation(B.rotation_euler.z, 4, 'Z')
    return m @ Vector((-0.22, -0.14, 1.70 * 0.55))
tarro = add('cylinder', (0, 0, 0), (0.045, 0.045, 0.065), GLASS)
BANCO_PT = Vector((0.25, 0.42, BANCO_Z + 0.065))
T_TOCA = 12 * TIEMPO + 0.333                       # el vidrio toca el acero 8 fotogramas después del corte
claves = [(0.0, mano_mundo(P0)), (4.4, mano_mundo(P0)),
          (5.0, mano_mundo(P0) + Vector((0, 0, 0.24))),        # lo levanta en el general: la pregunta muda
          (OFF + 2.36, mano_mundo(P0) + Vector((0, 0, 0.24))), # empieza a bajar en «prestado»
          (10.6, mano_mundo(P1v) + Vector((0, 0, 0.03))),
          (12 * TIEMPO, BANCO_PT + Vector((0, 0, 0.05))),      # corte P3→P4: 5 cm sobre el acero, en el aire
          (T_TOCA, BANCO_PT), (DUR, BANCO_PT)]
for t, p in claves:
    tarro.location = p; tarro.keyframe_insert('location', frame=F(t))

# Mano de A con el relé: entra en el inserto mientras se oye su réplica en off
manoA = add('cube', (1.2, 0.55, BANCO_Z + 0.05), (0.07, 0.04, 0.03), SKIN_A)
rele.location = (1.2, 0.55, BANCO_Z + 0.09)
for t, x in [(0, 1.2), (12.4, 1.2), (13.3, 0.62), (DUR, 0.62)]:
    manoA.location.x = x; rele.location.x = x
    manoA.keyframe_insert('location', frame=F(t)); rele.keyframe_insert('location', frame=F(t))

# Gotera: cubo junto al coche y una gota que cae en cada tiempo (el motivo visual del sonido)
CUBO = mat('cubo_zinc', (0.5, 0.52, 0.55), 0.35)
cubo = add('cylinder', (1.05, 1.55, 0.16), (0.16, 0.16, 0.16), CUBO, vertices=32)
AGUA = mat('gota', (0.7, 0.85, 1.0), 0.05, emit=1.5)
gota = add('uv_sphere', (1.05, 1.55, 2.6), (0.018, 0.018, 0.028), AGUA, segments=12, ring_count=8)
CAIDA = 0.55                                       # 2,3 m de caída libre ≈ 0,55 s
for k in range(17):
    t = k * TIEMPO
    for tt, z in [(t - CAIDA, 2.6), (t - 0.001, 0.33)]:
        if tt < 0: continue
        gota.location.z = z; gota.keyframe_insert('location', index=2, frame=F(tt))
    gota.location.z = 2.6; gota.keyframe_insert('location', index=2, frame=F(t) + 1)
for fc in gota.animation_data.action.fcurves if hasattr(gota.animation_data.action, 'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation = 'QUAD'; kp.easing = 'EASE_IN'

# Cámaras: P1 general con empuje lento; P2 medio de A; P3 tres cuartos de B 52→58 mm; P4 inserto
def track(cam, target):
    c = cam.constraints.new('TRACK_TO'); c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
p1 = camara('cam_P1', (2.6, -2.2, 1.6), (0.2, 0.4, 1.1), 28)
p1.keyframe_insert('location', frame=F(0)); p1.location = (2.25, -1.85, 1.58); p1.keyframe_insert('location', frame=F(6 * TIEMPO))
p2 = camara('cam_P2', (-0.2, -1.2, 1.55), (1.45, 0.95, 1.4), 50)
mira = bpy.data.objects.new('mira_B', None); sc.collection.objects.link(mira); mira.parent = B; mira.location = (0, 0, 1.47)
p3 = camara('cam_P3', (1.55, 0.05, 1.6), (-0.75, -0.25, 1.5), 52); track(p3, mira)
p3.data.keyframe_insert('lens', frame=F(8 * TIEMPO)); p3.data.lens = 58; p3.data.keyframe_insert('lens', frame=F(12 * TIEMPO))
p4 = camara('cam_P4', (0.85, -0.25, 1.55), (0.42, 0.45, BANCO_Z + 0.03), 40)
CAMS = {'P1': p1, 'P2': p2, 'P3': p3, 'P4': p4}
for pid, t0, t1 in CORTES:
    m = sc.timeline_markers.new(pid, frame=F(t0)); m.camera = CAMS[pid]
sc.camera = p1

# Comprobación: ¿se ve la gota en el general? (x, y en 0–1 dentro del cuadro)
bpy.context.view_layer.update()
v = world_to_camera_view(sc, p1, Vector((1.05, 1.55, 0.6)))
print('cubo en P1:', round(v.x, 2), round(v.y, 2), 'dentro' if 0 < v.x < 1 and 0 < v.y < 1 else 'FUERA')

modo = sys.argv[sys.argv.index('--modo') + 1] if '--modo' in sys.argv else 'anim'
def workbench():
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True
    sc.display.render_aa = 'FXAA'
STILLS = {'s12_K1_general_gota': 4.9, 's12_K2_jcut_A_escucha': 7.2, 's12_K3_P_prestado': OFF + 2.36,
          's12_K4_corte_en_el_aire': 12 * TIEMPO, 's12_K5_toca_acero': T_TOCA}
if modo == 'stills':
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    for nombre, t in STILLS.items():
        sc.frame_set(F(t))
        for pid, t0, t1 in CORTES:
            if t0 <= t < t1 or (pid == 'P4' and t >= t0): sc.camera = CAMS[pid]
        sc.render.filepath = os.path.join(OUT, nombre + '.png')
        try:
            bpy.ops.render.render(write_still=True)
        except Exception as e:
            print('EEVEE falla, paso a Cycles:', e)
            sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
            bpy.ops.render.render(write_still=True)
else:
    workbench()
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    sc.render.filepath = os.path.join(OUT, 'frames', 'f_')
    bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 's12_taller_ritmo.blend'))
json.dump({'fps': FPS, 'bpm': BPM, 'tiempo_s': TIEMPO, 'duracion_s': DUR, 'offset_frase': OFF,
           'cortes': CORTES, 'toca_acero_s': T_TOCA, 'visemas': VISEMAS, 'motor': sc.render.engine},
          open(os.path.join(OUT, 's12_montaje.json'), 'w'), ensure_ascii=False, indent=1)
