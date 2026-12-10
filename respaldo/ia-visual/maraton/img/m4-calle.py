# Maratón IA Visual 2026-12-10 · Bloque 2 — escena genérica de calle (Natural Life RP)
# Tres planos con luz deliberadamente distinta (como tres generaciones de IA que no casan)
# Uso: python3 m4-calle.py <carpeta_salida>
import bpy, math, random, sys, os
from mathutils import Vector
out = sys.argv[-1]
os.makedirs(out, exist_ok=True)
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 40
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'None'

def mat(name, col, rough=0.6, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m

def box(loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.scale = (size[0]/2, size[1]/2, size[2]/2)
    o.data.materials.append(m); return o

# Suelo mojado: asfalto oscuro con charcos (ruido -> rugosidad)
asf = bpy.data.materials.new('asfalto'); asf.use_nodes = True
nt = asf.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.03, 0.03, 0.035, 1)
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 1.6
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (0.02,0.02,0.02,1)
ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = (0.7,0.7,0.7,1)
nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], b.inputs['Roughness'])
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(asf)

acera = mat('acera', (0.18,0.17,0.16), 0.8)
box((0, 7, 0.08), (60, 4, 0.16), acera); box((0, -7, 0.08), (60, 4, 0.16), acera)

fach = [mat('f1',(0.35,0.25,0.2),0.85), mat('f2',(0.25,0.27,0.28),0.85), mat('f3',(0.4,0.36,0.3),0.85)]
vent = mat('vent',(0.05,0.05,0.05),0.2, emit=(1.0,0.72,0.42), strength=4)
ventf = mat('ventf',(0.05,0.05,0.05),0.2, emit=(0.55,0.75,1.0), strength=2.5)
for side in (1, -1):
    x = -26
    while x < 26:
        w = random.uniform(5, 8); h = random.uniform(5, 12)
        box((x + w/2, side*12, h/2), (w-0.3, 6, h), random.choice(fach))
        for fy in range(1, int(h//3)+1):
            for fx in range(int(w//2.2)):
                if random.random() < 0.55:
                    vx = x + 1.2 + fx*2.2
                    box((vx, side*8.97, fy*3 - 1.2), (1.1, 0.05, 1.4), vent if random.random()<0.7 else ventf)
        x += w

# Cartel de cafetería genérico (sin texto) y escaparate
box((2, 8.9, 3.6), (4.5, 0.15, 0.9), mat('cartel',(0.1,0.02,0.02),0.3, emit=(1.0,0.25,0.15), strength=6))
box((2, 8.95, 1.4), (5, 0.05, 2.2), mat('escaparate',(0.05,0.05,0.05),0.1, emit=(1.0,0.82,0.6), strength=3))

# Coche genérico sin emblemas
carro = mat('carro',(0.08,0.18,0.2),0.25,0.6)
box((-3, 4.2, 0.6), (4.4, 1.8, 0.7), carro); box((-3.2, 4.2, 1.2), (2.4, 1.6, 0.6), carro)
neg = mat('neg',(0.01,0.01,0.01),0.4)
for dx in (-1.4, 1.4):
    for dy in (-0.85, 0.85):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.25, location=(-3+dx, 4.2+dy, 0.38), rotation=(math.pi/2,0,0))
        bpy.context.object.data.materials.append(neg)

# Farolas: poste + luz puntual cálida (sodio)
poste = mat('poste',(0.1,0.1,0.1),0.5,0.8)
farolas = []
for x in (-18, -6, 6, 18):
    for side in (1, -1):
        box((x, side*5.6, 3), (0.15, 0.15, 6), poste)
        bpy.ops.object.light_add(type='POINT', location=(x, side*5.0, 5.8))
        L = bpy.context.object; L.data.shadow_soft_size = 0.3; farolas.append(L)

# Cielo (mundo)
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']

planos = {
    # nombre: (cámara, mira, color cielo, fuerza cielo, color farola, potencia)  -> deliberadamente dispares
    'a_calle':    ((-22, 0.5, 1.7), (10, 1.5, 2.0), (0.15, 0.3, 0.7), 0.9, (1.0, 0.55, 0.25), 900),
    'b_cafeteria':((-4, -3.5, 1.6), (3, 9, 2.0),    (0.55, 0.45, 0.35), 1.6, (1.0, 0.8, 0.6), 700),
    'c_coche':    ((4, 1.0, 0.9),   (-4, 4.5, 0.9), (0.05, 0.12, 0.3), 0.5, (0.8, 0.85, 1.0), 1100),
}
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 35
for nombre, (cpos, mira, cielo, fz, lc, pot) in planos.items():
    cam.location = cpos
    d = Vector(mira) - Vector(cpos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bg.inputs['Color'].default_value = (*cielo, 1); bg.inputs['Strength'].default_value = fz
    for L in farolas: L.data.color = lc; L.data.energy = pot
    sc.render.filepath = os.path.join(out, f'm4-crudo-{nombre}.png')
    bpy.ops.render.render(write_still=True)
    print('render', nombre)
