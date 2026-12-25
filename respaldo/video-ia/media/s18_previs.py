# Previs/animatic de «Cuatro humos» · sesión 18 · Blender 5.3 por bpy
# Uso: python3 s18_previs.py SALIDA claves | prueba F1,F2 | anim INICIO FIN
import bpy, math, random, sys, os
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s18_partitura import *

OUT = sys.argv[1]; MODE = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, TOTAL - 1
random.seed(18)

def mat(n, col=(.1,.1,.1), rough=.5, metal=0., emis=None, es=0., alpha=1.):
    m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = es
    return m

def caja(n, loc, dim, m, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = n
    o.scale = (dim[0]/2, dim[1]/2, dim[2]/2); o.data.materials.append(m); return o

def cil(n, loc, r, h, m, rot=(0,0,0), v=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = n; o.data.materials.append(m)
    bpy.ops.object.shade_smooth() if v > 8 else None; return o

def esfera(n, loc, r, m, esc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.object; o.name = n; o.scale = esc; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def bevel(o, w=.012):
    md = o.modifiers.new('bisel', 'BEVEL'); md.width = w; md.segments = 3

# ---------- Mundo: amanecer frío en una calle ----------
w = bpy.data.worlds.new('amanecer'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.11, .15, .25, 1); bg.inputs['Strength'].default_value = 1.1

asfalto = mat('asfalto', (.045,.047,.052), .78)
acera = mat('acera', (.16,.16,.17), .9)
pared = mat('pared', (.10,.11,.13), .85)
carro = mat('carroceria', (.2,.27,.33), .3, .5)     # azul petróleo metalizado
negro = mat('plastico', (.02,.02,.025), .6)
cromo = mat('cromo', (.8,.8,.82), .18, 1.)
hollin = mat('hollin', (.01,.01,.01), .9)
piloto = mat('piloto', (.5,.02,.02), .3, emis=(1,.05,.03), es=4.)
matricula = mat('matricula', (.75,.75,.72), .5)      # en blanco: sin letras
goma = mat('goma', (.015,.015,.015), .85)
farola = mat('farola', (1,.8,.5), .5, emis=(1,.72,.42), es=18.)
ventana = mat('ventana', (.2,.15,.1), .4, emis=(1,.6,.3), es=2.5)

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 6, 0)); suelo = bpy.context.object; suelo.data.materials.append(asfalto)
caja('acera', (2.6, 6, .07), (2.2, 60, .14), acera)
for i, (x, y, h) in enumerate([(4.5, 9, 6), (-5.5, 12, 8), (6, 16, 9), (-3, 20, 7), (1, 26, 11)]):
    caja(f'edificio{i}', (x, y, h/2), (4, 4, h), pared)
    for k in range(3):
        if random.random() < .5: caja(f'luz{i}_{k}', (x + random.uniform(-1.2, 1.2), y - 2.01, random.uniform(1.5, h - 1)), (.5, .02, .7), ventana)
cil('farola_poste', (2.1, 3.5, 1.6), .05, 3.2, negro, v=12)
esfera('farola_luz', (2.1, 3.5, 3.25), .14, farola)

# ---------- Coche (trasera) ----------
caja('carro', (0, 1.6, .85), (1.8, 3.2, 1.0), carro); bevel(bpy.data.objects['carro'], .08)
caja('techo', (0, 1.9, 1.55), (1.5, 1.9, .5), carro); bevel(bpy.data.objects['techo'], .1)
caja('luneta', (0, .98, 1.55), (1.3, .02, .42), mat('cristal', (.02,.03,.04), .08, .2), rot=(math.radians(-22), 0, 0))
caja('paragolpes', (0, -.03, .42), (1.86, .2, .3), negro); bevel(bpy.data.objects['paragolpes'], .05)
caja('matricula', (0, -.135, .62), (.52, .015, .12), matricula)
for s in (-1, 1):
    caja(f'piloto{s}', (s*.72, -.005, 1.0), (.3, .03, .14), piloto)
    cil(f'rueda{s}', (s*.82, .55, .31), .31, .22, goma, rot=(0, math.radians(90), 0))
# Escape: tubo cromado que asoma bajo el paragolpes, boca tiznada
TUBO = V((-.55, -.16, .27))
cil('escape', (-.55, .12, .27), .048, .56, cromo, rot=(math.radians(90), 0, 0))
cil('boca', (TUBO.x, TUBO.y + .002, TUBO.z), .041, .01, hollin, rot=(math.radians(90), 0, 0))

# ---------- Tuerca, el presentador (biblia de la maratón del 10-12) ----------
amar = mat('cincado', (1., .62, .1), .28, .9)          # ≈ #FFC83D
blanco = mat('ojo', (.95,.95,.95), .3); pupila = mat('pupila', (.01,.01,.01), .2)
trapo = mat('trapo', (.7,.04,.03), .9); acero = mat('acero', (.12,.12,.13), .4, .8)
bpy.ops.object.empty_add(location=(-.12, -.52, 0)); tu = bpy.context.object; tu.name = 'Tuerca'
cuerpo = cil('t_cuerpo', (0, 0, .17), .125, .11, amar, v=6); cuerpo.rotation_euler = (math.radians(90), 0, 0); bevel(cuerpo, .01)
# prisma tumbado: caras planas al frente; agujero roscado = cilindro oscuro hacia la cámara
agujero = cil('t_agujero', (0, -.056, .15), .04, .006, acero, rot=(math.radians(90), 0, 0))
ojos = []
for s in (-1, 1):
    o = esfera(f't_ojo{s}', (s*.045, -.062, .222), .028, blanco, (1, .55, 1)); ojos.append(o)
    p = esfera(f't_pupila{s}', (s*.045, -.077, .219), .012, pupila, (1, .5, 1)); p.parent = o; p.matrix_parent_inverse = o.matrix_world.inverted()
tr = caja('t_trapo', (-.118, 0, .2), (.03, .07, .05), trapo, rot=(0, math.radians(25), 0))   # su lado derecho = izquierda de pantalla
patas = []
for s in (-1, 1):
    patas.append(cil(f't_pata{s}', (s*.045, 0, .06), .012, .07, acero, v=12))
    patas.append(cil(f't_pie{s}', (s*.045, -.01, .022), .028, .008, acero, v=16))
for p in [cuerpo, agujero, tr] + ojos + patas: p.parent = tu
# pivote en los pies para aplastar contra el suelo

def kf(o, path, f, val):
    setattr(o, path, val); o.keyframe_insert(path, frame=f)
# Entrada: caída, aplastamiento con volumen, rebote, tambaleo amortiguado (firma de entrada)
for f, z, esc in [(32, 1.3, (1,1,1)), (41, .0, (1,1,1)), (43, 0, (1.22,1.22,.7)), (46, 0, (.9,.9,1.2)), (52, .13, (1,1,1)), (57, 0, (1.08,1.08,.88)), (60, 0, (1,1,1))]:
    kf(tu, 'location', f, V((-.12, -.52, z))); kf(tu, 'scale', f, V(esc))
for f, a in [(60, 14), (66, -7), (72, 3.5), (78, -1.5), (84, 0)]:
    kf(tu, 'rotation_euler', f, V((0, math.radians(a), 0)))
# Mirada: hacia el escape durante cada humo, a cámara en las pausas
for f, yaw in [(84, 0), (104, 14), (200, 14), (206, 0), (216, 14), (318, 14), (324, 0), (328, 14), (430, 14), (436, 0), (440, 14), (540, 14), (548, 0)]:
    kf(tu, 'rotation_euler', f, V((0, 0, math.radians(yaw))))
# Parpadeos y toses (ojos cerrados = escala z mínima)
cerr = [88, 236, 262, 290, 470, 500, 560, 620]
for o in ojos:
    o.keyframe_insert('scale', frame=0)
    for f in cerr:
        for df, z in [(-2, 1), (0, .08), (3 if f not in (236, 262, 290) else 8, .08), (5 if f not in (236, 262, 290) else 10, 1)]:
            o.scale = (1, .55, z); o.keyframe_insert('scale', frame=f + df)

# ---------- Humo: soplos con vida propia ----------
sc.cycles.transparent_max_bounces = 24
n = 0
for i0, i1, tipo in HUMO:
    col, amax, tam, vida, cada = TIPOS[tipo]
    for b in range(i0, i1, cada):
        n += 1
        m = mat(f'humo{n}', col, 1., alpha=0.)
        if tipo == 'negro': m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02,.02,.02,1)
        o = esfera(f'soplo{n}', TUBO, 1, m)
        bs = o.modifiers.new('ruido', 'DISPLACE'); tx = bpy.data.textures.new(f'nube{n}', 'CLOUDS'); tx.noise_scale = .6; bs.texture = tx; bs.strength = .35
        viento = V((.16 + random.uniform(-.07, .07), -.30 + random.uniform(-.1, .1), .26 + random.uniform(-.05, .08)))
        if tipo == 'espeso': viento *= .55      # el espeso se queda y se acumula
        L = vida; bsdf = m.node_tree.nodes['Principled BSDF'].inputs['Alpha']
        for df, a, s in [(-1, 0, .001), (0, 0, .05), (3, amax, .15), (int(L*.5), amax*(.8 if tipo=='espeso' else .55), tam*.7), (L, 0, tam), (L+1, 0, .001)]:
            f = b + df; t = max(df, 0) / FPS
            o.location = TUBO + viento * t * (2.6 if df > 3 else 1.6) + V((0, 0, .5*t*t)); o.keyframe_insert('location', frame=f)
            o.scale = (s, s, s*.85); o.keyframe_insert('scale', frame=f)
            bsdf.default_value = a; bsdf.keyframe_insert('default_value', frame=f)
print('soplos', n)

# ---------- Luces ----------
bpy.ops.object.light_add(type='SUN', location=(-4, 6, 6), rotation=(math.radians(55), 0, math.radians(-150)))
sol = bpy.context.object; sol.data.energy = 2.2; sol.data.color = (.62, .74, 1.)          # amanecer azul, de contra
bpy.ops.object.light_add(type='AREA', location=(1.4, -1.6, 1.4)); rel = bpy.context.object
rel.data.energy = 45; rel.data.size = 1.6; rel.data.color = (1., .86, .7)
rel.rotation_euler = (V((-.4, -.3, .3)) - rel.location).to_track_quat('-Z', 'Y').to_euler()      # relleno cálido que modela humo y Tuerca
bpy.ops.object.light_add(type='POINT', location=(-.9, -1.0, .35)); bajo = bpy.context.object
bajo.data.energy = 10; bajo.data.color = (.7, .8, 1.)   # recorte frío bajo, separa el humo del asfalto

# ---------- Cámaras ----------
def cam(nombre, loc, mira, mm):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.name = 'cam_' + nombre; c.data.lens = mm
    c.data.clip_end = 300; c.rotation_euler = (V(mira) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return c
macro = cam('macro', (-.36, -.8, .34), (-.55, -.16, .28), 50)
media = cam('media', (.5, -2.85, .78), (-.3, -.1, .58), 30)
# P4: empuje lento hacia el humo espeso (la preocupación), P8: se aleja
for f, loc in [(208, (.5, -2.85, .78)), (320, (.3, -2.25, .68)), (321, (.5, -2.85, .78))]:
    media.location = loc; media.keyframe_insert('location', frame=f)
for f, loc in [(576, (.5, -2.85, .78)), (655, (.75, -3.5, .92))]:
    media.location = loc; media.keyframe_insert('location', frame=f)
for nm, f in [('macro', 0), ('media', 32)]:
    mk = sc.timeline_markers.new(nm, frame=f); mk.camera = bpy.data.objects['cam_' + nm]
sc.camera = macro
# interpolación constante en los cortes de cámara (sin deslizamientos entre planos)
for ob in [media]:
    for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, 'fcurves') else []:
        for k in fc.keyframe_points:
            if int(k.co.x) in (320, 321): k.interpolation = 'CONSTANT'

# ---------- Render ----------
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.sample_clamp_indirect = 3; r.use_motion_blur = True; r.motion_blur_shutter = .5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.use_persistent_data = True
CLAVES = [(14,'K01_gancho'),(44,'K02_cae'),(150,'K03_fino'),(290,'K04_espeso'),(380,'K05_azul'),(495,'K06_negro'),(560,'K07_pausa'),(640,'K08_cierre')]
def toma(f, nm, wh, smp):
    sc.frame_set(f); r.resolution_x, r.resolution_y = wh; sc.cycles.samples = smp
    r.filepath = f'{OUT}/{nm}.jpg'; bpy.ops.render.render(write_still=True)
if MODE == 'claves':
    for f, nm in CLAVES: toma(f, 's18_' + nm, (720, 1280), 24)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/s18_cuatro_humos.blend', compress=True)
elif MODE == 'prueba':
    for f in map(int, sys.argv[3].split(',')): toma(f, f'p{f:03d}', (270, 480), 6)
elif MODE == 'anim':
    for f in range(int(sys.argv[3]), int(sys.argv[4])):
        if not os.path.exists(f'{OUT}/a{f:03d}.jpg'): toma(f, f'a{f:03d}', (360, 640), 8)
elif MODE == 'anim2':      # animatic «a doses» (12 imágenes/s), ligero para la CPU del entorno
    sc.cycles.transparent_max_bounces = 8; r.use_persistent_data = True; r.use_motion_blur = False
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05
    for f in range(int(sys.argv[3]), int(sys.argv[4]), 2):
        if not os.path.exists(f'{OUT}/a{f:03d}.jpg'):
            import time; t0 = time.time(); toma(f, f'a{f:03d}', (270, 480), 4); print('T', f, round(time.time() - t0, 1), flush=True)
elif MODE == 'resto':
    for f, nm in CLAVES[5:]: toma(f, 's18_' + nm, (720, 1280), 16)
