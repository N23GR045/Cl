# IA Visual · Sesión 20 — Plató del anuncio de 15 s para Natural Life RP (Blender 5.x por bpy, Cycles CPU)
# Maqueta original, sin marcas ni personajes ajenos. 9:16 a 540x960, 12 fps (animatic), fotogramas 0-131 (11 s).
# Los 4 s finales (cierre con llamada a la acción) se montan aparte, en s20-montar.py.
# Planos: 1 gancho f0-29 (mano coge las llaves) · 2 revelación f30-59 (gira la cabeza: es un jugador)
#         3 pruebas f60-95 (taller, sirena, puesto; 12 f cada uno) · 4 promesa f96-131 (el coche se va)
# Uso: python3 s20-anuncio-blender.py SALIDA_DIR [--desde N --hasta M] [--muestras S] [--rehacer]
# Salta los fotogramas que ya existen (se puede cortar y reanudar).
import sys, math, os
import bpy

a = sys.argv
out = a[1] if len(a) > 1 else "s20-frames"
desde = int(a[a.index("--desde") + 1]) if "--desde" in a else 0
hasta = int(a[a.index("--hasta") + 1]) if "--hasta" in a else 131
muestras = int(a[a.index("--muestras") + 1]) if "--muestras" in a else 10
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = muestras; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = 12; sc.frame_start, sc.frame_end = 0, 131
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.3
sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.007, 0.012, 1)
R = math.radians
AMARILLO = (1.0, 0.55, 0.05)          # #FFC83D en luz (lineal, algo más cálido para que el neón lea amarillo)

def mat(n, c, rough=0.6, metal=0.0, emis=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emis
    return m

def ruido(m, escala=40, fuerza=0.35):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = escala
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value = 0.45; r.inputs[4].default_value = 0.45 + fuerza
    nt.links.new(n.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])

def cubo(loc, esc, m, padre=None, rot=(0, 0, 0), bisel=0.4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[R(x) for x in rot])
    o = bpy.context.object; o.scale = esc; o.data.materials.append(m)
    if bisel:
        bv = o.modifiers.new("b", 'BEVEL'); bv.width = min(esc) * bisel * 0.5; bv.segments = 3
    if padre: o.parent = padre
    return o

def vacio(n, loc=(0, 0, 0)):
    o = bpy.data.objects.new(n, None); sc.collection.objects.link(o); o.location = loc; return o

def key(o, f, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R(x) for x in rot]; o.keyframe_insert("rotation_euler", frame=f)

def area(loc, rot, energia, tam, color):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object
    l.data.energy = energia; l.data.size = tam; l.data.color = color; l.rotation_euler = [R(x) for x in rot]
    return l

M_SUELO = mat("asfalto", (0.02, 0.02, 0.022), 0.45); ruido(M_SUELO, 30, 0.45)
M_PARED = mat("pared", (0.03, 0.03, 0.035), 0.9)
M_PIEL = mat("piel", (0.42, 0.27, 0.2), 0.55); ruido(M_PIEL, 90, 0.2)
M_ROPA = mat("chaqueta", (0.05, 0.07, 0.1), 0.7)
M_METAL = mat("metal", (0.7, 0.7, 0.72), 0.25, 1.0)
M_NEGRO = mat("negro", (0.01, 0.01, 0.01), 0.4)
M_NEON = mat("neon", AMARILLO, 0.3, 0, 18)
M_FARO = mat("faro", (1, 0.92, 0.8), 0.2, 0, 30)
M_PILOTO = mat("piloto", (1, 0.03, 0.02), 0.2, 0, 25)

bpy.ops.mesh.primitive_plane_add(size=120, location=(20, 0, 0)); bpy.context.object.data.materials.append(M_SUELO)

def coche(n, loc, color, rot_z=0):
    p = vacio(n, loc); p.rotation_euler = (0, 0, R(rot_z))
    mc = mat(n + "_pintura", color, 0.25, 0.6)
    cubo((0, 0, 0.42), (1.8, 4.2, 0.55), mc, p, bisel=0.5)
    cubo((0, -0.25, 0.9), (1.55, 2.1, 0.5), mc, p, bisel=0.6)
    cubo((0, 0.82, 0.92), (1.45, 0.05, 0.38), M_NEGRO, p, rot=(-28, 0, 0), bisel=0)
    cubo((0, -1.35, 0.92), (1.45, 0.05, 0.36), M_NEGRO, p, rot=(30, 0, 0), bisel=0)
    for x in (-0.9, 0.9):
        for y in (-1.35, 1.35):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.34, depth=0.26, location=(x, y, 0.34), rotation=(0, R(90), 0))
            r = bpy.context.object; r.data.materials.append(M_NEGRO); r.parent = p
        cubo((x * 0.75, 2.1, 0.5), (0.32, 0.04, 0.12), M_FARO, p, bisel=0)
        cubo((x * 0.78, -2.1, 0.55), (0.3, 0.04, 0.1), M_PILOTO, p, bisel=0)
    return p

# --- Plano 1 (x=0): mostrador con llaves y mano de bloques que las coge ---
cubo((0, 0.3, 0.45), (1.4, 0.8, 0.9), mat("mostrador", (0.06, 0.045, 0.035), 0.5), bisel=0.02)
cubo((0, 0.9, 1.2), (3, 0.1, 2.4), M_PARED, bisel=0)
cubo((-0.32, 0.86, 1.2), (0.42, 0.04, 0.09), M_NEON, bisel=0)          # tira de neón amarillo al fondo (desenfocada)
llaves = vacio("llaves", (0.02, 0.2, 0.912))
cubo((0, 0, 0.012), (0.034, 0.06, 0.018), M_NEGRO, llaves, bisel=0.6)      # mando genérico
bpy.ops.mesh.primitive_torus_add(major_radius=0.018, minor_radius=0.003, location=(0, -0.045, 0.012))
an = bpy.context.object; an.data.materials.append(M_METAL); an.parent = llaves
cubo((0.012, -0.082, 0.008), (0.012, 0.05, 0.003), M_METAL, llaves, rot=(0, 0, 18), bisel=0)   # llave
mano = vacio("mano"); mano.scale = (1.3, 1.3, 1.3)
cubo((0, 0, 0.022), (0.09, 0.095, 0.032), M_PIEL, mano, bisel=0.9)
dedos = []
for x, largo in [(-0.031, 0.068), (-0.0105, 0.078), (0.0105, 0.074), (0.031, 0.06)]:
    piv = vacio("dedo"); piv.parent = mano; piv.location = (x, 0.045, 0.02)
    cubo((0, largo / 2, 0), (0.019, largo, 0.019), M_PIEL, piv, bisel=0.9); dedos.append(piv)
pulgar = vacio("pulgar"); pulgar.parent = mano; pulgar.location = (-0.045, 0.0, 0.015)
cubo((0, 0.025, 0), (0.022, 0.05, 0.021), M_PIEL, pulgar, rot=(0, 0, 38), bisel=0.9)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.034, depth=0.34, location=(0, -0.2, 0.05), rotation=(R(78), 0, 0))
br = bpy.context.object; br.parent = mano; br.data.materials.append(M_ROPA)
# Mano ya en movimiento en f0: baja sobre las llaves (golpe en f1), cierra dedos (f2-5), sube y se va (f6-29)
key(mano, 0, (0.16, 0.2, 1.03), (0, 0, 100)); key(mano, 1, (0.07, 0.2, 0.935), (0, 0, 90))
key(mano, 6, (0.07, 0.2, 0.94), (0, 0, 90)); key(mano, 18, (0.14, 0.2, 1.1), (0, -20, 90)); key(mano, 29, (0.3, 0.2, 1.25), (0, -35, 90))
for d in dedos:
    key(d, 1, rot=(0, 0, 0)); key(d, 5, rot=(-95, 0, 0))
key(pulgar, 1, rot=(0, 0, 0)); key(pulgar, 5, rot=(0, -40, -30))
llaves.parent = None
key(llaves, 0, (0.02, 0.2, 0.912)); key(llaves, 6, (0.02, 0.2, 0.912))
key(llaves, 18, (0.12, 0.2, 1.08), (0, -20, 0)); key(llaves, 29, (0.28, 0.2, 1.23), (0, -35, 0))
area((-0.6, -0.4, 1.7), (40, -35, 0), 40, 0.3, (1, 0.8, 0.6))
area((0.6, 0.6, 1.4), (-60, 30, 0), 12, 0.6, (0.5, 0.65, 1.0))

# --- Plano 2 (x=10): coche, jugador de espaldas que gira la cabeza, neón amarillo ---
coche("coche_b", (10.6, 1.4, 0), (0.25, 0.03, 0.03), 90)
cubo((10, 4.2, 2), (10, 0.2, 4), M_PARED, bisel=0)
cubo((9.2, 4.05, 2.6), (1.4, 0.06, 0.16), M_NEON, bisel=0); cubo((9.2, 4.05, 2.3), (0.9, 0.06, 0.1), M_NEON, bisel=0)
jug = vacio("jugador", (9.4, 1.0, 0))
cubo((0, 0, 0.5), (0.34, 0.24, 1.0), mat("pantalon", (0.04, 0.04, 0.045), 0.8), jug, bisel=0.5)
cubo((0, 0, 1.3), (0.5, 0.3, 0.65), M_ROPA, jug, bisel=0.6)
cabeza = vacio("cabeza"); cabeza.parent = jug; cabeza.location = (0, 0, 1.78)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0, 0, 0)); h = bpy.context.object
h.scale = (0.9, 1, 1.1); h.data.materials.append(M_PIEL); h.parent = cabeza; bpy.ops.object.shade_smooth()
cubo((0, 0.03, 0.09), (0.3, 0.3, 0.1), mat("pelo", (0.02, 0.015, 0.01), 0.7), cabeza, bisel=0.8)
for x in (-0.05, 0.05):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(x, -0.135, 0.02)); o = bpy.context.object
    o.data.materials.append(M_NEGRO); o.parent = cabeza
# de espaldas (mira al neón, +y); gira la cabeza hacia cámara (-y) en f36-44
key(cabeza, 30, rot=(0, 0, 180)); key(cabeza, 36, rot=(0, 0, 180)); key(cabeza, 44, rot=(0, 0, 20)); key(cabeza, 59, rot=(0, 0, 16))
area((8.4, -0.6, 2.4), (55, -30, 0), 160, 1.0, (1, 0.8, 0.55))
area((9.3, 3.7, 2.4), (-110, 0, 0), 60, 1.2, AMARILLO)

# --- Plano 3a (x=20): taller, coche en elevador con luz de trabajo ---
coche("coche_c", (20, 1.5, 1.1), (0.04, 0.12, 0.25), 90)
for y in (0.6, 2.4): cubo((20, y, 0.5), (2.4, 0.18, 0.1), M_METAL, bisel=0)
cubo((21.6, 1.5, 0.55), (0.18, 0.18, 1.1), mat("columna", (0.5, 0.06, 0.03), 0.5), bisel=0)
cubo((20, 4, 2), (8, 0.2, 4), M_PARED, bisel=0)
area((19.3, 0.2, 0.9), (70, 0, -30), 90, 0.25, (1, 0.95, 0.85))
area((20.5, 3, 3), (-40, 0, 0), 40, 2, (0.6, 0.7, 1.0))
area((19.5, -1.5, 3.2), (35, 0, 0), 220, 2.5, (0.85, 0.9, 1.0))

# --- Plano 3b (x=30): sirena azul y roja sobre el techo de un coche, de noche ---
coche("coche_d", (30, 1.5, 0), (0.85, 0.85, 0.86), 0)
m_azul = mat("azul", (0.05, 0.2, 1), 0.3, 0, 0); m_rojo = mat("rojo", (1, 0.02, 0.02), 0.3, 0, 0)
cubo((29.75, 1.25, 1.2), (0.45, 0.22, 0.14), m_azul, bisel=0.3); cubo((30.25, 1.25, 1.2), (0.45, 0.22, 0.14), m_rojo, bisel=0.3)
l_az = area((29.6, 0.6, 1.6), (60, 0, 0), 0, 0.4, (0.1, 0.3, 1)); l_ro = area((30.4, 0.6, 1.6), (60, 0, 0), 0, 0.4, (1, 0.05, 0.03))
for f in range(72, 84):
    on = (f // 2) % 2 == 0
    for m_, l_, encendido in ((m_azul, l_az, on), (m_rojo, l_ro, not on)):
        bsdf = m_.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Emission Strength"].default_value = 40 if encendido else 1
        bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        bsdf.inputs["Emission Color"].default_value = bsdf.inputs["Base Color"].default_value
        l_.data.energy = 300 if encendido else 5; l_.data.keyframe_insert("energy", frame=f)
area((31.5, -1.5, 2), (60, 30, 40), 25, 1, (0.6, 0.7, 1.0))

# --- Plano 3c (x=40): puesto con toldo y rótulo de neón amarillo ---
cubo((40, 2.5, 0.5), (2.4, 0.9, 1.0), mat("puesto", (0.12, 0.06, 0.03), 0.6), bisel=0.05)
cubo((40, 2.2, 2.3), (2.8, 1.4, 0.08), mat("toldo", (0.5, 0.04, 0.04), 0.7), rot=(-12, 0, 0), bisel=0)
cubo((40, 2.95, 2.75), (1.8, 0.06, 0.22), M_NEON, bisel=0)
for i, x in enumerate((-0.8, -0.3, 0.2, 0.7)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(40 + x, 2.3, 1.12)); o = bpy.context.object
    o.data.materials.append(mat(f"fruta{i}", [(0.8, 0.3, 0.02), (0.1, 0.4, 0.05), (0.7, 0.05, 0.05), (0.85, 0.7, 0.05)][i], 0.4))
cubo((40, 4, 2), (8, 0.2, 4), M_PARED, bisel=0)
area((40, 2.4, 2.1), (0, 0, 0), 50, 1.5, AMARILLO)
area((38.5, -0.5, 1.8), (60, 0, -30), 40, 1, (0.6, 0.7, 1.0))

# --- Plano 4 (x=50): calle de noche, el coche arranca y se aleja; farolas ---
cb = coche("coche_e", (50, 2, 0), (0.25, 0.03, 0.03), 180)
key(cb, 96, (50, 2, 0)); key(cb, 100, (50, 2.3, 0)); key(cb, 131, (50, 22, 0))
for i, y in enumerate(range(4, 40, 8)):
    cubo((52.6, y, 2.2), (0.08, 0.08, 4.4), M_METAL, bisel=0)
    cubo((52.2, y, 4.4), (0.7, 0.25, 0.1), M_FARO, bisel=0)
    area((52.2, y, 4.2), (0, 0, 0), 120, 0.6, (1, 0.75, 0.45))
for x in (47.6, 52.4): cubo((x, 20, 0.08), (0.3, 50, 0.16), mat("bordillo", (0.08, 0.08, 0.08), 0.8), bisel=0)
cubo((44, 20, 3), (0.2, 50, 6), M_PARED, bisel=0)
cubo((44.12, 9, 3.2), (0.06, 2.2, 0.2), M_NEON, bisel=0)

# --- Cámaras: una por plano, cambiadas con marcadores ---
def camara(n, loc, mira, lente, f_ini, f_foco=None, fstop=2.8):
    cd = bpy.data.cameras.new(n); cd.lens = lente; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    c = bpy.data.objects.new(n, cd); sc.collection.objects.link(c); c.location = loc
    t = vacio(n + "_mira", mira); tc = c.constraints.new('TRACK_TO'); tc.target = t
    cd.dof.focus_object = f_foco or t
    sc.timeline_markers.new(n, frame=f_ini).camera = c
    return c, t

c1, t1 = camara("cam1", (-0.12, -0.42, 1.12), (0.04, 0.2, 0.95), 40, 0, None, 2.8)
key(c1, 0, (-0.12, -0.42, 1.12)); key(c1, 29, (-0.08, -0.5, 1.2))
key(t1, 0, (0.04, 0.2, 0.95)); key(t1, 3, (0.04, 0.2, 0.95)); key(t1, 29, (0.22, 0.2, 1.15))   # la cámara sigue a las llaves 0,25 s después
c2, t2 = camara("cam2", (8.9, -2.2, 1.65), (9.4, 1.0, 1.75), 50, 30, cabeza, 2.0)
key(c2, 30, (8.9, -2.2, 1.65)); key(c2, 44, (8.9, -2.2, 1.65)); key(c2, 59, (9.05, -1.5, 1.72))   # empuja tras el giro
camara("cam3a", (16.8, -3.6, 1.5), (20, 1.5, 1.2), 28, 60, None, 5.6)
camara("cam3b", (31.1, -1.2, 1.45), (30, 1.3, 1.2), 35, 72, None, 2.8)
camara("cam3c", (39.0, -1.4, 1.5), (40, 2.6, 1.7), 32, 84, None, 4)
c4, _ = camara("cam4", (49.2, -2.5, 1.1), (50, 6, 1.0), 35, 96, cb, 5.6)

for f in range(desde, hasta + 1):
    if os.path.exists(os.path.join(out, f"f{f:03d}.png")) and "--rehacer" not in a: continue   # reanudar
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
print("listo", out)
