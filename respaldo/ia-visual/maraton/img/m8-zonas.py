# Maratón IA Visual 2026-12-11 · Bloque 3 — Retoque por zonas (luz mezclada)
# Reutiliza la maqueta de Rita (m7-personaje.py) en la calle de noche con DOS cartas grises:
# una en la zona del sodio (izquierda) y otra en la del escaparate azul (derecha).
# Renders: escena (luz mezclada), neutra (misma cámara, luz blanca: la «verdad») y máscaras
# (rojo = mono, amarillo = pañuelo, verde = carta cálida, azul = carta fría).
# Uso: /tmp/bpyenv/bin/python m8-zonas.py <salida>
import sys, os, math
out = sys.argv[-1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm7-personaje.py')).read()
sys.argv = [sys.argv[0], out, 'ninguno']
exec(compile(src, 'm7-personaje.py', 'exec'))
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.0

GRIS = mat('gris18', (0.18, 0.18, 0.18), 0.95)
mundo((0.10, 0.14, 0.30), 0.12); suelo((0.05, 0.05, 0.06))
for x in (-3.0, 3.0): caja((x*1.3, 5.0, 2.0), (2.6, 2.0, 4.0), mat('fachada', (0.22, 0.12, 0.09), 0.85))
cil((-1.2, -0.8, 0), (-1.2, -0.8, 3.0), 0.04, METAL)
cW = caja((-0.55, -0.35, 1.25), (0.16, 0.02, 0.20), GRIS, (0, 0, math.radians(-15)))
cC = caja((0.55, -0.35, 1.25), (0.16, 0.02, 0.20), GRIS, (0, 0, math.radians(15)))
cW.name = 'cartaW'; cC.name = 'cartaC'
L1 = luz('POINT', (-1.0, -1.0, 2.6), 1400, (1.0, 0.62, 0.25))
L2 = luz('AREA', (2.2, -0.6, 1.6), 300, (0.4, 0.55, 1.0), 1.0)
camara(-15, 4.2, 1.1, orto=0, lente=38, mira=(0, 0, 0.95))
sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.view_settings.exposure = -1.6
render('escena.png', 720, 900)
# «verdad»: misma escena con luz blanca suave y mundo gris
L1.hide_render = True; L2.hide_render = True
w0 = sc.world; mundo((0.8, 0.8, 0.8), 0.35)
n1 = luz('AREA', (0, -3.5, 2.4), 500, tam=4); n2 = luz('AREA', (-2.5, -1.5, 2.0), 200, tam=3); n3 = luz('AREA', (2.5, -1.5, 2.0), 200, tam=3)
sc.view_settings.exposure = -2.2
render('neutra.png', 720, 900)
for o in (n1, n2, n3): o.hide_render = True
# máscaras con emisión plana
for o in sc.objects:
    if o.type != 'MESH' or not o.material_slots: continue
    n = o.material_slots[0].material.name
    col = (0, 0, 0)
    if n.startswith('mono'): col = (1, 0, 0)
    elif n.startswith('panuelo'): col = (1, 1, 0)
    if o.name == 'cartaW': col = (0, 1, 0)
    if o.name == 'cartaC': col = (0, 0, 1)
    em = bpy.data.materials.new('m'); em.use_nodes = True; nt = em.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    e1 = nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value = (*col, 1)
    o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e1.outputs[0], o2.inputs[0])
    o.material_slots[0].material = em
mundo((0, 0, 0), 0); sc.view_settings.exposure = 0
sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01
render('mascara.png', 720, 900)
print('ok m8')
