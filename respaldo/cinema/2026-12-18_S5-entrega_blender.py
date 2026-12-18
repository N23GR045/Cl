# Apagón, montaje final · placas 3D de CINEMA S5 Entrega (Blender 5.3, bpy). Uso: python3 vistas.py vistas|cuarto escala muestras carpeta
import bpy, math, random, sys
which, K, SPP, OUT = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
random.seed(18)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP
sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.085,.045,.22,1); bg.inputs[1].default_value=.55

def mat(n,c,r=.8,m=0,e=None,s=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*e,1); b.inputs['Emission Strength'].default_value=s
    return M
def setE(M,s): M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=s
def box(cx,cy,cz,sx,sy,sz,M,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz)); o=bpy.context.object; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=False,scale=True); o.data.materials.append(M)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def cyl(x,y,z,r,h,M,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),rotation=rot,vertices=24); o=bpy.context.object; o.data.materials.append(M); return o
def area(x,y,z,sx,sy,e,c,rot):
    L=bpy.data.lights.new('a','AREA'); L.shape='RECTANGLE'; L.size=sx; L.size_y=sy; L.energy=e; L.color=c
    o=bpy.data.objects.new('a',L); o.location=(x,y,z); o.rotation_euler=rot; sc.collection.objects.link(o); return L
def shot(n): sc.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
def sun(e,c,rot):
    L=bpy.data.lights.new('s','SUN'); L.energy=e; L.color=c; L.angle=.05
    o=bpy.data.objects.new('s',L); o.rotation_euler=rot; sc.collection.objects.link(o)

if which=='cuarto':
    # cuarto visto desde dentro: la ventana es un hueco transparente de 2,2 x 2,0 m, igual que en la fachada
    bg.inputs[0].default_value=(.10,.06,.26,1); bg.inputs[1].default_value=.35
    ww,wh,z=2.2,2.0,1.0; cz=z+wh/2; HC=4.3
    par=mat('pared',(.20,.115,.22),.85); mad=mat('madera',(.17,.075,.05),.5); dk=mat('marco',(.07,.05,.09),.45); su=mat('suelo',(.15,.07,.05),.35)
    tec=mat('techo',(.13,.09,.16),.9); cur=mat('cortina',(.34,.13,.30),.95); me=mat('metal',(.30,.27,.34),.4,.8); pl=mat('planta',(.05,.17,.07),.6); bar=mat('barro',(.42,.17,.09),.8)
    X=7; ch0=mat('libro',(.10,.16,.30),.7); box(0,-4,-.09,14,9,.06,dk)
    box(-(X+ww/2)/2,0,HC/2,X-ww/2,.4,HC,par); box((X+ww/2)/2,0,HC/2,X-ww/2,.4,HC,par); box(0,0,z/2,ww,.4,z,par); box(0,0,(z+wh+HC)/2,ww,.4,HC-z-wh,par)
    for i in range(-24,25): box(i*.3,-4,-.02,.285,9,.04,su,.006)
    box(0,-4,HC+.05,14,9,.1,tec); box(0,-.23,.09,14,.05,.18,dk,.01); box(0,-.23,HC-.07,14,.07,.14,dk,.01)
    for s_ in(-1,1): box(s_*(ww/2+.07),-.23,cz,.14,.06,wh+.28,mad,.01)
    box(0,-.23,z+wh+.07,ww+.28,.06,.14,mad,.01); box(0,-.33,z-.04,ww+.5,.32,.07,mad,.015)
    for dx in(-ww/2+.04,0,ww/2-.04): box(dx,.02,cz,.07,.08,wh,dk)
    for dz in(.04,wh*.62,wh-.04): box(0,.02,z+dz,ww,.08,.06,dk)
    cyl(0,-.36,z+wh+.36,.022,3.7,me,(0,math.pi/2,0))
    for s_ in(-1,1):
        for q in range(9): cyl(s_*(1.18+q*.062),-.36+.035*math.sin(q*2.1),(z+wh+.34)/2+.08,.05,z+wh+.2,cur)
    for q in range(13): box(-.6+q*.1,-.30,.47,.07,.09,.6,me,.025)
    # mesa con lámpara y tazón, planta en el alféizar, silla con chaqueta
    box(2.35,-.75,.74,1.15,.7,.05,mad,.012)
    for dx in(-.5,.5):
        for dy in(-.28,.28): box(2.35+dx,-.75+dy,.36,.05,.05,.72,mad)
    cyl(.80,-.37,z+.015,.085,.03,me); cyl(.80,-.37,z+.14,.012,.26,me)
    pan=mat('pantalla',(.9,.62,.36),.9,0,(1,.52,.2),2.2)
    bpy.ops.mesh.primitive_cone_add(radius1=.17,radius2=.10,depth=.21,end_fill_type='NOTHING',location=(.80,-.37,z+.34),vertices=48); bpy.context.object.data.materials.append(pan); bpy.ops.object.shade_smooth()
    for q,(w_,h_) in enumerate([(.34,.05),(.30,.04),(.32,.045)]): box(2.55+q*.01,-.75,.79+q*.047,w_,.24,h_,[cur,ch0,mad][q],.006)
    cyl(2.1,-.85,.815,.045,.1,bar)
    cyl(-.72,-.36,z+.10,.10,.18,bar); r=random.Random(5)
    for q in range(22):
        a=r.uniform(0,6.28); o=box(-.72+.10*math.cos(a),-.38+.06*math.sin(a),z+.33+r.uniform(-.06,.14),.035,.008,.30,pl); o.rotation_euler=(r.uniform(-.5,.5),.55*math.cos(a),a)
    ch=mat('chaqueta',(.06,.05,.13),.7)
    for dx in(-.2,.2):
        for dy in(-.2,.2): box(-2.35+dx,-.95+dy,.23,.04,.04,.46,mad)
    box(-2.35,-.95,.47,.48,.48,.05,mad,.01)
    for dx in(-.2,.2): box(-2.35+dx,-.73,.75,.04,.04,.6,mad)
    box(-2.35,-.74,.80,.56,.11,.5,ch,.05); box(-2.35,-.74,1.06,.60,.15,.09,ch,.04)
    L=bpy.data.lights.new('l','POINT'); L.energy=26; L.color=(1,.56,.24); L.shadow_soft_size=.1; o=bpy.data.objects.new('l',L); o.location=(.80,-.40,z+.36); sc.collection.objects.link(o)
    area(.8,-2.6,3.6,3,2,40,(1,.60,.34),(math.radians(25),0,0))
    area(0,1.6,2.3,2.4,2,55,(.45,.30,1),(math.radians(-100),0,0))
    cam=bpy.data.cameras.new('c'); cam.type='PERSP'; cam.sensor_width=36; co=bpy.data.objects.new('c',cam); D=4.2; co.location=(0,-.2-D,cz); co.rotation_euler=(math.radians(90),0,0); sc.collection.objects.link(co); sc.camera=co
    PX,PY=8.4,7.0  # metros de pared que abarca la placa
    cam.lens=36*D/PX; sc.render.resolution_x=int(PX*K); sc.render.resolution_y=int(PY*K)
    shot('cuarto')
else:
    sun(1.1,(.6,.52,1),(math.radians(58),0,math.radians(-50)))
    PW,PH=1600,1120
    M=bpy.data.materials.new('edif'); M.use_nodes=True; N=M.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.7
    n=N.nodes.new; L=N.links.new
    g=n('ShaderNodeNewGeometry'); oi=n('ShaderNodeObjectInfo'); p=n('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],p.inputs[0]); nn=n('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],nn.inputs[0])
    def ma(op,a,b_=None):
        m=n('ShaderNodeMath'); m.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            else: L(v,m.inputs[i])
        return m.outputs[0]
    u=ma('ADD',p.outputs[0],p.outputs[1]); ucell=ma('DIVIDE',u,3.4); vcell=ma('DIVIDE',p.outputs[2],3.6)
    cb=n('ShaderNodeCombineXYZ'); L(ma('FLOOR',ucell),cb.inputs[0]); L(ma('FLOOR',vcell),cb.inputs[1]); L(ma('MULTIPLY',oi.outputs['Random'],977),cb.inputs[2])
    wn=n('ShaderNodeTexWhiteNoise'); L(cb.outputs[0],wn.inputs[0])
    on=ma('GREATER_THAN',wn.outputs['Value'],.56); fu=ma('FRACT',ucell); fv=ma('FRACT',vcell)
    mk=ma('MULTIPLY',ma('MULTIPLY',ma('GREATER_THAN',fu,.22),ma('LESS_THAN',fu,.80)),ma('MULTIPLY',ma('GREATER_THAN',fv,.25),ma('LESS_THAN',fv,.78)))
    side=ma('LESS_THAN',ma('ABSOLUTE',nn.outputs[2]),.5)
    cr=n('ShaderNodeValToRGB'); sp=n('ShaderNodeSeparateColor'); L(wn.outputs['Color'],sp.inputs[0]); L(sp.outputs[1],cr.inputs[0]); cr.color_ramp.interpolation='CONSTANT'
    el=cr.color_ramp.elements; el[0].color=(1,.52,.18,1); el[1].position=.5; el[1].color=(1,.68,.36,1)
    for ps,c in((.74,(.45,.22,1,1)),(.9,(.9,.25,.75,1))): e=el.new(ps); e.color=c
    power=n('ShaderNodeValue'); power.outputs[0].default_value=0
    L(cr.outputs[0],b.inputs['Emission Color']); L(ma('MULTIPLY',ma('MULTIPLY',ma('MULTIPLY',on,mk),side),ma('MULTIPLY',power.outputs[0],ma('ADD',sp.outputs[2],.25))),b.inputs['Emission Strength'])
    mx=n('ShaderNodeMapRange'); L(oi.outputs['Random'],mx.inputs[0]); mx.inputs[3].default_value=.05; mx.inputs[4].default_value=.16
    cc=n('ShaderNodeCombineColor'); L(mx.outputs[0],cc.inputs[0]); L(ma('MULTIPLY',mx.outputs[0],.72),cc.inputs[1]); L(ma('MULTIPLY',mx.outputs[0],1.5),cc.inputs[2]); L(cc.outputs[0],b.inputs['Base Color'])
    obs=[]
    av=18 # media anchura de la avenida central
    me_=None
    for iy in range(26):
        for ix in range(-15,16):
            if ix==0: continue
            x=(abs(ix)-1)*38+av+17; x*=1 if ix>0 else -1; y=iy*40+30
            if abs(x)>160+y*.62: continue
            d=math.hypot((x-95)/150,(y-560)/170); d2=math.hypot((x+170)/90,(y-430)/110)
            h=random.uniform(12,38)+150*math.exp(-d*d*1.4)*random.uniform(.45,1.25)+85*math.exp(-d2*d2)*random.uniform(.4,1.2)
            if y<160: h=random.uniform(10,24)
            wx,wy=random.uniform(22,30),random.uniform(22,32)
            o=box(x,y,h/2,wx,wy,h,M); obs.append(o)
            if h>70 and random.random()<.6: obs.append(box(x,y,h+8,wx*.6,wy*.6,16,M)); 
            if h>110: obs.append(cyl(x,y,h+30,.7,36,M))
    gr=mat('suelo',(.035,.028,.06),.45); box(0,600,-.5,3000,1800,1,gr)
    # avenida y calles con farolas y tráfico
    far=mat('farola',(0,0,0),1,0,(1,.55,.22),0); roj=mat('rojo',(0,0,0),1,0,(1,.12,.2),0); bl=mat('blanco',(0,0,0),1,0,(1,.85,.7),0); lts=[(far,30),(roj,16),(bl,18)]
    for i in range(60):
        y=14+i*17
        for s_ in(-1,1): obs.append(box(s_*15,y,7.5,1.1,1.1,.6,far))
        for lane,mm in((-9,bl),(-5,bl),(5,roj),(9,roj)):
            if random.random()<.5: yy=y+random.uniform(-6,6); obs+= [box(lane-.8,yy,1,.7,.7,.5,mm),box(lane+.8,yy,1,.7,.7,.5,mm)]
    for iy in range(0,26,2):
        for i in range(-30,31):
            if abs(i)>1: obs.append(box(i*17,iy*40+50,7.5,.9,.9,.6,far))
    # colinas
    hill=mat('colina',(.05,.035,.10),1)
    for k in range(26):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=90,ring_count=45,location=(-1500+k*120+random.uniform(-40,40),1500+random.uniform(-60,260),-10)); o=bpy.context.object; o.scale=(random.uniform(260,460),120,random.uniform(95,185)); o.data.materials.append(hill); tx=bpy.data.textures.new('h','CLOUDS'); tx.noise_scale=.35; dm=o.modifiers.new('d','DISPLACE'); dm.texture=tx; dm.strength=.22; bpy.ops.object.shade_smooth()
    cam=bpy.data.cameras.new('c'); cam.lens=26; cam.clip_end=5000; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
    sc.render.resolution_x=int(PW*K); sc.render.resolution_y=int(PH*K)
    # seis pisos: altura e inclinación. La altura está exagerada a propósito para que cada piso tenga su ciudad
    for f,(zc,y,p) in enumerate([(5.5,-30,94),(15,-45,92),(30,-75,89),(52,-105,86),(84,-130,82),(128,-150,77)],1):
        if len(sys.argv)>5 and str(f) not in sys.argv[5]: continue
        co.location=(3,y,zc); co.rotation_euler=(math.radians(p),0,0)
        power.outputs[0].default_value=0
        for m,e in lts: setE(m,0)
        shot('v%d_dark'%f); power.outputs[0].default_value=4.5
        for m,e in lts: setE(m,e)
        shot('v%d_lit'%f)
