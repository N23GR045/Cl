# Maratón IA Visual 2026-12-11 · Bloque 4 — Pieza final: cartel de Rita para Natural Life RP
# Junta lo del día: hoja de personaje (m7), escena de noche con luz mezclada y cartas grises (m8),
# encuadre vertical con espacio negativo para el titular (m6) y exposición protegida para el pañuelo.
# Renders (640×960):
#   toma-cartas.png    → toma de referencia con dos cartas grises (como en un rodaje: se mide y se quita)
#   limpia.png         → la misma toma sin cartas, exposición normal (−1,6 EV)
#   protegida.png      → igual pero expuesta para las luces (−2,4 EV) y en 16 bits
#   neutra.png         → misma cámara, luz blanca suave: la «verdad» del vestuario
#   mascara.png        → rojo mono, amarillo pañuelo, magenta franjas, cian trapo, verde/azul cartas
# Uso: /tmp/bpyenv/bin/python m9-cartel.py <salida>
import sys, os, math
out = sys.argv[-1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm7-personaje.py')).read()
sys.argv = [sys.argv[0], out, 'ninguno']
exec(compile(src, 'm7-personaje.py', 'exec'))
sc.view_settings.view_transform = 'Standard'
W, H = 640, 960
GRIS = mat('gris18', (0.18, 0.18, 0.18), 0.95)
mundo((0.06, 0.09, 0.20), 0.10); suelo((0.04, 0.04, 0.05), 0.25)          # asfalto mojado: más brillo
for x in (-2.2, 2.2): caja((x * 1.3, 4.0, 2.2), (2.6, 2.0, 4.4), mat('fachada', (0.20, 0.11, 0.08), 0.85))
caja((3.9, 3.95, 1.1), (1.6, 0.05, 1.3), mat('escaparate', (0.25, 0.35, 0.55), 0.2))
cil((-1.25, -0.7, 0), (-1.25, -0.7, 3.3), 0.045, METAL)                     # farola
cil((-1.25, -0.7, 3.3), (-0.95, -0.7, 3.35), 0.03, METAL)
cW = caja((-0.55, -0.35, 1.25), (0.16, 0.02, 0.20), GRIS, (0, 0, math.radians(-15)))
cC = caja((0.55, -0.35, 1.25), (0.16, 0.02, 0.20), GRIS, (0, 0, math.radians(15)))
cW.name = 'cartaW'; cC.name = 'cartaC'
L1 = luz('POINT', (-0.95, -0.9, 3.0), 1700, (1.0, 0.62, 0.25))             # sodio desde la farola
L2 = luz('AREA', (2.3, -0.6, 1.5), 320, (0.4, 0.55, 1.0), 1.2)             # escaparate frío
L3 = luz('AREA', (0.4, 2.2, 2.2), 120, (0.5, 0.6, 1.0), 0.6, mira=(0, 0, 1.4))   # contra (borde)
camara(-38, 3.3, 0.7, orto=0, lente=35, mira=(0, 0, 1.6))
sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.view_settings.exposure = -1.6
render('toma-cartas.png', W, H)
cW.hide_render = True; cC.hide_render = True
render('limpia.png', W, H)
sc.view_settings.exposure = -2.4
sc.render.image_settings.color_depth = '16'
render('protegida.png', W, H)
sc.render.image_settings.color_depth = '8'
# verdad: luz blanca suave
for l in (L1, L2, L3): l.hide_render = True
mundo((0.8, 0.8, 0.8), 0.35)
n1 = luz('AREA', (0, -3.5, 2.4), 500, tam=4); n2 = luz('AREA', (-2.5, -1.5, 2.0), 200, tam=3); n3 = luz('AREA', (2.5, -1.5, 2.0), 200, tam=3)
sc.view_settings.exposure = -2.2
render('neutra.png', W, H)
for o in (n1, n2, n3): o.hide_render = True
cW.hide_render = False; cC.hide_render = False
for o in sc.objects:
    if o.type != 'MESH' or not o.material_slots: continue
    n = o.material_slots[0].material.name
    col = (0, 0, 0)
    if n.startswith('mono'): col = (1, 0, 0)
    elif n.startswith('panuelo'): col = (1, 1, 0)
    elif n.startswith('franja'): col = (1, 0, 1)
    elif n.startswith('trapo'): col = (0, 1, 1)
    if o.name == 'cartaW': col = (0, 1, 0)
    if o.name == 'cartaC': col = (0, 0, 1)
    em = bpy.data.materials.new('m'); em.use_nodes = True; nt = em.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    e1 = nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value = (*col, 1)
    o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e1.outputs[0], o2.inputs[0])
    o.material_slots[0].material = em
mundo((0, 0, 0), 0); sc.view_settings.exposure = 0
sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01
render('mascara.png', W, H)
print('ok m9')
