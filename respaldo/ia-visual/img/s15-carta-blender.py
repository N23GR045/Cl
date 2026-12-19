# IA Visual · Sesion 15 — "Carta de ajuste" para modelos de video: banco de taller con seis comprobaciones.
# Uso: python3 s15-carta-blender.py OUTDIR VERSION [f0 f1]   VERSION: buena | permanencia | fisica | detalle | camara
# 6 s a 12 fps. Genera VERSION-000.png ...
import bpy, math, sys, random
from mathutils import Vector
OUT, VER = sys.argv[1], sys.argv[2]
F0, F1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 71)
FPS = 12
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 14; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
random.seed(4)

def mat(n, c, metal=0, rough=.5, bump=0, scale=20, stretch=None, c2=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if bump or c2:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); no = nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = 6
        if stretch: mp.inputs["Scale"].default_value = stretch
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs["Vector"])
        if bump:
            bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .004
            nt.links.new(no.outputs["Fac"], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
        if c2:
            r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .38; r.color_ramp.elements[1].position = .64
            r.color_ramp.elements[0].color = (*c, 1); r.color_ramp.elements[1].color = (*c2, 1)
            nt.links.new(no.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m
wood = mat("madera", (.16, .075, .032), 0, .55, .35, 5, (1, 14, 14), (.33, .17, .08))
wall = mat("yeso", (.19, .235, .23), 0, .85, .5, 9, None, (.27, .32, .31))
steel = mat("acero", (.62, .63, .65), 1, .26); dark = mat("hierro", (.1, .1, .11), .9, .42, .2, 40)
green = mat("lata", (.035, .15, .09), .2, .38, .1, 30); brass = mat("laton", (.75, .5, .18), 1, .3)
yellow = mat("amarillo", (.95, .5, .03), 0, .35); cream = mat("crema", (.72, .64, .47), 0, .6, .2, 12, (1, 8, 8), (.6, .51, .35))
ink = mat("tinta", (.03, .022, .02), 0, .7); cord = mat("cuerda", (.5, .38, .22), 0, .9)

def use(o, m, smooth=False, bevel=0):
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", 'BEVEL'); b.width = bevel; b.segments = 3
    if smooth: bpy.ops.object.shade_smooth()
    return o
def box(loc, s, m, bevel=.003, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return use(o, m, bevel=bevel)
def cyl(loc, r, h, m, v=64, rot=(0, 0, 0), bevel=.002, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object
    use(o, m, bevel=bevel)
    if smooth: bpy.ops.object.shade_smooth_by_angle(angle=.6)
    return o
# banco y pared
for i in range(5): box((0, -.26+i*.135, -.02), (2.6, .131, .04), wood, .003)
box((0, -.345, -.075), (2.6, .03, .15), wood, .004)
box((0, .52, .6), (4, .04, 2.4), wall, 0)
# lata de aceite (oculta la bola al pasar)
def lata(x, y):
    cyl((x, y, .085), .062, .17, green); cyl((x, y, .172), .064, .008, dark); cyl((x, y, .003), .064, .008, dark)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.05, radius2=.012, depth=.05, location=(x, y, .2)); use(bpy.context.object, green); bpy.ops.object.shade_smooth_by_angle(angle=.6)
    cyl((x+.035, y, .262), .006, .13, brass, 24, (0, math.radians(32), 0))
LX, LY = -.17, -.06
lata(LX, LY)
# bola de rodamiento mitad amarilla
R = .036; BY = .07
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=R, location=(0, BY, R)); ball = bpy.context.object
ball.data.materials.append(steel); ball.data.materials.append(yellow); bpy.ops.object.shade_smooth()
for p in ball.data.polygons:
    if p.center.x > 0: p.material_index = 1
# tope
box((.235, .06, .03), (.035, .16, .06), wood, .004)
# vasos: cinco en fila
socks = []
def vaso(x, i):
    h = .062+.011*i; r = .021+.003*i
    a = cyl((x, -.1, h/2), r, h, steel, 48); b = cyl((x, -.1, h), r*.62, .004, ink, 6, bevel=0, smooth=False); c = cyl((x, -.1, h*.42), r*1.015, .006, dark, 48, bevel=0)
    return [a, b, c]
for i in range(5): socks.append(vaso(.36+i*.075, i))
extra = vaso(.36+5*.075, 5)
# llave colgada: pendulo real
PX, PZ, L = .02, .60, .25
cyl((PX, .47, PZ), .007, .1, dark, 24, (math.pi/2, 0, 0))
piv = bpy.data.objects.new("pivote", None); sc.collection.objects.link(piv); piv.location = (PX, .43, PZ)
def hang(o): o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
bpy.context.view_layer.update()
hang(cyl((PX, .43, PZ-.05), .0035, .1, cord, 12))
hang(box((PX, .43, PZ-.215), (.026, .011, .2), steel, .004))
for z, r, g in ((PZ-.115, .027, .012), (PZ-.325, .034, .018)):
    o = cyl((PX, .43, z), r, .016, steel, 64, (math.pi/2, 0, 0))
    k = cyl((PX, .43, z), g, .05, steel, 6, (math.pi/2, 0, 0), 0, False); k.hide_render = True
    m = o.modifiers.new("h", 'BOOLEAN'); m.object = k; hang(o); hang(k)
# cartel
box((-.42, .485, .47), (.56, .02, .17), cream, .004)
f = bpy.data.fonts.load('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
def txt(s):
    bpy.ops.object.text_add(location=(-.42, .473, .47), rotation=(math.pi/2, 0, 0)); o = bpy.context.object
    o.data.body = s; o.data.font = f; o.data.size = .093; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = .001; o.data.materials.append(ink); return o
t_ok, t_bad = txt("TALLER 24"), txt("TALLFR 2A")
# atrezo
box((.62, .43, .16), (.34, .12, .32), dark, .008); box((.62, .365, .24), (.28, .01, .012), steel, .003); box((.62, .365, .1), (.28, .01, .012), steel, .003)
cyl((-.78, .2, .1), .07, .2, cream); cyl((-.78, .2, .2), .072, .012, dark)
# luz
def area(loc, tgt, size, e, col):
    d = bpy.data.lights.new("l", 'AREA'); d.energy = e; d.size = size; d.color = col
    o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-.95, -.55, 1.15), (0, .1, .1), .22, 26, (1, .68, .38))
area((1.5, -.9, .9), (.2, .1, .1), .9, 7, (.42, .62, 1))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .07, .1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
cd = bpy.data.cameras.new("c"); cd.lens = 40; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.dof.use_dof = True; cd.dof.focus_distance = 1.75; cd.dof.aperture_fstop = 5.6
smooth = lambda u: (lambda v: v*v*(3-2*v))(max(0, min(1, u)))

X0, X1, T = -.62, .235-.0175-R, 3.5      # la bola frena sola y toca el tope a los 3,5 s
def bola(t):
    u = min(t/T, 1); return X0+(X1-X0)*(1-(1-u)**1.7)
def estado(t):
    x = bola(t); giro = (x-X0)/R; ang = math.radians(17)*math.cos(2*math.pi*t/(2*math.pi*math.sqrt(L/9.81)))*math.exp(-.07*t)
    camx = -.06+.24*smooth((t-2)/3); esc = 1; gris = False; malo = False; seis = False
    if VER == 'permanencia' and x > LX+.005: esc = .62; gris = True
    if VER == 'fisica':
        u = t/6; x = X0+(X1-X0)*(.30*smooth(t/1.6)+.0*u+.70*smooth((t-3.0)/1.5)); giro = 0        # se para sola, arranca sola y patina sin girar
        ang = math.radians(17)*math.cos(2*math.pi*t/3.4)                                          # oscila como si pesara poco
    if VER == 'detalle': malo = t > 2.9; seis = t > 3.6
    if VER == 'camara': camx = -.06+.052*t+.02*math.sin(t*2.1)
    return x, giro, ang, camx, esc, gris, malo, seis
for i in range(F0, F1+1):
    t = i/FPS; x, giro, ang, camx, esc, gris, malo, seis = estado(t)
    ball.location = (x, BY, R*esc); ball.rotation_euler = (0, giro, 0); ball.scale = (esc,)*3
    ball.data.materials[1] = steel if gris else yellow
    piv.rotation_euler = (0, ang, 0)
    t_ok.hide_render = malo; t_bad.hide_render = not malo
    for o in extra: o.hide_render = not seis
    z = .36+(.012*math.sin(t*3.0) if VER == 'camara' else 0)
    cam.location = (camx, -1.62, z); cam.rotation_euler = (math.radians(85.5), 0, 0)
    sc.render.filepath = f"{OUT}/{VER}-{i:03d}.png"; bpy.ops.render.render(write_still=True)
