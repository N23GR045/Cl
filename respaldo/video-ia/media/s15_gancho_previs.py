# Sesión 15 · Reel de 7 s en bucle con gancho en 1 s — previs «Otra vez»
# Reutiliza el decorado del candil (sesión 14) y cambia tiempo, cámaras y física. 24 fps, 168 fotogramas, 9:16.
# Uso: python3 s15_gancho_previs.py <salida> hoja|claves|anim|medir <gancho A|B|C> [f0 f1 | lista]
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(AQUI, 's14_candil_previs.py')).read().split('# ---------- tiempo ----------')[0]
exec(compile(src, 's14_base', 'exec'))
GANCHO = sys.argv[3]; N = 168; sc.frame_end = N - 1
P = [0, 36, 72, 108, 132, 168]           # cortes: 0 · 1,5 · 3,0 · 4,5 · 5,5 · 7,0 s
CLICK, OFF, NEXT = 36, 148, 157          # clic de encendido, clic de apagado, entra la tuerca siguiente
HITS = [2, 12, 18, 22]
REST = Vector((-1.15, -1.0, .055)); S = Vector((.30, -1.45, 0))
def smooth(a, b, f): x = min(max((f - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def ease(a, b, f, p=2.): return min(max((f - a) / (b - a), 0), 1) ** p
def lerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def nut_pose(f):
    """Una sola caída de 13 fotogramas que cruza la costura: 157..167 y sigue en 0..2."""
    t = f - NEXT if f >= NEXT else f + (N - NEXT)      # 11 en f=0, 13 en el impacto
    spin = lambda k: (k * .31, k * .22, k * .1)
    if t <= 13: return Vector((S.x, S.y, .055 + 2.9 * (1 - (t / 13) ** 2))), spin(t)
    for a, b, h, x0, x1 in ((2, 12, .42, 0, .10), (12, 18, .16, .10, .18), (18, 22, .05, .18, .23)):   # v2: bote más bajo, el texto ya no tapa la tuerca
        if f < b:
            u = (f - a) / (b - a); p = S.lerp(REST, x0 + (x1 - x0) * u); p.z = .075 + h * 4 * u * (1 - u); return p, spin(13 + (f - 2) * .9)
    u = min((f - 22) / 26, 1); p = S.lerp(REST, .23 + .77 * (1 - (1 - u) ** 1.6)); p.z = .13 * (1 - u) + .055 * u
    if u >= 1: return REST.copy(), (0, 0, .4)
    return p, (math.pi / 2, 0, -9 * u)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = .02; cam.data.dof.use_dof = True
def camera(f):
    s = next(i for i in range(5) if f < P[i + 1]); k = smooth(0, 1, (f - P[s]) / (P[s + 1] - P[s]))
    if s == 0:
        fo = nut_pose(f)[0]
        if GANCHO == 'A': return s, Vector((.1, -5.2, .75)), Vector((0, -.2, .78)), 70, fo, .8          # control: cámara de la sesión 14
        if GANCHO == 'B': return s, Vector((.52, -2.72, .26)), Vector((.17, -1.2, .50)), 50, fo, 1.1    # a ras de mesa, tuerca en primer término
        return s, Vector((.25, -1.75, 2.3)), Vector((.12, -1.25, 0)), 30, fo, 2.                         # cenital
    if s == 1: return s, lerp((.22, -4.6, 1.0), (.12, -4.2, 1.12), k), lerp((0, 0, .95), (0, 0, 1.15), k), 62, Vector((0, -R, .8)), .8
    if s == 2: return s, lerp((1.0, -7.2, 4.2), (.5, -7.2, 4.3), k), lerp((-.2, -.3, .85), (-.35, -.45, .75), k), 50, Vector((0, -R, 1)), 1.6
    if s == 3: return s, lerp((-1.95, -2.5, .40), (-1.85, -2.35, .39), k), Vector((-1.12, -.8, .30)), 58, REST, .6
    return s, Vector((0, -7.4, 1.25)), Vector((0, 0, 1.5)), 62, Vector((0, -R, .9)), 1.6
TL = area('luz_tuerca', (1.5, -3.0, 2.2), (.25, -1.45, .4), 0, (.78, .86, 1.), .5)   # v2: en la v1 la tuerca se perdía contra el cuerpo negro
gz = GLOW.node_tree.nodes['frente'].outputs[0]; gx = ETQ.node_tree.nodes['frente'].outputs[0]; gp = GLOW.node_tree.nodes['potencia'].outputs[0]
def apply(f):
    s, loc, tgt, mm, fo, st = camera(f)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y' if abs((tgt - loc).normalized().z) < .98 else 'X').to_euler(); cam.data.lens = mm
    cam.data.dof.focus_distance = (fo - loc).length; cam.data.dof.aperture_fstop = st
    p, r_ = nut_pose(f); nut.location = p; nut.rotation_euler = r_; nut.hide_render = s == 4 and f < NEXT
    TL.data.energy = 26 if (s == 0 or (s == 4 and f >= NEXT - 4)) else 0
    w.hide_render = not (s in (2, 3))
    FILL.data.energy = .3 if s == 2 else 45; WIN.data.energy = 3 if s == 2 else 95; CI.data.energy = 4 if s == 2 else 60; CD.data.energy = 7 if s == 2 else 45
    off = 1 - smooth(OFF, OFF + 5, f)
    gx.default_value = -.75 + 1.65 * smooth(CLICK + 1, CLICK + 16, f) * off
    up = ease(CLICK + 12, CLICK + 30, f, 1.5); gz.default_value = 1.15 + 1.25 * up * off
    dem = smooth(P[2] + 4, P[2] + 28, f) if s >= 2 else 0
    gp.default_value = (1.5 + .9 * dem) * off
    lamp.energy = ((5 if s < 2 else .15) * up + 40 * dem) * off
    if s == 0: lamp.energy = 0
    btn.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2 + .8 * up * off
    return s
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
r.use_persistent_data = True
def shot(f, name, wh, smp):
    apply(f); r.resolution_x, r.resolution_y = wh; sc.cycles.samples = smp; r.filepath = f'{OUT}/{name}.jpg'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
if MODE == 'uno':
    for a in sys.argv[4:]: shot(int(a.split(':')[0]), 's15_' + a.split(':')[1], (720, 1280), 28)
elif MODE == 'hoja':
    for f in map(int, sys.argv[4].split(',')): shot(f, f'h{GANCHO}{f:03d}', (288, 512), 12)
elif MODE == 'claves':
    for f, n in [(7, 'K1_gancho'), (54, 'K2_clic'), (102, 'K3_la_luz_llega'), (124, 'K4_aqui'), (144, 'K5_cierre'), (163, 'K6_otra'),
                 (36, 'INI_P2_apagado'), (72, 'INI_P3_banco_oscuro'), (0, 'INI_P1'), (70, 'FIN_P2_encendido'), (106, 'FIN_P3_hallada'), (167, 'FIN_P5_cae_otra')]: shot(f, 's15_' + n, (720, 1280), 28)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/s15_otra_vez.blend', compress=True)
elif MODE == 'medir':
    D = {}
    for g in 'ABC':
        GANCHO = g; L = []
        for f in range(24):
            apply(f); r.resolution_x, r.resolution_y = 360, 640; bpy.context.view_layer.update(); M = nut.matrix_world
            c = [world_to_camera_view(sc, cam, M @ v.co) for v in nut.data.vertices]
            xs = [min(max(q.x, 0), 1) for q in c]; ys = [min(max(q.y, 0), 1) for q in c]
            L.append([round((max(xs) - min(xs)) * 360, 1), round((max(ys) - min(ys)) * 640, 1)])
        D[g] = L
    json.dump(D, open(f'{OUT}/s15_tuerca_px.json', 'w'))
else:
    for f in range(int(sys.argv[4]), int(sys.argv[5])): shot(f, f'{GANCHO}{f:03d}', (360, 640), 12)
