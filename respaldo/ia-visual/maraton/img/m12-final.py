# Maratón IA Visual 2026-12-12 · Bloque 4 — Pieza final: el cuarto cartel de la serie
# Une lo del día: cámara ancla de la serie (B1), carta gris donde cae la luz del sujeto (B1),
# letrero en blanco para pegar el texto después con su luz (B2).
# Uso: python3 m12-final.py <salida>
#   toma-carta.png  -> misma escena con la carta gris en el pecho (solo para medir)
#   limpia.png      -> la toma buena, sin carta
#   mask-*.png      -> máscaras por color; esquinas.json -> esquinas del letrero en píxeles
import bpy, math, sys, os, json
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, 'm7-personaje.py')).read().split("if modo in ('hoja', 'dura'):")[0]
OUT = sys.argv[-1]
sys.argv += [OUT, 'ninguno']
exec(src)
out = OUT
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc.cycles.samples = 40
W, H = 640, 960
CODIGO = {'mono': (1, 0, 0), 'panuelo': (1, 1, 0), 'cartaS': (0, 1, 1), 'letrero': (1, 0, 1)}

def mascara(nombre):
    guard = {}
    for o in sc.objects:
        if o.type != 'MESH' or not o.material_slots: continue
        guard[o.name] = o.material_slots[0].material
        n = guard[o.name].name if guard[o.name] else ''
        col = (0, 0, 0)
        for k, c in CODIGO.items():
            if n.startswith(k): col = c
        em = bpy.data.materials.new('m'); em.use_nodes = True; nt = em.node_tree
        for nd in list(nt.nodes): nt.nodes.remove(nd)
        e1 = nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value = (*col, 1)
        o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e1.outputs[0], o2.inputs[0])
        o.material_slots[0].material = em
    w0 = sc.world; vt = sc.view_settings.view_transform; ex = sc.view_settings.exposure
    mundo((0, 0, 0), 0); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
    sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01
    render(nombre, W, H)
    sc.render.filter_size = 1.5; sc.cycles.samples = 40; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = vt; sc.view_settings.exposure = ex
    for n, m in guard.items():
        if n in sc.objects: sc.objects[n].material_slots[0].material = m
    sc.world = w0

# Noche de la serie (misma luz que m10 'noche') + fachada del taller con letrero en blanco detrás
mundo((0.10, 0.14, 0.30), 0.12); suelo((0.05, 0.05, 0.06), 0.25)
luz('POINT', (-1.2, -1.2, 2.8), 1300, (1.0, 0.62, 0.25), 0)
luz('AREA', (2.0, 0.5, 1.6), 300, (0.4, 0.55, 1.0), 1.0)
luz('POINT', (-2.6, 1.6, 3.6), 300, (1.0, 0.70, 0.40), 0)          # farola que alumbra el letrero
caja((0, 3.1, 2.2), (12, 0.2, 4.4), mat('fachada', (0.22, 0.12, 0.09), 0.85))
caja((-0.2, 2.98, 1.05), (2.8, 0.05, 2.1), mat('persiana', (0.20, 0.22, 0.24), 0.45, 0.5))
caja((-0.2, 2.97, 2.62), (2.8, 0.05, 0.62), mat('marco', (0.08, 0.08, 0.09), 0.5))
ALB = (0.80, 0.76, 0.66)
letrero = caja((-0.2, 2.94, 2.62), (2.6, 0.02, 0.5), mat('letrero', ALB, 0.6))
cil((-1.2, -0.8, 0), (-1.2, -0.8, 3.0), 0.04, METAL)
camara(12, 5.2, 1.05, orto=0, lente=50, mira=(0, 0, 1.15))
sc.render.resolution_x, sc.render.resolution_y = W, H
bpy.context.view_layer.update()

# esquinas del letrero (cara delantera): arriba-izq, arriba-der, abajo-der, abajo-izq
cam = sc.camera; ys = 2.94 - 0.011; cx, cz, hw, hh = -0.2, 2.62, 1.3, 0.25
pts = []
for x, z in [(cx - hw, cz + hh), (cx + hw, cz + hh), (cx + hw, cz - hh), (cx - hw, cz - hh)]:
    p = world_to_camera_view(sc, cam, Vector((x, ys, z)))
    pts.append([round(p.x * W, 1), round((1 - p.y) * H, 1)])
json.dump({'esquinas': pts, 'albedo': ALB}, open(os.path.join(out, 'esquinas.json'), 'w'))

render('limpia.png', W, H); mascara('mask-limpia.png')
carta = caja((0.0, -0.20, 1.12), (0.16, 0.02, 0.21), mat('cartaS', (0.18, 0.18, 0.18), 0.95))
render('toma-carta.png', W, H); mascara('mask-toma-carta.png')
print('OK', pts)
