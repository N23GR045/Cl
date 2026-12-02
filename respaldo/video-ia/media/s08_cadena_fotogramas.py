# Cadena de fotogramas clave «La factura» — Laboratorio de Vídeo IA, sesión 8 (imagen a vídeo)
# 4 fotogramas clave (K1–K4) que encadenan 3 clips: el último fotograma de cada clip es el primero del siguiente.
# Modo 'claves': render en Cycles (pocas muestras) de K1–K4 + un par malo (K1 -> macro) para enseñar el morphing.
# Modo 'animatic': Workbench con la cámara interpolada entre claves (6 + 8 + 6 s).
# Uso: python3 s08_cadena_fotogramas.py <carpeta_salida/> <claves|animatic>
import bpy, math, sys
from mathutils import Vector
OUT, MODE = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
FPS = 24; sc.render.fps = FPS

def mat(name, rgb, rough=.6, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*rgb, 1)  # color que usa Workbench en el animatic
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 2.0
    return m
M = dict(suelo=mat('hormigon', (.32, .30, .27), .9), pared=mat('azul', (.10, .20, .38), .85),
         acero=mat('acero', (.55, .56, .58), .35, 1.0), coche=mat('coche', (.55, .08, .06), .3),
         persiana=mat('persiana', (.45, .45, .42), .5, .6), A=mat('mono_azul', (.05, .08, .2), .8),
         B=mat('pana', (.28, .16, .08), .9), piel=mat('piel', (.62, .42, .32), .55),
         rojo=mat('panuelo', (.6, .04, .03), .7), sobre=mat('sobre', (.85, .80, .68), .8),
         vidrio=mat('almibar', (.95, .55, .12), .1), negro=mat('rele', (.02, .02, .02), .4))

def put(o, m):
    o.data.materials.append(M[m]); return o
def box(n, l, d, m):
    bpy.ops.mesh.primitive_cube_add(location=l); o = bpy.context.object; o.name = n; o.dimensions = d; return put(o, m)
def cyl(n, l, r, dp, m, v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=dp, location=l, vertices=v); o = bpy.context.object; o.name = n
    bpy.ops.object.shade_smooth(); return put(o, m)
def sph(n, l, r, m, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=l); o = bpy.context.object; o.name = n; o.scale = s
    bpy.ops.object.shade_smooth(); return put(o, m)
def key(o, f, **kw):
    for k, v in kw.items(): setattr(o, k, v); o.keyframe_insert(k, frame=int(f * FPS) + 1)

# Mismo plano de planta que las sesiones 6 y 7 (eje de acción en y = 0,25; A a la derecha, B a la izquierda)
box('suelo', (0, 0, -.05), (9, 8, .1), 'suelo'); box('fondo', (0, 1.3, 1.8), (9, .1, 3.6), 'pared')
box('persiana', (-3.2, -1.6, 3.0), (.1, 2.6, 1.2), 'persiana'); box('pared_izq', (-3.2, 1.0, 1.8), (.1, .6, 3.6), 'pared')
box('coche', (2.6, -.2, .55), (1.7, 3.6, .9), 'coche'); box('cabina', (2.6, .2, 1.2), (1.5, 1.8, .5), 'coche')
box('banco', (0, .85, .47), (2.6, .75, .94), 'acero'); box('tablero', (0, .85, .955), (2.7, .8, .03), 'acero')
box('rele', (.32, .72, 1.0), (.06, .05, .07), 'negro')
A = [cyl('A_cuerpo', (.55, .25, .75), .2, 1.5, 'A'), sph('A_cabeza', (.55, .25, 1.65), .12, 'piel', (1, 1, 1.15)),
     cyl('A_panuelo', (.55, .25, 1.70), .128, .05, 'rojo')]
B = [cyl('B_cuerpo', (-.55, .25, .725), .2, 1.45, 'B'), sph('B_cabeza', (-.55, .25, 1.6), .12, 'piel', (1, 1, 1.15)),
     cyl('B_gorra', (-.55, .25, 1.75), .15, .04, 'B')]
sobre = box('sobre', (-.42, .62, .975), (.22, .12, .006), 'sobre')
tarro = cyl('tarro', (-.75, .40, 1.0), .065, .17, 'vidrio'); tapa = cyl('tapa', (-.75, .40, 1.095), .068, .02, 'acero')

# Sol bajo desde la izquierda de cuadro (entra por la persiana) + relleno frío
bpy.ops.object.light_add(type='SUN'); sol = bpy.context.object
sol.rotation_euler = (Vector((0, .6, 1.0)) - Vector((-4.0, -2.2, 2.4))).to_track_quat('-Z', 'Y').to_euler()  # entra bajo por la persiana sol.data.energy = 6.0; sol.data.color = (1.0, .78, .52); sol.data.angle = math.radians(1.5)
bpy.ops.object.light_add(type='AREA', location=(0, -3.5, 3.0)); rel = bpy.context.object
rel.data.energy = 90; rel.data.size = 4; rel.data.color = (.62, .74, 1.0)
rel.rotation_euler = (math.radians(50), 0, 0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.03, .04, .06, 1)

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
def pose(loc, tgt, lens, focus):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length

# Las 4 claves: cámara + estado de la escena
CLAVES = {
  'K1': dict(cam=((0.0, -3.2, 1.55), (-.1, .5, 1.15), 28, (-.42, .62, 1.0)),      # general: B desliza el sobre
             sobre=(-.42, .62, .975), tarro=(-.75, .40, 1.0)),
  'K2': dict(cam=((1.45, -.75, 1.74), (-.55, .25, 1.55), 35, (-.55, .25, 1.6)),    # hombro de A: B espera
             sobre=(-.05, .62, .975), tarro=(-.75, .40, 1.0)),
  'K3': dict(cam=((-.75, -.75, 1.66), (.55, .25, 1.62), 50, (.55, .25, 1.65)),     # contraplano de A: sobre devuelto
             sobre=(-.38, .62, .975), tarro=(-.75, .40, 1.0)),
  'K4': dict(cam=((-.30, -.10, 1.32), (.05, .70, 1.07), 45, (.05, .70, 1.07)),     # tarro junto al relé (final)
             sobre=(-.38, .62, .975), tarro=(.05, .70, 1.06)),
  'MALO': dict(cam=((.05, .45, 1.12), (.32, .72, 1.0), 100, (.32, .72, 1.0)),       # par malo: macro del relé
             sobre=(-.42, .62, .975), tarro=(-.75, .40, 1.0)),
}
def estado(c):
    sobre.location = c['sobre']; tarro.location = c['tarro']
    tapa.location = (c['tarro'][0], c['tarro'][1], c['tarro'][2] + .095)

sc.render.resolution_x, sc.render.resolution_y = 960, 540
if MODE == 'claves':
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    for k, c in CLAVES.items():
        estado(c); pose(*c['cam']); sc.render.filepath = OUT + f's08_{k}.png'
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 's08_taller_claves.blend')
else:
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
    sh.show_cavity = True; sh.show_shadows = True; sh.shadow_intensity = .5
    sc.display.light_direction = (-.55, -.35, .76)
    # Plano 1: K1->K2 (0–6 s, primer + último) · Plano 2: K2 solo primer fotograma (6–10 s)
    # CORTE · Plano 3: K3 solo primer fotograma (10–14 s) · Plano 4: último de P3 -> K4 (14–20 s)
    k2c = ((1.30, -.55, 1.73), (-.55, .25, 1.55), 38)   # ligero acercamiento dentro del plano 2
    P = [(0, CLAVES['K1']['cam'][:3]), (6, CLAVES['K2']['cam'][:3]), (10, k2c),
         (10 + 1 / FPS, CLAVES['K3']['cam'][:3]), (14, CLAVES['K3']['cam'][:3]), (20, CLAVES['K4']['cam'][:3])]
    sc.frame_start, sc.frame_end = 1, 20 * FPS
    for t, (loc, tgt, lens) in P:
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        f = int(round(t * FPS)) + 1
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
    cam.data.dof.use_dof = False
    key(sobre, 0, location=(-.42, .62, .975)); key(sobre, 4, location=(-.05, .62, .975))
    key(sobre, 11, location=(-.05, .62, .975)); key(sobre, 13, location=(-.38, .62, .975))
    for o, z in ((tarro, 1.0), (tapa, 1.095)):
        key(o, 0, location=(-.75, .40, z)); key(o, 16, location=(-.75, .40, z)); key(o, 18.5, location=(.05, .70, z + .06))
    sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = OUT + 'anim_'
    bpy.ops.render.render(animation=True)
