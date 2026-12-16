# Apagón · placas 3D de CINEMA S5 Laboratorio (Blender 5.3, bpy). Uso: python3 apagon.py fachada|ciudad escala muestras carpeta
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

if which=='fachada':
    W,H=44,34
    sun(1.5,(.62,.55,1),(math.radians(52),0,math.radians(-38)))
    br=mat('ladrillo',(.17,.10,.16)); N=br.node_tree; t=N.nodes.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value=1
    t.inputs['Color1'].default_value=(.20,.115,.17,1); t.inputs['Color2'].default_value=(.14,.08,.14,1); t.inputs['Mortar'].default_value=(.07,.05,.085,1)
    t.inputs['Brick Width'].default_value=.46; t.inputs['Row Height'].default_value=.17; t.inputs['Mortar Size'].default_value=.018
    g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeSeparateXYZ'); c=N.nodes.new('ShaderNodeCombineXYZ')
    N.links.new(g.outputs['Position'],s.inputs[0]); N.links.new(s.outputs[0],c.inputs[0]); N.links.new(s.outputs[2],c.inputs[1])
    N.links.new(c.outputs[0],t.inputs['Vector']); N.links.new(t.outputs['Color'],N.nodes['Principled BSDF'].inputs['Base Color'])
    st=mat('piedra',(.23,.19,.30),.7); dk=mat('oscuro',(.035,.028,.055),.5); me=mat('metal',(.16,.14,.2),.35,1)
    ne=[mat('vecA',(.10,.07,.15)),mat('vecB',(.075,.065,.14)),mat('vecC',(.12,.075,.13))]
    asf=mat('asfalto',(.05,.045,.07),.25); ace=mat('acera',(.14,.12,.18),.6)
    inter=mat('interior',(.30,.22,.20),.9); cur=mat('cortina',(.50,.36,.46),.95); pl=mat('planta',(.05,.12,.06))
    # --- edificio protagonista, muro por piezas para que las ventanas tengan hueco
    cols=[-3.4,0,3.4]; ww,wh=2.2,2.0; z0=4.4; fh=3.3
    xs=[-5.5]+[v for c_ in cols for v in (c_-ww/2,c_+ww/2)]+[5.5]
    for i in range(0,8,2): box((xs[i]+xs[i+1])/2,0,z0+3*fh,xs[i+1]-xs[i],.5,6*fh,br)
    for c_ in cols:
        for f in range(7):
            lo=z0 if f==0 else z0+(f-1)*fh+.75+wh; hi=z0+f*fh+.75 if f<6 else z0+6*fh
            box(c_,0,(lo+hi)/2,ww,.5,hi-lo,br)
    box(0,-.12,z0+6*fh+.35,11.5,.9,.7,st,.06); box(0,-.1,z0-.15,11.4,.8,.45,st,.05)
    for f in range(1,6): box(0,-.28,z0+f*fh+.04,11.1,.12,.12,st)
    lamps=[]; winM=[]
    warm=[(1,.62,.26),(1,.70,.36),(1,.54,.24),(.98,.74,.46)]
    k=0
    for f in range(5,-1,-1):
        for c_ in cols:
            z=z0+f*fh+.75; cz=z+wh/2
            box(c_,-.32,z-.07,ww+.35,.35,.14,st,.03); box(c_,-.28,z+wh+.1,ww+.25,.2,.2,st,.03)
            # marco y cruceta
            for dx in (-ww/2+.05,0,ww/2-.05): box(c_+dx,-.02,cz,.08,.1,wh,dk)
            for dz in (.05,wh*.62,wh-.05): box(c_,-.02,z+dz,ww,.1,.07,dk)
            # habitación
            box(c_,2.6,cz,ww+1.2,.1,wh+1,inter); box(c_-ww/2-.6,1.4,cz,.1,2.4,wh+1,inter); box(c_+ww/2+.6,1.4,cz,.1,2.4,wh+1,inter)
            box(c_,1.4,z-.5,ww+1.2,2.4,.1,inter); box(c_,1.4,z+wh+.5,ww+1.2,2.4,.1,inter)
            r=random.Random(k*7+3); v=k%6
            if v in(0,3,4):
                for sgn in(-1,1):
                    for q in range(5): cyl(c_+sgn*(ww/2-.08-q*.09),.45+.04*(q%2),cz,.06,wh+.2,cur)
            if v==1:
                for q in range(9): box(c_,.4,z+wh-.1-q*.11,ww-.1,.05,.03,cur)
            if v in(2,5):
                cyl(c_+.55,.9,z+.18,.16,.4,st)
                for q in range(9): o=box(c_+.55+r.uniform(-.35,.35),.9+r.uniform(-.2,.2),z+.75+r.uniform(-.3,.45),.09,.02,.5,pl); o.rotation_euler=(r.uniform(-.5,.5),r.uniform(-.8,.8),r.uniform(0,3))
            lm=mat('lamp%d'%k,(.8,.7,.6),.9,0,(1,.75,.45),0); cyl(c_+r.choice([-.5,.45,.0]),1.9,z+wh*.55,.24,.34,lm); winM.append(lm)
            lamps.append((area(c_,1.4,z+wh+.35,1.6,1.4,0,r.choice(warm),(0,0,0)),r.uniform(80,120)))
            lamps.append((area(c_,2.4,cz,1.8,1.6,0,r.choice(warm),(math.radians(-90),0,0)),r.uniform(16,24)))
            if r.random()<.33: box(c_+.55,-.55,z+.22,.8,.55,.5,me,.04)
            k+=1
    # escalera de incendios lateral, bajante, azotea
    cyl(5.2,-.4,14,.09,20,me); cyl(-5.2,-.4,14,.07,20,me)
    cyl(-2.9,2,z0+6*fh+3.1,1.25,2.2,mat('tanque',(.16,.10,.12)));
    bpy.ops.mesh.primitive_cone_add(radius1=1.4,depth=.8,location=(-2.9,2,z0+6*fh+4.6)); bpy.context.object.data.materials.append(dk)
    for dx,dy in((-1,-.8),(1,-.8),(-1,.8),(1,.8)): cyl(-2.9+dx*.8,2+dy,z0+6*fh+1.3,.07,2.2,me)
    box(2.6,2,z0+6*fh+1.4,2.6,2,2,ne[0]); cyl(3.4,2,z0+6*fh+4,.04,4,me); box(3.4,2,z0+6*fh+5.2,1.2,.04,.04,me)
    # planta baja
    box(0,.1,2,11,.5,4.0,ne[0]); door=mat('puerta',(.05,.03,.09),.4,0,(.55,.28,1),0)
    box(0,-.2,1.45,1.9,.12,2.6,door); box(0,-.5,3.0,3.2,1.2,.16,st,.03)
    for s_ in(-1,1): box(s_*3.6,-.18,1.75,2.7,.1,2.5,dk,.03); box(s_*1.25,-.3,1.5,.3,.3,3.0,st,.03)
    for q in range(12):
        for s_ in(-1,1): box(s_*3.6,-.25,.6+q*.21,2.6,.05,.05,me)
    doorL=area(0,-1.0,2.85,1.6,.8,0,(.62,.36,1),(0,0,0))
    # vecinos
    vec=[]; vL=[]
    def neigh(cx,w_,h_,M,nc):
        box(cx,.6,h_/2,w_,1.2,h_,M,.05); box(cx,.4,h_+.15,w_+.3,1.5,.3,st,.04)
        for fi in range(int((h_-4)/3.1)):
            for ci in range(nc):
                x=cx-w_/2+(ci+.5)*w_/nc; z=4.6+fi*3.1; col=random.choice([(1,.6,.27),(1,.68,.35),(.58,.34,1),(1,.55,.25)])
                on=random.random()<.42; m=mat('v',(.03,.025,.06),.2,0,col,0); box(x,-.02,z+.9,1.3,.1,1.7,m); box(x,-.05,z+.9,.06,.12,1.7,dk); box(x,-.1,z-.02,1.6,.25,.1,st)
                if on: vec.append((m,random.uniform(.5,1.0)))
    neigh(-10.9,9.6,17.6,ne[1],4); neigh(10.6,9.2,21,ne[2],4); neigh(-19.6,7,23,ne[0],3); neigh(19.2,7.4,14.5,ne[1],3)
    # calle, farolas, coches
    box(0,-3,.06,60,5.4,.16,ace); box(0,-12,-.05,60,14,.1,asf)
    for x in(-14.5,-7.4,7.4,14.5):
        cyl(x,-4,2.9,.07,5.8,dk); box(x+.0,-4,5.8,.9,.25,.12,dk,.03)
        m=mat('far',(.1,.1,.1),.5,0,(1,.62,.3),0); box(x,-4,5.7,.7,.2,.08,m); vec.append((m,7)); vL.append((area(x,-4,5.6,.7,.4,0,(1,.62,.32),(0,0,0)),260))
    for x,c_ in((-10.6,(.10,.06,.2)),(10.9,(.16,.05,.09))):
        M=mat('coche',c_,.25,.6); box(x,-5.5,.62,4.3,1.8,.6,M,.1); box(x-.1,-5.5,1.12,2.1,1.5,.5,dk,.07); box(x-.1,-5.5,1.39,1.9,1.45,.08,M,.03)
        for s_ in(-1.35,1.35): cyl(x+s_,-6.35,.36,.36,.3,dk,(math.pi/2,0,0))
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=W; co=bpy.data.objects.new('c',cam); co.location=(0,-60,H/2-2+0); co.rotation_euler=(math.radians(90),0,0); sc.collection.objects.link(co); sc.camera=co
    sc.render.resolution_x=int(W*K); sc.render.resolution_y=int(H*K)
    shot('f_dark')
    for L,e in lamps: L.energy=e
    for m in winM: setE(m,5)
    shot('f_18')
    for L,e in lamps: L.energy=0
    for m in winM: setE(m,0)
    for m,e in vec: setE(m,e)
    for L,e in vL: L.energy=e
    setE(door,.7); doorL.energy=120
    shot('f_calle')
else:
    sun(1.1,(.6,.52,1),(math.radians(58),0,math.radians(-50)))
    PW,PH=2400,1500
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
    # bruma
    cam=bpy.data.cameras.new('c'); cam.lens=34; cam.clip_end=5000; co=bpy.data.objects.new('c',cam); co.location=(0,-190,118); co.rotation_euler=(math.radians(83.5),0,0); sc.collection.objects.link(co); sc.camera=co; cam.shift_y=-.06
    sc.render.resolution_x=int(PW*K); sc.render.resolution_y=int(PH*K)
    shot('c_dark'); power.outputs[0].default_value=7
    for m,e in lts: setE(m,e)
    shot('c_lit')
    sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Raw'; sc.cycles.pixel_filter_type='BOX'; bg.inputs[1].default_value=0
    ids=[]
    for i in range(8):
        m=bpy.data.materials.new('id%d'%i); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=((i+1)/10,)*3+(1,); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); ids.append(m)
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        a=o.location.x/(o.location.y+190); d=max(0,min(7,int((a+.62)/1.24*8)))
        o.data.materials.clear(); o.data.materials.append(ids[d] if o in obs else ids[0])
    shot('c_id')
