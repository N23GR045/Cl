# Decorado común (sesiones 10–12): materiales, figuras A y B, cámara, taller y luces. Se carga con exec() desde s12_ritmo_previs.py
def mat(name, rgb, rough=0.6, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m

CLAY = mat('arcilla', (0.62, 0.6, 0.57)); SKIN_A = mat('piel_A', (0.55, 0.4, 0.3))
SKIN_B = mat('piel_B', (0.7, 0.58, 0.52)); RED = mat('panuelo_rojo', (0.6, 0.04, 0.05))
NAVY = mat('azul_trabajo', (0.08, 0.12, 0.22)); TWEED = mat('tweed', (0.32, 0.29, 0.25))
CORD = mat('pana_marron', (0.25, 0.15, 0.08)); WHITE = mat('bigote', (0.85, 0.85, 0.82))
HAIR = mat('rizos', (0.04, 0.03, 0.03)); STEEL = mat('acero', (0.45, 0.46, 0.48), 0.3)
GLASS = mat('tarro', (0.85, 0.6, 0.2), 0.1); FLOOR = mat('suelo', (0.2, 0.2, 0.21))
WALL = mat('pared_azul', (0.12, 0.22, 0.35)); RELAY = mat('rele_negro', (0.03, 0.03, 0.035), 0.4)
WIN = mat('ventana', (0.75, 0.85, 1.0), emit=2.0); LINE = mat('eje', (1.0, 0.78, 0.24), emit=4.0)
CAMOK = mat('cam_ok', (0.43, 0.83, 0.54), emit=3.0); CAMBAD = mat('cam_mal', (1.0, 0.48, 0.42), emit=3.0)

def add(kind, loc, scale=(1, 1, 1), m=None, rot=(0, 0, 0), parent=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.scale = scale
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    if kind in ('uv_sphere', 'cylinder', 'cone'): bpy.ops.object.shade_smooth()
    return o

def yaw_hacia(src, dst):  # el frente de la figura es -Y local
    dx, dy = dst[0] - src[0], dst[1] - src[1]
    return math.atan2(dx, -dy)

def figura(nombre, x, y, yaw, altura, piel, ropa, rasgos, **kw):
    root = bpy.data.objects.new(nombre, None); sc.collection.objects.link(root)
    root.location = (x, y, 0); root.rotation_euler = (0, 0, yaw)
    add('cylinder', (0, 0, altura * 0.42), (0.2, 0.14, altura * 0.42), ropa, parent=root, vertices=24)
    cab = add('uv_sphere', (0, 0, altura * 0.92), (0.1, 0.11, 0.13), piel, parent=root, segments=24, ring_count=16)
    add('uv_sphere', (0, -0.1, altura * 0.92), (0.025, 0.03, 0.035), piel, parent=root)  # nariz: marca el frente
    rasgos(root, altura, **kw)
    return root, cab

# Mano derecha = -X local (la figura mira hacia -Y). En la sesión 9 el trapo estaba en +X: mano izquierda.
def rasgos_A(r, h, mano='derecha'):
    add('uv_sphere', (0, 0.04, h * 0.95), (0.13, 0.13, 0.12), HAIR, parent=r)
    add('torus', (0, 0.0, h * 0.99), (0.11, 0.12, 0.1), RED, parent=r, rot=(math.radians(70), 0, 0), major_radius=1, minor_radius=0.28)
    add('uv_sphere', (0, -0.02, h * 1.07), (0.04, 0.03, 0.03), RED, parent=r)
    sx = -0.22 if mano == 'derecha' else 0.22
    add('cube', (sx, -0.1, h * 0.5), (0.05, 0.03, 0.09), RED, parent=r)   # trapo rojo

def rasgos_B(r, h, tarro=True):
    add('cylinder', (0, 0.01, h * 1.0), (0.12, 0.13, 0.04), TWEED, parent=r, vertices=24)
    add('cube', (0, -0.13, h * 0.985), (0.09, 0.05, 0.008), TWEED, parent=r)
    add('cube', (0, -0.11, h * 0.875), (0.045, 0.012, 0.01), WHITE, parent=r)
    if tarro: add('cylinder', (-0.22, -0.14, h * 0.55), (0.045, 0.045, 0.065), GLASS, parent=r)

def camara(nombre, loc, target, lens):
    c = bpy.data.cameras.new(nombre); c.lens = lens
    o = bpy.data.objects.new(nombre, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

# ---------- motor: EEVEE si hay GPU/contexto, si no Cycles con pocas muestras ----------
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
MOTOR = sc.render.engine
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.025, 0.03, 1)

# ---------- decorado (mismo taller que en las sesiones 8 y 9, banco recolocado) ----------
add('plane', (0, 0, 0), (6, 6, 1), FLOOR)
add('cube', (0, 3.0, 1.5), (5, 0.05, 1.5), WALL)
add('cube', (-3.0, 0, 1.5), (0.05, 3, 1.5), WALL)
add('cube', (-2.94, 0.6, 1.7), (0.02, 1.0, 0.6), WIN)                   # ventana en la pared izquierda
BANCO_Z = 0.9
add('cube', (0.3, 0.35, 0.45), (0.8, 0.3, 0.45), STEEL)                  # banco de acero
add('cube', (1.9, 2.1, 0.6), (1.0, 0.5, 0.35), CLAY)                     # coche con capó abierto
add('cube', (1.9, 1.55, 0.95), (0.9, 0.02, 0.35), CLAY, rot=(math.radians(-25), 0, 0))
rele = add('cube', (0.55, 0.4, BANCO_Z + 0.04), (0.04, 0.03, 0.04), RELAY)

PA, PB = (1.45, 0.95), (-0.75, -0.25)
mid = ((PA[0] + PB[0]) / 2, (PA[1] + PB[1]) / 2, 1.45)

def escena_personajes(mano_A='derecha', tarro_en_mano=True):
    for o in [o for o in sc.objects if o.name.split('.')[0] in ('A', 'B') or (o.parent and o.parent.name.split('.')[0] in ('A', 'B'))]:
        bpy.data.objects.remove(o, do_unlink=True)
    A, cA = figura('A', *PA, yaw_hacia(PA, PB), 1.66, SKIN_A, NAVY, rasgos_A, mano=mano_A)
    B, cB = figura('B', *PB, yaw_hacia(PB, PA), 1.70, SKIN_B, CORD, rasgos_B, tarro=tarro_en_mano)
    return cA, cB

tarro_banco = add('cylinder', (0.25, 0.42, BANCO_Z + 0.065), (0.045, 0.045, 0.065), GLASS)

# ---------- luz: llave fría desde la ventana (izquierda del decorado), relleno cálido del fluorescente ----------
def luces(llave='ventana'):
    for o in [o for o in sc.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o, do_unlink=True)
    def L(kind, loc, energy, rgb, rot, size=1.5):
        l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = rgb
        if kind == 'AREA': l.size = size
        o = bpy.data.objects.new(l.name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if llave == 'ventana':
        L('AREA', (-2.7, 0.6, 1.8), 900, (0.75, 0.86, 1.0), (0, math.radians(-80), 0), 2.0)   # 6500 K aprox.
    else:  # fallo: la llave salta al otro lado y se vuelve cálida
        L('AREA', (2.9, -0.8, 1.8), 900, (1.0, 0.72, 0.45), (0, math.radians(80), math.radians(-20)), 2.0)
    L('AREA', (0.4, 0.6, 3.0), 120, (1.0, 0.93, 0.8), (0, 0, 0), 3.0)                         # fluorescente

# lado de la línea: z del producto vectorial (B->A) x (B->P)

# =====================================================================
