# CINEMA S6 Ejercicios · Aparcamiento de 18 plazas (Blender 5.3, bpy)
# Uso: python3 nave.py tex|bake|glb|agua|vinetas [escala]   · eje del pasillo = +Y (en glTF, -Z)
import bpy, math, sys, random
from mathutils import Vector
MODE=sys.argv[1]; K=float(sys.argv[2]) if len(sys.argv)>2 else 1
random.seed(18)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; R=sc.render; R.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; R.image_settings.file_format='PNG'
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.045,.028,.12,1); bg.inputs[1].default_value=.35
AIS,DEP,BW,Y0,H=3.2,5.0,2.6,1.2,2.9
WX=AIS+DEP+.2; YB=Y0+BW*9+.6; YF=-11; FH=7.4
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c)
def mat(n,c,r=.8,m=0,e=None,s=0,noise=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*e,1); b.inputs['Emission Strength'].default_value=s
    if noise:
        tc=nt.nodes.new('ShaderNodeTexCoord'); t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.62
        r2=nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.3; r2.color_ramp.elements[1].position=.72
        r2.color_ramp.elements[0].color=(*[x*.55 for x in c],1); r2.color_ramp.elements[1].color=(*[min(1,x*1.35) for x in c],1)
        nt.links.new(tc.outputs['Object'],t.inputs['Vector']); nt.links.new(t.outputs['Fac'],r2.inputs[0]); nt.links.new(r2.outputs[0],b.inputs['Base Color'])
    return M
suelo=mat('suelo',lin('6a6378'),.55,noise=.7); asf=mat('asfalto',lin('4a4556'),.7,noise=1.6)
horm=mat('hormigon',lin('8d869c'),.85,noise=.9); techo=mat('techo',lin('7a7388'),.9,noise=.6)
viol=mat('violeta',lin('6d28d9'),.6); pint=mat('pintura',lin('d8ccff'),.6); amb=mat('ambar',lin('ffc46b'),.6)
fach=mat('fachada',lin('5a4f70'),.8,noise=.8); osc=mat('oscuro',lin('1c1628'),.5); tub=mat('tuberia',lin('9a6bff'),.4)
neonM=mat('neon',(0,0,0),e=lin('9b5cff'),s=7); neon2=mat('neon2',(0,0,0),e=lin('ffc46b'),s=5)
lampM=mat('lampara',(0,0,0),e=lin('e6dcff'),s=9); ledM=mat('led',(0,0,0),e=lin('7cffb2'),s=4)
G={k:[] for k in 'suelo fachada fondo nave techo lamp led barrera coche'.split()}
def box(g,cx,cy,cz,sx,sy,sz,M,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz)); o=bpy.context.object; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=True,scale=True); o.data.materials.append(M)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; bpy.ops.object.modifier_apply(modifier='b')
    G[g].append(o); return o
def quad(g,vs,M):
    me=bpy.data.meshes.new('q'); me.from_pydata(vs,[],[tuple(range(i,i+4)) for i in range(0,len(vs),4)]); o=bpy.data.objects.new('q',me); sc.collection.objects.link(o); me.materials.append(M); G[g].append(o); return o
def cyl(g,p,r,h,M,rot,v=10):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=p,rotation=rot,vertices=v); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True); o.data.materials.append(M); G[g].append(o); return o
font=bpy.data.fonts.load('stencil.ttf')
deco=[]
def text(t,p,size,M,rot=(0,0,0),ext=0,sp=1):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=font; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.space_character=sp
    o=bpy.data.objects.new('t',c); o.location=p; o.rotation_euler=rot; sc.collection.objects.link(o); c.materials.append(M); deco.append(o); return o
def paint(cx,cy,sx,sy,M=pint,z=.004):
    o=quad('suelo',[(cx-sx/2,cy-sy/2,z),(cx+sx/2,cy-sy/2,z),(cx+sx/2,cy+sy/2,z),(cx-sx/2,cy+sy/2,z)],M); G['suelo'].remove(o); deco.append(o)
# --- suelo y pintura
quad('suelo',[(-WX,0,0),(WX,0,0),(WX,YB,0),(-WX,YB,0),(-WX,YF,-.0),(WX,YF,0),(WX,0,0),(-WX,0,0)],suelo)
G['suelo'][0].data.materials.append(asf); G['suelo'][0].data.polygons[1].material_index=1
for s in (-1,1):
    for i in range(10): paint(s*(AIS+DEP/2),Y0+BW*i,DEP,.1)
    paint(s*(AIS+.05),Y0+BW*4.5,.1,BW*9)
    for i in range(9):
        n=(2*i+1) if s<0 else (2*i+2)
        text(f'{n:02d}',(s*(AIS+1.25),Y0+BW*(i+.5),.006),1.75,pint,(0,0,0))
        box('nave',s*(WX-.75),Y0+BW*(i+.5),.06,.16,1.7,.12,amb,.02)
for y in (4,11,18): # flechas
    paint(0,y,.18,1.7,pint); me=quad('suelo',[(-.5,y+.8,.004),(.5,y+.8,.004),(.02,y+1.8,.004),(-.02,y+1.8,.004)],pint); G['suelo'].remove(me); deco.append(me)
paint(0,-.55,2*AIS,.35,amb)
# --- fachada con hueco (plano) y rótulo
HX,HZ=AIS+.4,2.55
def fq(a,b,c,d): return [(a,0,b),(c,0,b),(c,0,d),(a,0,d)]
quad('fachada',fq(-WX,0,-HX,FH)+fq(HX,0,WX,FH)+fq(-HX,HZ,HX,FH),fach)
fd=[]
def fbox(*a):
    o=box('fachada',*a); G['fachada'].remove(o); deco.append(o); return o
fbox(0,-.02,HZ+.16,2*HX+.5,.06,.3,viol)
for i in range(12): fbox(-HX+.3+i*.6,-.05,HZ+.16,.28,.02,.3,osc)
for s in (-1,1):
    fbox(s*(HX+.12),-.02,HZ/2,.24,.06,HZ,viol)
    for z in (1.2,3.6,6.0): fbox(s*6.3,-.01,z,3.6,.02,.05,osc)
text('NATURAL',(0,-.14,5.75),2.15,neonM,(math.pi/2,0,0),.03,1.06); text('LIFE RP',(0,-.14,4.05),2.15,neonM,(math.pi/2,0,0),.03,1.06)
text('18 PLAZAS',(5.95,-.06,2.55),.86,neon2,(math.pi/2,0,0),.02,1.08); text('LIBRE',(5.95,-.06,1.75),.62,mat('ledv',(0,0,0),e=lin('7cffb2'),s=4),(math.pi/2,0,0),.02,1.1)
text('ROL SERIO',(-5.95,-.06,2.55),.86,pint,(math.pi/2,0,0),.01,1.08); text('GRATIS',(-5.95,-.06,1.75),.62,pint,(math.pi/2,0,0),.01,1.1)
# --- fondo
quad('fondo',[(-WX,YB,0),(WX,YB,0),(WX,YB,H),(-WX,YB,H)],viol)
for t,x,sz in (('18',0,2.9),): text(t,(x,YB-.02,1.42),sz,pint,(math.pi/2,0,0))
text('NATURAL LIFE RP',(-5.2,YB-.02,1.75),.95,pint,(math.pi/2,0,0)); text('BETA ABIERTA',(5.2,YB-.02,1.75),.95,pint,(math.pi/2,0,0))
text('ROL SERIO · CAOS CONTROLADO',(-5.2,YB-.02,1.0),.42,pint,(math.pi/2,0,0)); text('GRATIS · SIN PAY TO WIN',(5.2,YB-.02,1.0),.42,pint,(math.pi/2,0,0))
# --- nave: paredes, zócalo violeta, columnas, máquina
for s in (-1,1):
    x=s*WX; v=[(x,0,0),(x,YB,0),(x,YB,H),(x,0,H)]; quad('nave',v if s<0 else v[::-1],horm)
    x=s*(WX-.01); v=[(x,0,.0),(x,YB,.0),(x,YB,1.05),(x,0,1.05)]; quad('nave',v if s<0 else v[::-1],viol)
    x=s*(WX-.02); v=[(x,0,1.05),(x,YB,1.05),(x,YB,1.15),(x,0,1.15)]; quad('nave',v if s<0 else v[::-1],pint)
    for k in (0,3,6,9):
        y=Y0+BW*k; box('nave',s*(AIS+.75),y,H/2,.42,.42,H,horm,.03); box('nave',s*(AIS+.75),y,.55,.46,.46,1.1,amb if k in(0,) else viol,.03)
quad('nave',[(HX,.03,0),(WX,.03,0),(WX,.03,H),(HX,.03,H)][::-1],horm); quad('nave',[(-WX,.03,0),(-HX,.03,0),(-HX,.03,H),(-WX,.03,H)][::-1],horm)
box('nave',2.75,-1.6,.6,.45,.4,1.2,osc,.05); box('nave',2.75,-1.82,.95,.3,.05,.28,ledM); box('nave',2.75,-1.6,1.24,.52,.48,.08,viol,.02)
# --- techo
quad('techo',[(-WX,0,H),(-WX,YB,H),(WX,YB,H),(WX,0,H)],techo)
for k in range(4): box('techo',0,Y0+BW*3*k,H-.16,2*WX,.34,.32,horm)
cyl('techo',(-2.5,YB/2,H-.42),.07,YB,tub,(math.pi/2,0,0)); cyl('techo',(-2.25,YB/2,H-.40),.045,YB,osc,(math.pi/2,0,0)); cyl('techo',(2.5,YB/2,H-.42),.07,YB,tub,(math.pi/2,0,0))
for i in range(9):
    y=Y0+BW*(i+.5)
    for s in (-1,1):
        box('lamp',s*1.35,y,H-.1,1.9,.1,.06,lampM); box('techo',s*1.35,y,H-.045,2.0,.2,.07,osc)
        box('led',s*(AIS+.15),y,H-.45,.16,.16,.1,ledM)
        A=bpy.data.lights.new('a','AREA'); A.shape='RECTANGLE'; A.size=2.6; A.size_y=.35; A.energy=62; A.color=(.86,.80,1)
        o=bpy.data.objects.new('a',A); o.location=(s*2.6,y,H-.2); sc.collection.objects.link(o)
        A=bpy.data.lights.new('l','POINT'); A.energy=2.2; A.color=(.25,1,.5); A.shadow_soft_size=.06
        o=bpy.data.objects.new('l',A); o.location=(s*(AIS+.15),y,H-.6); sc.collection.objects.link(o)
# --- barrera (origen en el eje)
box('barrera',2.45-2.75,-1.1,1.02,4.9,.07,.13,pint,.02)
for i in range(6): box('barrera',1.6-i*.8,-1.1,1.02,.4,.076,.136,viol)
box('nave',2.75,-1.1,.55,.3,.34,1.1,viol,.04)
# --- coche propio: carrocería por secciones
def loft(secs,M,g='coche',n=16,p=3.2):
    vs=[];fs=[]
    for (y,hw,z0,z1) in secs:
        for k in range(n):
            a=2*math.pi*(k+.5)/n; c,s=math.cos(a),math.sin(a)
            vs.append((hw*math.copysign(abs(c)**(2/p),c),y,(z0+z1)/2+(z1-z0)/2*math.copysign(abs(s)**(2/p),s)))
    m=len(secs)
    for i in range(m-1):
        for k in range(n):
            a=i*n+k;b=i*n+(k+1)%n; fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range((m-1)*n,m*n)))
    me=bpy.data.meshes.new('l'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('l',me); sc.collection.objects.link(o); me.materials.append(M)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    for q in me.polygons: q.use_smooth=True
    o.select_set(False); G[g].append(o); return o
CX,CY=40,0
if True:
    n0=len(G['coche']); cp=mat('chapa',lin('cdbcff'),.3); gl=mat('luna',lin('0d0a18'),.12); go=mat('goma',lin('100d16'),.8); fr=mat('faro',(0,0,0),e=lin('fff3dc'),s=1.2); pi=mat('piloto',(0,0,0),e=lin('ff2f55'),s=1.2)
    loft([(2.22,.62,.34,.60),(2.14,.80,.27,.68),(1.7,.89,.22,.77),(.9,.92,.2,.86),(-.4,.93,.2,.90),(-1.5,.92,.21,.92),(-2.05,.86,.27,.90),(-2.2,.74,.38,.82)],cp)
    loft([(.98,.70,.80,.86),(.45,.70,.80,1.17),(-.1,.665,.80,1.33),(-.75,.65,.80,1.34),(-1.3,.67,.82,1.2),(-1.85,.72,.84,.92)],gl)
    loft([(.12,.60,1.2,1.335),(-.1,.61,1.2,1.352),(-.75,.60,1.2,1.362),(-1.0,.58,1.2,1.33)],cp)
    for sx in(-1,1):
        for y in(1.38,-1.38): cyl('coche',(sx*.83,y,.33),.33,.24,go,(0,math.pi/2,0),18); cyl('coche',(sx*.955,y,.33),.19,.03,cp,(0,math.pi/2,0),12)
        box('coche',sx*.55,2.17,.56,.34,.12,.09,fr,.02); box('coche',sx*.52,-2.17,.68,.4,.1,.08,pi,.02); box('coche',sx*.98,.55,.92,.18,.12,.1,cp,.03)
    for o in G['coche'][n0:]: o.location.x+=CX; o.location.y+=CY
def join(g):
    bpy.ops.object.select_all(action='DESELECT')
    for o in G[g]: o.select_set(True)
    bpy.context.view_layer.objects.active=G[g][0]; bpy.ops.object.join(); o=bpy.context.object; o.name=g; o.data.name=g; G[g]=[o]; return o
for g in G: join(g)
def L(t,loc,e,c,rot,sx,sy):
    A=bpy.data.lights.new('x',t); A.energy=e; A.color=c
    if t=='AREA': A.shape='RECTANGLE'; A.size=sx; A.size_y=sy
    o=bpy.data.objects.new('x',A); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); return o
# luz del coche (estudio aparte) y farola exterior fría
L('AREA',(CX,CY,4),170,(.88,.82,1),(0,0,0),5,6)
L('AREA',(0,-7,8),260,(.30,.20,.9),(math.radians(20),0,0),10,3)
coche=G['coche'][0]
def hide_cam(names):
    for o in sc.objects: o.visible_camera=True
    for g in names: G[g][0].visible_camera=False
def render(p,rx,ry,spp): R.resolution_x,R.resolution_y=int(rx*K),int(ry*K); sc.cycles.samples=spp; R.filepath=p; bpy.ops.render.render(write_still=True)
def cam(loc,rot,ortho=None,vfov=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); sc.camera=o
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    if vfov: c.sensor_fit='VERTICAL'; c.angle_y=vfov
    c.clip_start=.02; return o
def look(loc,tgt,vfov): return cam(loc,(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(),None,vfov)
if MODE=='tex':
    LEN=YB-YF
    hide_cam(['nave','techo','lamp','led','barrera','fachada','fondo'])
    for o in deco:
        if o.type=='FONT' and abs(o.rotation_euler.x)>.1 or o.location.z>.1 or (o.type=='MESH' and o.data.vertices and max(v.co.z for v in o.data.vertices)>.1): o.visible_camera=False
    cam((0,(YB+YF)/2,2.0),(0,0,0),ortho=LEN); render('tex/suelo.png',2400*2*WX/LEN,2400,96)
    hide_cam([]); 
    G['barrera'][0].visible_camera=False; G['nave'][0].visible_camera=False
    cam((0,-3,FH/2),(math.pi/2,0,0),ortho=2*WX); render('tex/fachada.png',1536,1536*FH/(2*WX),128)
    for g in ('nave','techo','lamp','led'): G[g][0].visible_camera=False
    cam((0,YB-1,H/2),(math.pi/2,0,0),ortho=2*WX); render('tex/fondo.png',1536,1536*H/(2*WX),96)
if MODE in('bake','glb'):
    P={}
    # uv planares
    for g,f in (('suelo',lambda v:((v.x+WX)/(2*WX),(v.y-YF)/(YB-YF))),('fachada',lambda v:((v.x+WX)/(2*WX),v.z/FH)),('fondo',lambda v:((v.x+WX)/(2*WX),v.z/H))):
        me=G[g][0].data; uv=me.uv_layers.active or me.uv_layers.new()
        for l in me.loops: uv.data[l.index].uv=f(me.vertices[l.vertex_index].co)
    # atlas nave+techo compartido
    bpy.ops.object.select_all(action='DESELECT')
    for g in('nave','techo'): G[g][0].select_set(True)
    bpy.context.view_layer.objects.active=G['nave'][0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002,area_weight=0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT'); coche.select_set(True); bpy.context.view_layer.objects.active=coche
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
if MODE=='bake':
    R.bake.margin=6; R.bake.use_clear=True
    def bake(gs,name,res,spp):
        img=bpy.data.images.new(name,int(res*K),int(res*K)); 
        for g in gs:
            for s in G[g][0].material_slots:
                nt=s.material.node_tree; t=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); t.name='BK'; t.image=img; nt.nodes.active=t
        bpy.ops.object.select_all(action='DESELECT')
        for g in gs: G[g][0].select_set(True)
        bpy.context.view_layer.objects.active=G[gs[0]][0]; sc.cycles.samples=spp
        bpy.ops.object.bake(type='COMBINED'); img.filepath_raw=f'tex/{name}.png'; img.file_format='PNG'; img.save()
    bake(['nave','techo'],'nave',2048,160); bake(['coche'],'coche',768,128)
if MODE=='glb':
    coche.location=(0,0,0)
    for v in coche.data.vertices: v.co.x-=CX+0; 
    # origen real del coche
    xs=[v.co.x for v in coche.data.vertices]; m=(max(xs)+min(xs))/2
    for v in coche.data.vertices: v.co.x-=m
    ys=[v.co.y for v in coche.data.vertices]; print('coche',min(xs),max(xs),min(ys),max(ys))
    b=G['barrera'][0]
    for v in b.data.vertices: v.co=b.matrix_world@v.co
    b.matrix_world.identity(); 
    for v in b.data.vertices: v.co-=Vector((2.75,-1.1,1.02))
    b.location=(2.75,-1.1,1.02)
    M1={g:bpy.data.materials.new('m_'+g) for g in G}
    bpy.ops.object.select_all(action='DESELECT')
    for g in G:
        o=G[g][0]; o.data.materials.clear() if g!='barrera' else None
        if g!='barrera': o.data.materials.append(M1[g]); [setattr(p,'material_index',0) for p in o.data.polygons]
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath='nave_raw.glb',use_selection=True,export_apply=True,export_normals=False,export_materials='EXPORT',export_animations=False,export_cameras=False,export_lights=False)
    print({g:(len(G[g][0].data.polygons)) for g in G})
if MODE in('agua','vinetas'):
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
def place_car(x,y,rz): coche.location=(x-CX if rz==0 else 0,0,0)
if MODE=='agua':
    asf.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45
    h,vf=.7,math.radians(60)
    cam((0,-14,h),(math.pi/2,0,0),None,vf); render('shots/real.png',1800,900,128)
    G['suelo'][0].visible_camera=False
    for o in deco:
        if o.type=='FONT' and abs(o.rotation_euler.x)<.1 or (o.type=='MESH' and max(v.co.z for v in o.data.vertices)<.1): o.visible_camera=False
    cam((0,-14,-h),(math.pi/2,0,0),None,vf); render('shots/espejo.png',1800,900,128)
if MODE=='vinetas':
    b=G['barrera'][0]
    look((0,-9.4,1.5),(0,6,2.9),math.radians(62)); render('shots/v1.png',900,1125,72)
    b.hide_render=True
    look((.6,6.2,1.55),(-.4,18,1.3),math.radians(62)); render('shots/v2.png',900,1125,72)
    look((-.3,17.6,1.5),(0,25,1.45),math.radians(62)); render('shots/v3.png',900,1125,72)
    G['techo'][0].hide_render=True; G['lamp'][0].hide_render=True; G['led'][0].hide_render=True
    look((0,-11.5,25),(0,12.0,0),math.radians(50)); render('shots/v4.png',900,1125,72)
