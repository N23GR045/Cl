# Maratón IA Visual 2026-12-10 · Bloque 3 — Edición sin re-generar y de-slop (base: laboratorio del bloque 1)
# Blender 5.x por bpy, Cycles CPU. Uso: python3 lab.py OUTDIR escena [esquema]
import bpy, math, sys, os
from mathutils import Vector
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
VAR=sys.argv[2]; PIEZA='disco'; ESQ='receta'

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.samples=int(os.environ.get('SAMP','64')); s.cycles.use_denoising=True
    s.render.resolution_x=1200; s.render.resolution_y=900; s.render.resolution_percentage=int(os.environ.get('PCT','100'))
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(0.004,0.004,0.005,1)
    return s

def mat(name,col,metal=0.0,rough=0.5,rings=False,noise=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if rings:  # marcas de torno concéntricas: anillos que modulan la rugosidad
        tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.wave_type='RINGS'; wv.rings_direction='Z'
        wv.inputs['Scale'].default_value=220; wv.inputs['Distortion'].default_value=0.6
        nt.links.new(tc.outputs['Object'],wv.inputs['Vector'])
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=rough-0.12; mr.inputs[4].default_value=rough+0.12
        nt.links.new(wv.outputs['Fac'],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
        bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=0.015
        nt.links.new(wv.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs[0],b.inputs['Normal'])
    if noise:
        tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=400
        nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=noise
        nt.links.new(nz.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs[0],b.inputs['Normal'])
    return m

def setmat(o,m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0

def cyl(r,d,loc=(0,0,0),v=96,name='c'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,vertices=v); o=bpy.context.object; o.name=name; return o

def cut(a,b):
    md=a.modifiers.new('b','BOOLEAN'); md.object=b; md.operation='DIFFERENCE'; md.solver='EXACT'
    bpy.context.view_layer.objects.active=a; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(b)

def union(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); return objs[0]

def smooth(o,bev=0.0008):
    md=o.modifiers.new('bv','BEVEL'); md.width=bev; md.segments=2; md.limit_method='ANGLE'
    o.data.shade_auto_smooth() if hasattr(o.data,'shade_auto_smooth') else None
    bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_auto_smooth()

def disco():
    acero=mat('friccion',(0.55,0.55,0.56),1,0.32,rings=True)
    fundicion=mat('fundicion',(0.16,0.15,0.15),0.6,0.75,noise=0.25)
    sombrero=mat('sombrero',(0.2,0.19,0.18),0.5,0.6,noise=0.15)
    parts=[]
    for z in (0.0105,-0.0105):
        r=cyl(0.15,0.009,(0,0,z)); cut(r,cyl(0.088,0.05,(0,0,z))); setmat(r,acero); parts.append(r)
    for i in range(36):
        a=i/36*2*math.pi
        bpy.ops.mesh.primitive_cube_add(size=1,location=(math.cos(a)*0.119,math.sin(a)*0.119,0),rotation=(0,0,a))
        v=bpy.context.object; v.scale=(0.06,0.005,0.0125); bpy.ops.object.transform_apply(scale=True); setmat(v,fundicion); parts.append(v)
    d=union(parts)
    h=cyl(0.09,0.012,(0,0,0.021)); hw=cyl(0.084,0.045,(0,0,0.04)); h2=cyl(0.084,0.004,(0,0,0.058))
    hat=union([h,hw,h2]); cut(hat,cyl(0.034,0.2,(0,0,0.03)))
    for i in range(5):
        a=i/5*2*math.pi; cut(hat,cyl(0.0075,0.2,(math.cos(a)*0.055,math.sin(a)*0.055,0.05),v=32))
    setmat(hat,sombrero)
    d=union([d,hat]); smooth(d)
    d.rotation_euler=(math.radians(90),0,math.radians(-28)); d.location=(0,0,0.15)
    return d,(0,0,0.15),0.6

def bujia():
    cer=mat('ceramica',(0.86,0.85,0.82),0,0.18); ac=mat('acero',(0.75,0.75,0.77),1,0.28,noise=0.05)
    nq=mat('niquel',(0.62,0.6,0.58),1,0.4); cu=mat('cobre',(0.85,0.45,0.25),1,0.3)
    p=[]
    t=cyl(0.0035,0.012,(0,0,0.094),48); setmat(t,ac); p.append(t)
    for k in range(5):
        r=cyl(0.0058,0.004,(0,0,0.083-k*0.0055),64); setmat(r,cer); p.append(r)
        g=cyl(0.0052,0.0016,(0,0,0.0802-k*0.0055),64); setmat(g,cer); p.append(g)
    i=cyl(0.0068,0.022,(0,0,0.048),64); setmat(i,cer); p.append(i)
    n=cyl(0.0105,0.011,(0,0,0.031),6); setmat(n,ac); p.append(n)
    w=cyl(0.0085,0.004,(0,0,0.0235),64); setmat(w,cu); p.append(w)
    for k in range(14):
        th=cyl(0.0068,0.0011,(0,0,0.020-k*0.0013),48); setmat(th,nq); p.append(th)
        c=cyl(0.006,0.0003,(0,0,0.0194-k*0.0013),48); setmat(c,nq); p.append(c)
    e=cyl(0.0009,0.004,(0,0,0.0005),16); setmat(e,cu); p.append(e)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0.0042,0,-0.002)); el=bpy.context.object; el.scale=(0.0014,0.002,0.005); bpy.ops.object.transform_apply(scale=True); setmat(el,nq); p.append(el)
    b=union(p); smooth(b,0.0002); bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
    b.rotation_euler=(0,math.radians(90),math.radians(28)); b.location=(0,0,0.0106)
    b.data.update()
    return b,(0,0,0.01),0.16

def pastilla():
    ac=mat('placa',(0.08,0.08,0.085),0.8,0.45,noise=0.1); fr=mat('ferodo',(0.12,0.11,0.105),0,0.9,noise=0.6)
    bpy.ops.mesh.primitive_cube_add(size=1); pl=bpy.context.object; pl.scale=(0.13,0.055,0.005); bpy.ops.object.transform_apply(scale=True)
    md=pl.modifiers.new('bv','BEVEL'); md.width=0.012; md.segments=6; md.affect='EDGES'; bpy.ops.object.modifier_apply(modifier='bv')
    setmat(pl,ac)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.002,0.009)); f=bpy.context.object; f.scale=(0.112,0.045,0.013); bpy.ops.object.transform_apply(scale=True)
    md=f.modifiers.new('bv','BEVEL'); md.width=0.006; md.segments=4; bpy.ops.object.modifier_apply(modifier='bv')
    cut(f,_ranura())
    setmat(f,fr)
    b=union([pl,f]); smooth(b,0.0006); bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
    b.rotation_euler=(0,0,math.radians(18)); b.location=(0,0,0.0091)
    return b,(0,0,0.01),0.24

def _ranura():
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.002,0.016)); r=bpy.context.object; r.scale=(0.004,0.06,0.01); bpy.ops.object.transform_apply(scale=True); return r

def mesa():
    bpy.ops.mesh.primitive_plane_add(size=6); f=bpy.context.object
    f.data.materials.append(mat('mesa',(0.03,0.03,0.032),0,0.55,noise=0.08))
    # curva de fondo (ciclorama)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0,depth=6,location=(0,1.6,1.0),rotation=(0,math.radians(90),0),vertices=128)
    c=bpy.context.object; c.data.materials.append(mat('fondo',(0.025,0.025,0.028),0,0.7))

def luz(name,loc,mira,w,h,energia,temp=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name=name
    l.data.shape='RECTANGLE'; l.data.size=w; l.data.size_y=h; l.data.energy=energia*float(os.environ.get('EXPO','0.12')); l.data.color=temp
    l.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return l

def bandera(loc,mira,w,h):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc); p=bpy.context.object; p.scale=(w,h,1)
    p.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('Z','Y').to_euler()
    p.data.materials.append(mat('negro',(0.0,0.0,0.0),0,1)); return p

def camara(objetivo,dist,focal=100):
    cam_loc=Vector(objetivo)+Vector((0,-1,0.32)).normalized()*dist
    bpy.ops.object.camera_add(location=cam_loc); c=bpy.context.object; c.data.lens=focal
    c.rotation_euler=(Vector(objetivo)-cam_loc).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=c

def esquema(e,t,s):
    k=s/0.6  # escala de distancias según la pieza
    T=Vector(t)
    def P(x,y,z): return tuple(T+Vector((x,y,z))*k)
    if e in('plano','todos'):
        luz('frontal',P(0,-1.4,0.5),t,0.4*k,0.4*k,60*k*k)
    if e in('franja','receta','todos'):
        luz('franja',P(-0.75,-0.35,0.25),t,0.12*k,1.0*k,55*k*k,(1,0.97,0.93))
    if e in('rim','receta','todos'):
        luz('rim_d',P(0.55,0.75,0.35),t,0.08*k,0.8*k,70*k*k,(0.92,0.96,1))
        luz('rim_i',P(-0.5,0.8,0.5),t,0.08*k,0.6*k,35*k*k,(0.92,0.96,1))
    if e in('receta',):
        luz('cenital',P(0,0.15,1.1),t,0.9*k,0.3*k,25*k*k)
        bandera(P(0.6,-0.45,0.2),t,0.5*k,0.9*k)


def oxido(m,fuerza=1.0):
    """De-slop: óxido real en el borde exterior de la pista y polvo de freno (no ensucia el centro)."""
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord')
    vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='MULTIPLY'; vm.inputs[1].default_value=(1,1,0)
    ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'
    nt.links.new(tc.outputs['Object'],vm.inputs[0]); nt.links.new(vm.outputs[0],ln.inputs[0])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0.128; mr.inputs[2].default_value=0.1495
    nt.links.new(ln.outputs['Value'],mr.inputs[0])
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60; nz.inputs['Detail'].default_value=8
    nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
    ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'
    nt.links.new(mr.outputs[0],ml.inputs[0]); nt.links.new(nz.outputs['Fac'],ml.inputs[1])
    cr=nt.nodes.new('ShaderNodeMath'); cr.operation='MULTIPLY_ADD'; cr.inputs[1].default_value=1.6*fuerza; cr.inputs[2].default_value=-0.25; cr.use_clamp=True
    nt.links.new(ml.outputs[0],cr.inputs[0])
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'
    mix.inputs[6].default_value=(*b.inputs['Base Color'].default_value[:3],1); mix.inputs[7].default_value=(0.23,0.085,0.03,1)
    nt.links.new(cr.outputs[0],mix.inputs[0]); nt.links.new(mix.outputs[2],b.inputs['Base Color'])
    # el óxido no es metal ni brilla
    mm=nt.nodes.new('ShaderNodeMapRange'); mm.inputs[3].default_value=1.0; mm.inputs[4].default_value=0.1
    nt.links.new(cr.outputs[0],mm.inputs[0]); nt.links.new(mm.outputs[0],b.inputs['Metallic'])
    # polvo de freno: velo mate muy suave en todo
    rg=b.inputs['Roughness']
    if not rg.is_linked: rg.default_value=min(1,rg.default_value+0.06)

def mascara(obj,objetivo):
    s=bpy.context.scene; s.cycles.samples=4; s.cycles.use_denoising=False; s.render.filter_size=0.01
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    s.world.node_tree.nodes['Background'].inputs[1].default_value=0
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        for i,m in enumerate(o.data.materials):
            em=bpy.data.materials.new('em'); em.use_nodes=True; nt=em.node_tree; nt.nodes.clear()
            e=nt.nodes.new('ShaderNodeEmission'); out=nt.nodes.new('ShaderNodeOutputMaterial')
            v=1.0 if (o==obj and m.name==objetivo) else 0.0
            e.inputs[0].default_value=(v,v,v,1); nt.links.new(e.outputs[0],out.inputs[0]); o.data.materials[i]=em

s=reset(); mesa()
obj,t,sz=disco()
cam=camara(t,1.45,100)
esquema(ESQ,t,sz)
M={m.name:m for m in obj.data.materials}
if VAR in('hub','regen'):   # el cambio pedido: sombrero en antracita satinada
    b=M['sombrero'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.035,0.036,0.04,1); b.inputs['Roughness'].default_value=0.42
if VAR=='regen':           # lo que hace un modelo al re-generar: deriva de semilla, luz y encuadre
    s.cycles.seed=7
    for l in bpy.data.objects:
        if l.type=='LIGHT' and l.name=='franja': l.location.z+=0.06; l.data.energy*=1.25
    c=bpy.context.scene.camera; c.data.lens=94; c.location.x+=0.025
if VAR=='desloped':
    oxido(M['friccion'],2.4)
if VAR=='mask_hub': mascara(obj,'sombrero')
if VAR=='mask_pista': mascara(obj,'friccion')
s.render.filepath=os.path.join(OUT,f'{VAR}.png'); bpy.ops.render.render(write_still=True)
print('OK',s.render.filepath)
