# Blockout «La factura» en una sola toma — Laboratorio de Vídeo IA, sesión 7 (prompt de Seedance)
# Render de arcilla (Workbench) sin cámaras, ejes ni trayectorias visibles: sirve como @Video 1
# (coarse blockout) en Seedance 2.5. Uso: python3 s07_blockout_seedance.py <carpeta_salida/> <toma|extension>
import bpy, math, sys
from mathutils import Vector
OUT, MODE = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
FPS = 24; sc.render.fps = FPS
def box(n, l, d):
    bpy.ops.mesh.primitive_cube_add(location=l); o = bpy.context.object; o.name = n; o.dimensions = d; return o
def cyl(n, l, r, dp, v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=dp, location=l, vertices=v); o = bpy.context.object; o.name = n; return o
def sph(n, l, r, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=l); o = bpy.context.object; o.name = n; o.scale = s
    bpy.ops.object.shade_smooth(); return o
def key(o, f, **kw):
    for k, v in kw.items(): setattr(o, k, v); o.keyframe_insert(k, frame=int(f * FPS) + 1)
# Espacio (mismo plano de planta que la sesión 6: eje de acción en y = 0,25)
box('suelo', (0, 0, -.05), (9, 8, .1)); box('fondo', (0, 1.3, 1.8), (9, .1, 3.6))
box('persiana', (-3.2, -.8, 2.6), (.1, 4.2, 2.0)); box('pared_izq', (-3.2, 1.0, 1.8), (.1, .6, 3.6))
box('coche', (2.6, -.2, .55), (1.7, 3.6, .9)); box('cabina', (2.6, .2, 1.2), (1.5, 1.8, .5))
box('banco', (0, .85, .47), (2.6, .75, .94)); box('tablero', (0, .85, .955), (2.7, .8, .03))
box('rele', (.32, .72, 1.0), (.06, .05, .07))
# Personajes como primitivas SIN extremidades (recomendación oficial para blockout grueso)
# A: cilindro alto a la derecha + esfera + aro (pañuelo). B: cilindro más bajo a la izquierda + disco plano (gorra)
A = [cyl('A_cuerpo', (.55, .25, .75), .2, 1.5), sph('A_cabeza', (.55, .25, 1.65), .12, (1, 1, 1.15)), cyl('A_panuelo', (.55, .25, 1.70), .128, .05)]
B = [cyl('B_cuerpo', (-.55, .25, .725), .2, 1.45), sph('B_cabeza', (-.55, .25, 1.6), .12, (1, 1, 1.15)), cyl('B_gorra', (-.55, .25, 1.75), .15, .04)]
sobre = box('sobre', (-.42, .62, .975), (.22, .12, .006))
tarro = cyl('tarro', (-.75, .40, 1.0), .065, .17); tapa = cyl('tapa', (-.75, .40, 1.095), .068, .02)
for o in (tarro, tapa): o.parent = None
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (.72, .72, .70)
sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sh.shadow_intensity = .55
sc.display.light_direction = (-.55, -.35, .76)
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = 'PNG'
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
def campose(f, loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.keyframe_insert('location', frame=int(f * FPS) + 1); cam.keyframe_insert('rotation_euler', frame=int(f * FPS) + 1)
    cam.data.keyframe_insert('lens', frame=int(f * FPS) + 1)
if MODE == 'toma':
    sc.frame_start, sc.frame_end = 1, 15 * FPS
    # Una sola toma, todas las posiciones en el lado y < 0,25 (no se cruza el eje)
    campose(0,  (0.0, -4.4, 1.6), (-.2, .5, 1.1), 24)    # 0–4 s general, empuje lento
    campose(4,  (0.9, -1.9, 1.65), (-.3, .4, 1.4), 30)
    campose(8,  (1.25, -.30, 1.72), (-.55, .25, 1.55), 35)  # 4–8 s llega por detrás del hombro de A: habla B
    campose(9.5, (.2, -1.0, 1.68), (.2, .3, 1.5), 40)
    campose(12, (-.75, -.75, 1.66), (.55, .25, 1.62), 50)   # 8–12 s arco al lado de B: contraplano de A
    campose(15, (-.30, -.10, 1.32), (.05, .70, 1.07), 45)    # 12–15 s baja y empuja al tarro: imagen final
    key(sobre, 0, location=(-.42, .62, .975)); key(sobre, 3, location=(-.05, .62, .975))   # B desliza el sobre
    key(sobre, 9.5, location=(-.05, .62, .975)); key(sobre, 11, location=(-.38, .62, .975))  # A lo devuelve
    for o, z in ((tarro, 1.0), (tapa, 1.095)):
        key(o, 0, location=(-.75, .40, z)); key(o, 12, location=(-.75, .40, z))
        key(o, 14, location=(.05, .70, z + .06))   # B deja el tarro en el banco
else:  # extensión hacia delante: 6 s que continúan el último fotograma
    sc.frame_start, sc.frame_end = 1, 6 * FPS
    sobre.location = (-.38, .62, .975); tarro.location = (.05, .70, 1.06); tapa.location = (.05, .70, 1.155)
    campose(0, (-.30, -.10, 1.32), (.05, .70, 1.07), 45)
    campose(2.5, (-.10, -.75, 1.4), (.15, .60, 1.15), 40)
    campose(6, (.0, -1.9, 1.5), (.45, .40, 1.35), 35)       # se abre a plano medio de A
    for o in B:
        z = o.location.z
        key(o, 0, location=(-.55, .25, z)); key(o, 1, location=(-.55, .25, z)); key(o, 4.5, location=(-2.6, .35, z))  # B sale hacia la persiana
    key(tapa, 0, location=(.05, .70, 1.155)); key(tapa, 3.5, location=(.05, .70, 1.155))
    key(tapa, 5, location=(.20, .64, 1.22), rotation_euler=(0, 0, math.radians(200)))  # A desenrosca la tapa
for a in bpy.data.actions:
    for fc in getattr(a, 'fcurves', []):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
sc.render.filepath = OUT + MODE + '_'
bpy.ops.render.render(animation=True)
if MODE == 'toma': bpy.ops.wm.save_as_mainfile(filepath=OUT + 's07_taller_blockout.blend')
