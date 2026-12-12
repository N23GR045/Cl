# Maratón IA Visual 2026-12-12 · Bloque 1 — Series coherentes para Natural Life RP
# Reutiliza el personaje «Rita, la de la grúa» de m7-personaje.py (mismo modelo = identidad como activo).
# Uso: blender-python m10-serie.py <salida> <modo>
#   modo = serie   -> 3 escenas con la MISMA cámara ancla (serie) y con cámara libre (antiejemplo) + máscaras
#   modo = cartas  -> calle de noche con luz mezclada y tres cartas grises (izq, der, junto al sujeto) + referencia neutra
import bpy, math, sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm7-personaje.py')).read()
src = src.split("if modo in ('hoja', 'dura'):")[0]
out, modo = sys.argv[-2], sys.argv[-1]; MODO = modo
sys.argv[-1] = 'ninguno'
exec(src)
modo = MODO
from mathutils import Vector
os.makedirs(out, exist_ok=True)
sc.cycles.samples = 40

CODIGO = {'mono': (1, 0, 0), 'panuelo': (1, 1, 0), 'cartaI': (0, 1, 0), 'cartaD': (0, 0, 1), 'cartaS': (0, 1, 1)}

def limpiar():
    for o in list(sc.objects):
        if o not in pers: bpy.data.objects.remove(o)

def mascara(nombre, w, h):
    guard = {}
    for o in sc.objects:
        if o.type != 'MESH': continue
        guard[o.name] = o.material_slots[0].material if o.material_slots else None
        n = guard[o.name].name if guard[o.name] else ''
        col = (0, 0, 0)
        for k, c in CODIGO.items():
            if n.startswith(k): col = c
        em = bpy.data.materials.new('m'); em.use_nodes = True; nt = em.node_tree
        for nd in list(nt.nodes): nt.nodes.remove(nd)
        e1 = nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value = (*col, 1)
        o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e1.outputs[0], o2.inputs[0])
        if o.material_slots: o.material_slots[0].material = em
    w0 = sc.world; vt = sc.view_settings.view_transform; ex = sc.view_settings.exposure
    mundo((0, 0, 0), 0); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
    sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01
    render(nombre, w, h)
    sc.render.filter_size = 1.5; sc.cycles.samples = 40; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = vt; sc.view_settings.exposure = ex
    for o in sc.objects:
        if o.name in guard and guard[o.name]: o.material_slots[0].material = guard[o.name]
    sc.world = w0

def quitar_camaras():
    for o in list(sc.objects):
        if o.type == 'CAMERA': bpy.data.objects.remove(o)

ESC = {
    'noche':     dict(mundo=((0.10, 0.14, 0.30), 0.12), suelo=((0.05, 0.05, 0.06), 0.25),
                      luces=[('POINT', (-1.2, -1.2, 2.8), 1300, (1.0, 0.62, 0.25), 0), ('AREA', (2.0, 0.5, 1.6), 300, (0.4, 0.55, 1.0), 1.0)],
                      libre=(-40, 3.0, 0.5, 24)),
    'taller':    dict(mundo=((0.55, 0.65, 0.75), 0.25), suelo=((0.18, 0.18, 0.19), 0.8),
                      luces=[('AREA', (0, -1.5, 3.2), 600, (0.80, 0.92, 1.0), 2.0), ('AREA', (2.5, -2, 1.5), 150, (0.8, 0.9, 1.0), 2.0)],
                      libre=(30, 6.5, 2.2, 70)),
    'cafeteria': dict(mundo=((1.0, 0.85, 0.65), 0.3), suelo=((0.35, 0.22, 0.13), 0.6),
                      luces=[('AREA', (-2.0, -2.0, 2.4), 500, (1.0, 0.82, 0.60), 2.5), ('AREA', (2.0, -1.0, 2.0), 160, (1.0, 0.9, 0.75), 1.5)],
                      libre=(0, 2.4, 1.6, 30)),
}

def decorado(nombre):
    if nombre == 'noche':
        for x in (-3.0, 3.0):
            caja((x*1.3, 5.0, 2.0), (2.6, 2.0, 4.0), mat('fachada', (0.22, 0.12, 0.09), 0.85))
        cil((-1.2, -0.8, 0), (-1.2, -0.8, 3.0), 0.04, METAL)
        # grúa: caja de carga, cabina y brazo
        gr = mat('grua', (0.55, 0.42, 0.06), 0.35, 0.3)
        caja((1.9, 1.6, 0.75), (1.6, 3.2, 0.7), gr); caja((1.9, -0.4, 1.1), (1.6, 1.2, 1.5), gr)
        cil((1.9, 2.6, 1.1), (1.9, 1.2, 2.4), 0.07, METAL)
        for y in (-0.4, 2.4):
            for x in (1.15, 2.65):
                cil((x, y, 0.38), (x + (0.12 if x > 2 else -0.12), y, 0.38), 0.38, BOTA)
    if nombre == 'taller':
        caja((-1.6, 1.2, 0.5), (1.2, 0.5, 1.0), mat('banco', (0.45, 0.10, 0.08), 0.5))
        cil((1.4, 1.0, 0.0), (1.4, 1.0, 2.6), 0.08, METAL); cil((-0.2, 2.2, 0.0), (-0.2, 2.2, 2.6), 0.08, METAL)
        bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 2.8, 3), rotation=(math.radians(90), 0, 0))
        bpy.context.object.data.materials.append(mat('pared', (0.55, 0.56, 0.54), 0.9))
    if nombre == 'cafeteria':
        cil((1.1, 0.4, 0), (1.1, 0.4, 0.75), 0.04, METAL); cil((1.1, 0.4, 0.75), (1.1, 0.4, 0.78), 0.4, mat('mesa', (0.30, 0.17, 0.08), 0.4))
        bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 2.5, 3), rotation=(math.radians(90), 0, 0))
        bpy.context.object.data.materials.append(mat('papel', (0.62, 0.52, 0.40), 0.9))

W, H = 640, 960
if modo == 'serie':
    solo = os.environ.get('SOLO')
    for nombre, e in ESC.items():
        if solo and nombre != solo: continue
        limpiar(); mundo(*e['mundo']); suelo(*e['suelo']); decorado(nombre)
        for (t, loc, en, col, tam) in e['luces']: luz(t, loc, en, col, tam)
        # cámara ancla: misma para toda la serie (ángulo 12°, 5,2 m, 1,05 m de alto, 50 mm)
        quitar_camaras(); camara(12, 5.2, 1.05, orto=0, lente=50, mira=(0, 0, 1.15))
        render(f'serie-{nombre}.png', W, H); mascara(f'mask-serie-{nombre}.png', W, H)
        # cámara libre: lo que sale si cada imagen se pide por separado
        a, d, h, lens = e['libre']
        quitar_camaras(); camara(a, d, h, orto=0, lente=lens, mira=(0, 0, 1.0))
        render(f'libre-{nombre}.png', W, H); mascara(f'mask-libre-{nombre}.png', W, H)

if modo == 'cartas':
    limpiar()
    e = ESC['noche']; mundo(*e['mundo']); suelo(*e['suelo']); decorado('noche')
    for (t, loc, en, col, tam) in e['luces']: luz(t, loc, en, col, tam)
    g = lambda n: mat(n, (0.18, 0.18, 0.18), 0.95)
    caja((-0.78, -0.75, 1.0), (0.22, 0.02, 0.3), g('cartaI'), (0, 0, math.radians(-10)))   # al lado de la farola (sodio)
    caja((0.85, -0.45, 1.0), (0.22, 0.02, 0.3), g('cartaD'), (0, 0, math.radians(10)))    # al lado del escaparate (azul)
    caja((0.0, -0.20, 1.12), (0.16, 0.02, 0.21), g('cartaS'))                              # en el pecho de Rita, su misma luz
    quitar_camaras(); camara(12, 5.2, 1.05, orto=0, lente=50, mira=(0, 0, 1.15))
    render('cartas-noche.png', W, H); mascara('mask-cartas-noche.png', W, H)
    # referencia neutra: luz blanca envolvente, fondo gris
    limpiar(); mundo((1, 1, 1), 0.6); suelo((0.42, 0.40, 0.37), 0.9)
    caja((0.0, -0.20, 1.12), (0.16, 0.02, 0.21), g('cartaS'))
    luz('AREA', (0, -4, 2.2), 700, tam=5); luz('AREA', (0, 4, 2.2), 350, tam=5); luz('AREA', (0, 0, 5), 300, tam=5)
    quitar_camaras(); camara(12, 5.2, 1.05, orto=0, lente=50, mira=(0, 0, 1.15))
    render('cartas-neutra.png', W, H); mascara('mask-cartas-neutra.png', W, H)
print('ok', modo)
