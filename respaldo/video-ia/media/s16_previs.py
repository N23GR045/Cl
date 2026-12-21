# Sesión 16 · «Paso de rosca» · previs del videoclip. Lee los tiempos de s16_partitura.py, la misma que toca la canción.
# Uso: python3 s16_previs.py <salida> hoja f1,f2 | anim f0 f1 | claves
import bpy, bmesh, math, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s16_partitura import *
OUT, MODE = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS   # 1 unidad = 10 cm
def mat(n, rgb, rough=.5, metal=0., emit=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Base Color', (*rgb, 1)), ('Roughness', rough), ('Metallic', metal), ('Emission Color', (*rgb, 1)), ('Emission Strength', emit)): b.inputs[k].default_value = v
    return m
GRAPH = mat('grafito', (.075,.078,.085), .38, .85); BRASS = mat('laton', (.86,.50,.13), .22, 1.); STEEL = mat('acero', (.52,.53,.56), .3, 1.)
WALL = mat('pared', (.10,.10,.11), .9); BTN = mat('boton', (1.,.42,.08), .3, 0, .9); GLASS = mat('vidrio', (1.,.36,.06), .45, 0, 0); HAYA = mat('haya', (.62,.40,.21), .42)
GLASS.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5,.46,.4,1)
def wood():
    m = mat('roble', (.2,.11,.055), .55); nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5,7,1)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[1].position = .35, .7; e[0].color = (.085,.042,.02,1); e[1].color = (.30,.17,.085,1)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); L(nz.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Base Color']); L(nz.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
def fin(m, bev=0, seg=3):
    o = bpy.context.object; o.data.materials.append(m)
    if bev: b = o.modifiers.new('b','BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    if bev: w = o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp = True
    return o
def cyl(r, z0, z1, m, bev=0, v=64, at=(0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1-z0, location=(at[0], at[1], (z0+z1)/2), vertices=v); return fin(m, bev)
def box(loc, size, m, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); bpy.context.object.scale = size; bpy.ops.object.transform_apply(location=False, scale=True); return fin(m, bev)
box((0,0,-.25), (16,9,.5), wood(), .05); box((0,4.4,9), (34,.2,20), WALL)
# Candil (sesión 14) en LX, LY
LX, LY, R = -3.15, -.15, .52; at = (LX, LY)
cyl(R,.02,1.22,GRAPH,.05,96,at); cyl(R+.025,1.22,1.30,BRASS,.02,96,at); cyl(R-.05,1.30,2.10,GLASS,.03,64,at); cyl(R+.01,2.10,2.26,GRAPH,.05,96,at)
for i in range(20): a = i*math.tau/20; cyl(.018,1.30,2.10,BRASS,0,8,(LX+math.cos(a)*(R-.03), LY+math.sin(a)*(R-.03)))
cu = bpy.data.curves.new('asa','CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .022; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for p, q in zip(sp.bezier_points, [(-.5,0,2.16),(0,0,2.78),(.5,0,2.16)]): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
asa = bpy.data.objects.new('asa',cu); sc.collection.objects.link(asa); cu.materials.append(BRASS); asa.location = (LX,LY,0)
bpy.ops.mesh.primitive_cylinder_add(radius=.085, depth=.06, location=(LX,LY-R-.01,.34), rotation=(math.pi/2,0,0), vertices=40); btn = fin(BTN,.015); BY = LY-R-.04
# Tornillos con hélice de verdad: el paso es P y cada vuelta de la tuerca baja P
P = .05
def tornillo(x, y, r, h, m):
    nu, nt_ = 28, int((h-.12)/P*7); bm = bmesh.new(); rows = []
    for j in range(nt_+1):
        z = .12 + (h-.12)*j/nt_; row = []
        for i in range(nu):
            ph = (z/P - i/nu) % 1; rr = r - .028*abs(2*ph-1); rr *= 1 if z < h-.03 else .93
            row.append(bm.verts.new((rr*math.cos(i/nu*math.tau), rr*math.sin(i/nu*math.tau), z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nu): bm.faces.new((a[i], a[(i+1)%nu], b[(i+1)%nu], b[i]))
    bm.faces.new(rows[-1]); me = bpy.data.meshes.new('t'); bm.to_mesh(me); o = bpy.data.objects.new('tornillo', me); sc.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r*1.75, depth=.12, location=(0,0,.06)); hd = fin(m,.012); hd.parent = o; o.location = (x,y,0); return o
def tuerca(r, m):          # r = radio de la rosca donde encaja
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r*1.85, depth=r*1.35); o = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=r*1.02, depth=2); k = bpy.context.object; b = o.modifiers.new('x','BOOLEAN'); b.object = k; b.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='x'); bpy.data.objects.remove(k); o.data.materials.clear(); [setattr(q,'material_index',0) for q in o.data.polygons]; b = o.modifiers.new('b','BEVEL'); b.width = r*.09; b.segments = 2; o.data.materials.append(m); return o
RAD = [.20,.18,.16,.14,.12,.10,.075]; ALT = [1.15,1.08,1.0,.92,.84,.76,.68]
POS = [(-2.1+.7*i, -.75-.32*(1-((i-3)/3)**2)) for i in range(7)]
filas = [tornillo(*POS[i], RAD[i], ALT[i], STEEL) for i in range(7)]; tfila = [tuerca(RAD[i], STEEL) for i in range(7)]
RB, HB, BX, BYY = .13, .98, 3.0, -.95; latT = tornillo(BX, BYY, RB, HB, BRASS); lat = tuerca(RB, BRASS); hl = RB*1.35/2
lluvia = [lat] + [tuerca(r, STEEL) for r in (.15,.19,.17)]; LPOS = [(-1.98,-2.5),(-1.28,-1.95),(-2.68,-1.75),(-.65,-1.5)]; LR = [RB,.15,.19,.17]
# Mano articulada de madera, tipo maniquí de dibujo: ni persona ni dedos generados
def capsula(r, l, m, par, loc):
    e = bpy.data.objects.new('j', None); sc.collection.objects.link(e); e.parent = par; e.location = loc
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r*1.02, segments=20, ring_count=12); s = fin(BRASS); s.parent = e
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=l-.05, location=(0,l/2,0), rotation=(math.pi/2,0,0), vertices=24); s = fin(m, r*.55, 4); s.parent = e; return e
mano = bpy.data.objects.new('mano', None); sc.collection.objects.link(mano)
pal = box((0,-.42,0), (.74,.84,.24), HAYA, .10); pal.parent = mano
bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, location=(0,-.95,0)); fin(BRASS).parent = mano
bpy.ops.mesh.primitive_cylinder_add(radius=.2, depth=3.4, location=(0,-2.75,0), rotation=(math.pi/2,0,0), vertices=32); fin(HAYA,.06).parent = mano
DED = []
for x, ls in ((-.27,(.42,.28,.22)), (-.09,(.46,.31,.23)), (.09,(.43,.29,.22)), (.27,(.34,.23,.19))):
    par, loc, J = mano, (x,.03,0), []
    for i, l in enumerate(ls): e = capsula(.082-.008*i, l, HAYA, par, loc); J.append(e); par, loc = e, (0,l,0)
    DED.append(J)
PU = []; par, loc = mano, (-.40,-.55,-.02)
for i, l in enumerate((.40,.30)): e = capsula(.09-.008*i, l, HAYA, par, loc); PU.append(e); par, loc = e, (0,l,0)
def pose(flex, thumb=((0,0,.6),(0,0,-.3))):
    for J, f in zip(DED, flex):
        for e, a in zip(J, f): e.rotation_euler = (-a,0,0)
    for e, r in zip(PU, thumb): e.rotation_euler = r
SENALA = lambda a: [(a,.12,.08),(1.35,1.45,.9),(1.4,1.5,.9),(1.4,1.5,.9)]
def area(loc, tgt, e, rgb, size):
    l = bpy.data.lights.new('a','AREA'); l.energy = e; l.color = rgb; l.size = size; o = bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return l
def punto(loc, rgb, s, e=0):
    l = bpy.data.lights.new('p','POINT'); l.color = rgb; l.shadow_soft_size = s; l.energy = e; o = bpy.data.objects.new('p',l); sc.collection.objects.link(o); o.location = loc; o.visible_camera = False; o.visible_glossy = False; return l
WIN = area((4.8,2.8,5), (0,-1,.4), 130, (.45,.62,1.), 1.8); FILL = area((-4.5,-6,4.5), (0,-1,.4), 60, (.6,.7,1.), 4); CI = area((-3.8,1.6,2.0), (0,-.8,.6), 60, (.5,.66,1.), 1.)
FRENTE = area((-1.2,-4.6,1.5), (-1.7,-2.2,.3), 0, (.80,.86,1.), 1.2)
TEC = area((0,-2.2,5.2), (0,-.8,0), 0, (1.,.66,.36), 2.6)                       # luz cálida del estribillo
FOCO = area((1.9,-2.6,2.6), (BX,BYY,.6), 0, (1.,.62,.28), .5)                    # la que encuentra el tornillo de latón
MANOL = area((BX-1.8,BYY-2.2,HB+4.6), (BX,BYY,HB+5.5), 0, (1.,.64,.32), .8)
CORO = [punto((LX+math.cos((i+.5)*math.tau/6)*.8, LY+math.sin((i+.5)*math.tau/6)*.8, 1.75), (1.,.58,.24), .18) for i in range(6)]
PUL = [punto((x,y-.45,.75), (1.,.60,.22), .10) for x, y in POS]
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.01,.013,.02,1)
gl = GLASS.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; bt = BTN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_start = .02; cam.data.dof.use_dof = True
sm = lambda a,b,f: (lambda x: x*x*(3-2*x))(min(max((f-a)/(b-a),0),1)); V = Vector; lerp = lambda a,b,u: V(a).lerp(V(b),u)
def bota(f, f0, cae=4):
    """altura sobre el apoyo: cae con gravedad real y toca justo en f0, +4, +6, +7"""
    if f < f0: return G/2*(cae**2-(cae-(f0-f))**2) if f0-f <= cae else None
    for a, d in ((0,4),(4,2),(6,1)):
        t = f-f0-a
        if 0 <= t < d: return G/2*t*(d-t)
    return 0
def vueltas(f, f0, f1, n): return n*min(max((f-f0)/(f1-f0),0),1)
NB = (HB-.06-.12)/P                                                          # vueltas exactas hasta tocar la cabeza
def plano(f): return next(i for i in range(13) if f < CORTES[i+1])
def aplica(f):
    s = plano(f); u = (f-CORTES[s])/(CORTES[s+1]-CORTES[s]); k = sm(0,1,u)
    for o in lluvia+tfila: o.hide_render = True
    mano.location = (0,0,-50); on = CLIC_ON <= f < CLIC_OFF+3
    # luces
    A = 0 if not on else sm(CLIC_ON, CLIC_ON+44, f)*(1-sm(CLIC_OFF, CLIC_OFF+3, f)); ch = 1 if 8 <= s <= 11 or (s == 12 and f < CLIC_OFF) else 0
    gl.default_value = 2.6*A
    for l in CORO: l.energy = 26*A
    bt.default_value = .9+2.2*A
    TEC.energy = 150*ch if s >= 8 else (60*sm(249,300,f) if s in (4,5) else 0); FOCO.energy = 0; MANOL.energy = 0; WIN.energy, FILL.energy, CI.energy = 140, 170 if s < 6 else 110, 70; FRENTE.energy = 34 if s in (0,1,2,5) else 0; latT.hide_render = s < 6; latT.children[0].hide_render = s < 6   # el tornillo de latón no se enseña antes de tiempo
    if s == 6: WIN.energy, FILL.energy, CI.energy = 22, 3, 10; FOCO.energy = 95*sm(HALLAZGO-1, HALLAZGO+7, f); [setattr(l,'energy',2) for l in CORO]
    if s in (7,8,9): FOCO.energy = 70
    if s == 12: FOCO.energy = 80*(1-sm(CLIC_OFF,CLIC_OFF+3,f)); TEC.energy *= .4; FILL.energy = 26
    for i, l in enumerate(PUL):
        hs = [c(a,b) for a,b,q in MELO if q == i]+[FILA[i]]; e = max([math.exp(-(f-h)/6) for h in hs if f >= h] or [0]); l.energy = 26*e if s in (4,8,10,11) else 0
    # tuercas de acero en su tornillo
    if s >= 4:
        for i, o in enumerate(tfila):
            h0 = FILA[i]; top = ALT[i]+RAD[i]*.3
            if s == 6: o.hide_render = False
            if f < h0:
                z = bota(f,h0,8)
                if z is None: continue
                o.location = (*POS[i], top+z); o.rotation_euler = (0,0,.4)
            else:
                n = vueltas(f,h0,h0+64,3)+vueltas(f,ENTRA,TOPE,8)*(1 if ALT[i] > .7 else .75); o.location = (*POS[i], top-n*P); o.rotation_euler = (0,0,.4-n*math.tau)
            o.hide_render = False
    # tuerca de latón: la protagonista
    def pon(x,y,z,r=(0,0,.3)): lat.hide_render = False; lat.location = (x,y,z); lat.rotation_euler = r
    if s == 0:
        for i, o in enumerate(lluvia):
            z = bota(f, LLUVIA[i])
            if z is None: continue
            o.hide_render = False; g = f-LLUVIA[i]; q = min(max(g,0),7); o.location = (LPOS[i][0]+.02*q, LPOS[i][1], LR[i]*1.35/2+z); mv = 1 if 0 < z else 0
            o.rotation_euler = (.35*mv*math.sin(g*.9), .3*mv*math.cos(g*.7), .5+i+.12*q)
    elif s == 1:
        x0, y0 = POS[0]; h1 = GORDO[0]; top = ALT[0]+hl
        if f < h1: z = bota(f,h1,8); pon(x0+.02,y0-.02, top+(z or 0), (.2,.1,.3))
        elif f < h1+4: t = f-h1; v = (-(top-hl)+G/2*16)/4; pon(x0+.105*t, y0-.10*t, top+v*t-G/2*t*t, (.5*t,.3*t,.3))
        else: q = min(f-h1-4,7); pon(x0+.42+.05*q, y0-.40-.03*q, hl+bota(f,h1+4), (0,0,.3+.15*q))
    elif s == 2:
        x0, y0 = POS[6]; z = bota(f,FINO[0],8); q = min(max(f-FINO[0],0),7); m_ = 1 if z else 0
        pon(x0+.045*math.sin(f), y0, .12+hl+(z or 0), (.22*m_*math.sin(f*2),.22*m_*math.cos(f*1.7),.3+.2*q)) if z is not None else None
    elif s == 5: pon(1.35,-2.1,hl,(0,0,.3+.0*f))
    elif s == 7 and f < SUELTA+5:
        t = max(f-SUELTA,0); pon(BX,BYY,HB+hl+G/2*64-G/2*t*t,(math.pi/2*(1-t/6),0,.5))
    elif s >= 8:
        top = HB+hl-.06
        if f < ENTRA: pon(BX,BYY,top+(bota(f,ENTRA,8) or 0),(.12,.06,0))
        else: n = vueltas(f,ENTRA,TOPE,NB); pon(BX,BYY,top-n*P,(0,0,-n*math.tau))
    # mano
    if s == 3:
        if f < DEDO[3]+9:
            d = min(abs(f-h) for h in DEDO); lift = min(d/6,1); mano.location = (LX+.78,-1.75,.50); mano.rotation_euler = (-.12,0,.42); pose(SENALA(.62-.42*lift))
        else:
            a = sm(DEDO[3]+9,CLIC_ON,f)*(1-.35*sm(CLIC_ON+5,CLIC_ON+22,f)); mano.location = lerp((LX+.78,-1.75,.50),(LX+.225,BY-1.02,.415),a); mano.rotation_euler = (-.12+.05*a,0,.42-.30*a); pose(SENALA(.2-.12*a))
        btn.location.y = LY-R-.01+.03*(1-min(abs(f-CLIC_ON-1)/4,1))
    if s == 7:
        o = sm(SUELTA-1,SUELTA+3,f); tz = HB+hl+G/2*64
        PIN = lambda q: ([(.55-.28*q,.75-.3*q,.45-.2*q),(.75,.8,.5),(.85,.9,.6),(.95,1.,.7)], ((-.95+.35*q,-.1,-.50-.1*q),(-.35+.1*q,0,-.35)))
        mano.location = (0,0,0); mano.rotation_euler = (-.75,.25,.55); pose(*PIN(0)); bpy.context.view_layer.update()
        ti = DED[0][2].matrix_world @ V((0,.22,0)); tp = PU[1].matrix_world @ V((0,.30,0)); mano.location = V((BX,BYY,tz))-(ti+tp)/2; pose(*PIN(o)); bpy.context.view_layer.update()
        if 'dbg' in sys.argv: print('PINZA', (ti-tp).length, ti-tp)
        MANOL.energy = 70
    if s == 11:
        ds = [c(11,b) for b in (1,2,3,4)]; d = min(abs(f-h) for h in ds); mano.location = (1.35,-2.5,.50); mano.rotation_euler = (-.12,0,.55); pose(SENALA(.62-.42*min(d/6,1)))
    # cámara: posición, objetivo, mm, foco, diafragma
    zl = lat.location.z
    C = [lambda: ((-1.5,-5.0,.42),(-1.78,-1.9,.42),42,LPOS[0]+(.1,),1.4),
         lambda: ((-1.45,-3.9,1.0),(-1.88,-.9,.98),44,POS[0]+(ALT[0],),1.6),
         lambda: ((1.8,-3.3,.62),(2.05,-.8,.52),46,POS[6]+(.3,),1.4),
         lambda: (lerp((-4.75,-3.75,.95),(-4.6,-3.45,1.0),k),lerp((-2.75,-1.0,.55),(-2.95,-.5,1.0),sm(CLIC_ON+4,CLIC_ON+34,f)),36,(LX+.2,BY-.4,.4),2.8),
         lambda: (lerp((-2.0,-4.4,1.25),(1.5,-4.4,1.25),u),lerp((-1.7,-.8,.75),(1.35,-.8,.68),u),42,(0,-.95,.8),2.4),
         lambda: ((1.6,-3.9,.55),(1.22,-1.6,.12),50,(1.35,-2.2,.1),1.0),
         lambda: ((2.35,-3.7,.62),(2.9,-1.0,.62),46,(BX,BYY,.7),1.4),
         lambda: ((BX-2.3,BYY-2.9,HB+4.7),(BX+.12,BYY-.25,HB+5.35),46,(BX,BYY,HB+5.5),2.),
         lambda: (lerp((BX-1.15,BYY-2.7,1.45),(BX+.35,BYY-2.75,1.05),k),lerp((BX-.02,BYY,1.05),(BX,BYY,.85),k),48,(BX,BYY,zl),1.4),
         lambda: (V((BX-.75,BYY-1.35,zl+.28+.12*(1-u))),V((BX,BYY,zl-.02)),62,(BX,BYY-.12,zl),2.2),
         lambda: (lerp((.42,-.95,8.5),(.42,-.95,7.9),u),V((.42,-.95,0)),40,(0,-1,.8),4.),
         lambda: (lerp((-.1,-9.0,2.1),(-.1,-8.5,2.0),u),V((-.15,-.3,.85)),38,(0,-.9,.8),2.8),
         lambda: (V((1.95,-3.75,.44)),lerp((2.75,-.9,.52),(2.72,-.9,.54),k),52,(BX,BYY-.2,.25),1.2)][s]()
    loc, tgt, mm, fo, ap = C; cam.location = V(loc); d = V(tgt)-V(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler(); cam.data.lens = mm; cam.data.dof.focus_distance = (V(fo)-V(loc)).length; cam.data.dof.aperture_fstop = ap*.45
    if s == 10: cam.rotation_euler = (0,0,0)
    return s
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.sample_clamp_indirect = 3
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.use_persistent_data = True
KEY = [(3,'s16_K01_llueven'),(66,'s16_K02_gordo'),(98,'s16_K03_fino'),(193,'s16_K04_clic'),(328,'s16_K05_cada_una'),(376,'s16_K06_menos_una'),(412,'s16_K07_falta_uno'),(438,'s16_K08_suelta'),(449,'s16_K09_entra'),(556,'s16_K10_baja'),(612,'s16_K11_todas'),(674,'s16_K12_taller'),(730,'s16_K13_tope')]
sc.cycles.denoising_quality = 'BALANCED' if MODE == 'anim' else 'HIGH'
def toma(f, n, wh, smp): aplica(f); r.resolution_x, r.resolution_y = wh; sc.cycles.samples = smp; r.filepath = f'{OUT}/{n}.jpg'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    if MODE == 'hoja': [toma(f, f'h{f:03d}', (480,270), 12) for f in map(int, sys.argv[3].split(','))]
    elif MODE == 'claves':
        for f, n in KEY: os.path.exists(f'{OUT}/{n}.jpg') or toma(f, n, (1280,720), 32)
        bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/s16_paso_de_rosca.blend', compress=True)
    elif MODE == 'inicio':     # fotogramas de arranque limpios para imagen a vídeo
        for i, f in enumerate((0,64,96,129,256,369,385,417,447,513,577,641,697)): toma(f, f's16_INI_P{i+1:02d}', (1280,720), 24)
    elif MODE == 'anim':
        for f in range(int(sys.argv[3]), int(sys.argv[4])):
            if not os.path.exists(f'{OUT}/a{f:03d}.jpg'): toma(f, f'a{f:03d}', (640,360), 8)
