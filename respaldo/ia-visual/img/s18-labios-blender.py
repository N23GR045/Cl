# IA Visual · Sesión 18 — Diálogo, audio y labios: primer plano de Vera hablando.
# Blender 5.x por bpy, Cycles CPU, 24 fps, 4,5 s. Maqueta original, sin personas reales.
# Uso: python3 s18-labios-blender.py OUTDIR MODO [FRAME]
#   MODO: bien    -> boca según el guion fonético, 1 fotograma por delante del sonido
#         muneco  -> boca que solo sigue el volumen (no cierra en m, no redondea la o)
#         rapido  -> guion a 7 sílabas/s
import bpy, math, sys, os, json, wave
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT, MODO = args[0], args[1]
SOLO = int(args[2]) if len(args) > 2 else None
FPS, N = 24, 108
os.makedirs(f'{OUT}/fr-{MODO}', exist_ok=True)

# ---------- curva de boca ----------
def curva_guion(js, adelanto=1.0 / FPS):
    d = json.load(open(js)); f = d['fonemas']
    t = np.arange(N) / FPS + adelanto           # la boca llega un fotograma antes que el sonido
    ab = np.zeros(N); an = np.ones(N)
    for i, ti in enumerate(t):
        for p in f:
            if p['t0'] <= ti < p['t1']:
                ab[i], an[i] = p['abre'], p['ancho']; break
    # suavizado corto (coarticulación) que NO borra los cierres de m: mínimo local respetado
    k = np.array([.25, .5, .25]); ab2 = np.convolve(ab, k, 'same'); an = np.convolve(an, k, 'same')
    cierre = ab == 0
    ab2[cierre] = 0
    return ab2, an

def curva_volumen(wav):
    w = wave.open(wav); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; sr = w.getframerate()
    hop = sr // FPS; r = np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop] ** 2)) for i in range(N)])
    r = r / r.max(); hablando = r > .08
    ab = np.where(hablando, .3 + .6 * r, 0)    # siempre algo abierta mientras suena: nunca junta los labios
    return np.convolve(ab, [.3, .4, .3], 'same'), np.ones(N)

if MODO == 'bien':   AB, AN = curva_guion(f'{OUT}/s18-guion-bien.json')
elif MODO == 'rapido': AB, AN = curva_guion(f'{OUT}/s18-guion-rapido.json')
else:                AB, AN = curva_volumen(f'{OUT}/s18-voz-bien.wav')
json.dump({'abre': [round(float(a), 3) for a in AB], 'ancho': [round(float(a), 3) for a in AN]},
          open(f'{OUT}/s18-boca-{MODO}.json', 'w'))

# ---------- escena ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 14; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.fps = FPS
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)
def mat(name, hx, rough=.6, sheen=0., emit=0., sss=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; c = srgb(hx)
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.01, .004, .002)
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    return m
M = dict(piel=mat('piel', '#C8916E', .5, sss=.15), pelo=mat('pelo', '#7A3B1E', .45, .3),
         chaq=mat('chaqueta', '#D99A12', .8, .3), sud=mat('sudadera', '#34363A', .85, .5),
         ojo=mat('ojo', '#1E1410', .15), boca=mat('boca', '#3A0E0C', .7),
         labio=mat('labio', '#A9584A', .42, sss=.2), diente=mat('diente', '#E8E2D6', .3),
         fondo=mat('fondo', '#0E1216', .9), farola=mat('farola', '#7FB4C9', emit=40),
         faro=mat('faro', '#FFC27A', emit=40))

def sph(loc, r, m, scale=(1, 1, 1), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.scale = scale; o.data.materials.append(M[m])
    for p in o.data.polygons: p.use_smooth = True
    return o

# Cabeza y cuerpo (proporciones de la hoja de personaje de la sesión 10)
CAB = bpy.data.objects.new('cabeza', None); sc.collection.objects.link(CAB); CAB.location = (0, -.01, 1.47)
def hijo(o): o.parent = CAB; o.location = Vector(o.location) - Vector((0, -.01, 1.47)); return o
hijo(sph((0, -.01, 1.56), .1, 'piel', (.88, .95, 1.12), 64))
hijo(sph((0, -.098, 1.548), .016, 'piel', (1, 1, 1.3)))                     # nariz
for s in (-1, 1): hijo(sph((.094 * s, 0, 1.56), .02, 'piel', (.5, 1, 1.3)))   # orejas
OJOS = [hijo(sph((.035 * s, -.088, 1.582), .011, 'ojo')) for s in (-1, 1)]
CEJAS = [hijo(sph((.036 * s, -.09, 1.606), .016, 'pelo', (1.3, .35, .28))) for s in (-1, 1)]
hijo(sph((.012, .005, 1.605), .104, 'pelo', (.9, 1.0, .82), 64))
hijo(sph((.035, -.06, 1.645), .06, 'pelo', (1.3, .8, .5)))
hijo(sph((-.07, .01, 1.58), .07, 'sud', (.35, .9, .65)))
# Boca: labios, interior, dientes y mentón
MZ, MY = 1.506, -.0915
INT = hijo(sph((0, MY - .002, MZ), .02, 'boca', (1.2, .25, .1)))
DIE = hijo(sph((0, MY - .0035, MZ + .004), .02, 'diente', (.9, .2, .12)))
LAB_S = hijo(sph((0, MY - .004, MZ + .004), .02, 'labio', (1.35, .32, .26)))
LAB_I = hijo(sph((0, MY - .004, MZ - .004), .02, 'labio', (1.25, .36, .32)))
# Cuello, sudadera, chaqueta
bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=.12, location=(0, 0, 1.42)); bpy.context.object.data.materials.append(M['piel'])
sph((0, .0, 1.3), .2, 'chaq', (1.25, .7, .55))
sph((0, -.03, 1.39), .085, 'sud', (1.1, .9, .45))
# Fondo de calle de noche: pared lejana y luces desenfocadas
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 3.5, 1.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(M['fondo'])
for x, z, m, r in [(-.75, 1.85, 'farola', .06), (-.3, 1.2, 'faro', .05), (.85, 1.6, 'farola', .045), (.5, 2.05, 'farola', .035), (1.15, 1.15, 'faro', .04)]:
    sph((x, 3.3, z), r, m, seg=16)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#1A2430'), 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .25

def area(name, loc, size, energy, hx, mira=(0, -.03, 1.53)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = energy; d.color = srgb(hx)
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    t = bpy.data.objects.new(name + '_t', None); sc.collection.objects.link(t); t.location = mira
    c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
# Llave cálida de faros desde la derecha de cuadro, contra fría detrás a la izquierda, relleno mínimo
area('faros', (1.1, -1.0, 1.6), .5, 38, '#FFC27A')
area('contra', (-.9, .9, 1.9), .4, 45, '#7FB4C9')
area('relleno', (-.6, -1.2, 1.4), 1.2, 4, '#9AB0C0')

cd = bpy.data.cameras.new('cam'); cd.lens = 58; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (.17, -.92, 1.58)
foco = Vector((0, -.03, 1.525))
tg = bpy.data.objects.new('foco', None); sc.collection.objects.link(tg); tg.location = foco
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cd.dof.focus_distance = (foco - cam.location).length - .06

# ---------- animación por fotograma ----------
def pose(i):
    t = i / FPS; a = float(AB[i]); an = float(AN[i])
    gap = .0003 + a * .019                       # separación de labios
    LAB_S.location.z = MZ + .0045 + gap * .35 - 1.47
    LAB_I.location.z = MZ - .0045 - gap * .65 - 1.47   # la mandíbula baja más que el labio de arriba
    for o, sx in ((LAB_S, 1.35), (LAB_I, 1.25)): o.scale.x = sx * an
    INT.scale = (1.1 * an, .25, max(gap * 1.15 / .02 * .5, .02))
    INT.location.z = (LAB_S.location.z + LAB_I.location.z) / 2
    DIE.scale = (.8 * an, .2, .09 if a > .4 else .001)
    DIE.location.z = LAB_S.location.z - .0045
    # parpadeo a 0,30 s y a 2,9 s; la cabeza se inclina hacia la cámara antes de hablar
    parp = any(abs(t - tb) < .06 for tb in (.30, 2.95))
    for o in OJOS: o.scale.z = .15 if parp else 1
    ini = min(max((t - .15) / .45, 0), 1); ini = ini * ini * (3 - 2 * ini)
    asiente = math.exp(-((t - 3.35) / .12) ** 2) * 4 if MODO != 'rapido' else math.exp(-((t - 3.0) / .12) ** 2) * 4
    CAB.rotation_euler = (math.radians(-2 + 3 * ini + asiente), 0, math.radians(-6 * ini))
    for o in CEJAS: o.location.z = 1.606 - 1.47 + (.003 if 1.0 < t < 2.0 else 0)

rango = [SOLO] if SOLO is not None else range(N)
for i in rango:
    pose(i)
    sc.render.filepath = f'{OUT}/fr-{MODO}/{i:04d}.png'
    bpy.ops.render.render(write_still=True)
print('OK', MODO)
