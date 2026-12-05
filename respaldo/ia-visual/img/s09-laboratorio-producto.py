# IA Visual · Sesión 9 — Laboratorio de foto de producto (disco y pinza de freno genéricos, sin marca)
import bpy, math, sys, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "."
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True
sc.render.resolution_x=880; sc.render.resolution_y=1100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Base Contrast'

def mat(name, color, metal=0.0, rough=0.5, coat=0.0, aniso=0.0):
    m = bpy.data.materials.new(name); m.use_nodes=True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color,1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Anisotropic"].default_value = aniso
    return m
steel = mat("acero_mecanizado",(0.62,0.62,0.63),1,0.22,aniso=0.6)
cast  = mat("fundicion_gris",(0.16,0.16,0.17),0.8,0.55)
paint = mat("pintura_pinza",(0.55,0.06,0.04),0,0.32,coat=0.6)
pad   = mat("pastilla",(0.05,0.05,0.05),0,0.8)
bolt  = mat("tornillo_zincado",(0.7,0.68,0.6),1,0.3)

def add(o, m): o.data.materials.append(m); return o
# Disco
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.15, depth=0.028)
disc = add(bpy.context.object, steel); disc.name="disco"
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.075, depth=0.06, location=(0,0,0.02))
hat = bpy.context.object
for i in range(24):  # taladros
    a = i/24*2*math.pi; r = 0.105 + (0.018 if i%2 else 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0055, depth=0.1, location=(r*math.cos(a), r*math.sin(a),0))
    h=bpy.context.object
    mod=disc.modifiers.new("t%d"%i,'BOOLEAN'); mod.object=h; mod.operation='DIFFERENCE'; h.hide_render=True; h.hide_viewport=True
add(hat, cast); hat.name="campana"
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.03, depth=0.2, location=(0,0,0))
c = bpy.context.object; c.hide_render=True; c.hide_viewport=True
m=hat.modifiers.new("centro",'BOOLEAN'); m.object=c; m.operation='DIFFERENCE'
for i in range(5):
    a=i/5*2*math.pi
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.007, depth=0.2, location=(0.05*math.cos(a),0.05*math.sin(a),0))
    h=bpy.context.object; h.hide_render=True; h.hide_viewport=True
    m=hat.modifiers.new("e%d"%i,'BOOLEAN'); m.object=h; m.operation='DIFFERENCE'
bpy.ops.object.shade_smooth()
# Pinza: arco con curva
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0.142,0.0))
cal = bpy.context.object; cal.scale=(0.13,0.05,0.07)
bv=cal.modifiers.new("bisel",'BEVEL'); bv.width=0.012; bv.segments=5
sd=cal.modifiers.new("sub",'SUBSURF'); sd.levels=1
dm=cal.modifiers.new("curva",'SIMPLE_DEFORM'); dm.deform_method='BEND'; dm.angle=math.radians(-55); dm.deform_axis='Z'
add(cal,paint); cal.name="pinza"; bpy.ops.object.shade_smooth()
for x in (-0.04,0.04):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.009, depth=0.012, location=(x,0.16,0.04))
    add(bpy.context.object,bolt)
for z in (-0.021,0.021):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0.128,z)); p=bpy.context.object; p.scale=(0.1,0.035,0.012); add(p,pad)
grp = bpy.data.objects.new("pieza",None); sc.collection.objects.link(grp)
for o in list(sc.objects):
    if o is not grp and o.parent is None: o.parent=grp
grp.rotation_euler=(math.radians(68),0,math.radians(-28)); grp.location=(0,0,0.16)

# Fondo infinito (sweep)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0,0.6,0))
sw=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=30); bpy.ops.object.mode_set(mode='OBJECT')
for v in sw.data.vertices:
    y=v.co.y
    if y>0.2: v.co.z = (y-0.2)**2*1.2 if y<1.2 else 1.2+(y-1.2)*2.4
bpy.ops.object.shade_smooth()
swm = mat("fondo",(0.9,0.9,0.9),0,0.6); add(sw,swm)

cam_d=bpy.data.cameras.new("cam"); cam_d.lens=85
cam=bpy.data.objects.new("cam",cam_d); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(0.0,-1.55,0.62); cam.rotation_euler=(math.radians(76),0,0)
cam_d.dof.use_dof=True; cam_d.dof.focus_distance=1.62; cam_d.dof.aperture_fstop=8

def area(name, loc, size, energy, color=(1,1,1), shape='RECTANGLE', sy=None, target=(0,0,0.16)):
    d=bpy.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.shape=shape; d.size=size
    if sy: d.size_y=sy
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
    dirv=Vector(target)-Vector(loc); o.rotation_euler=dirv.to_track_quat('-Z','Y').to_euler(); return o
def clear():
    for o in [o for o in sc.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
def world(v):
    w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[1].default_value=v; sc.world=w

looks = {}
def look_mala():   # flash de cámara: una luz dura frontal
    clear(); world(0.05); swm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.55,0.5,0.42,1)
    d=bpy.data.lights.new("flash",'POINT'); d.energy=60; d.shadow_soft_size=0.01
    o=bpy.data.objects.new("flash",d); sc.collection.objects.link(o); o.location=(0.05,-1.4,0.7)
def look_catalogo():  # fondo blanco + softbox cenital + 2 strips laterales (gradiente en el metal)
    clear(); world(0.25); swm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.92,0.92,0.92,1)
    sc.view_settings.exposure=-0.3
    area("cenital",(0,-0.2,1.4),1.4,90)
    area("strip_izq",(-0.9,-0.3,0.4),0.15,55,sy=1.2)
    area("strip_der",(0.9,-0.3,0.4),0.15,55,sy=1.2)
    area("fondo",(0,1.0,0.6),1.5,70,target=(0,1.6,0.9))
def look_heroe():  # low-key: fondo oscuro, dos contras en strip y un toque cálido
    clear(); world(0.0); swm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.03,0.03,0.035,1)
    sc.view_settings.exposure=0.0
    swm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.95
    area("contra_izq",(-0.75,0.05,0.35),0.1,45,color=(0.85,0.92,1),sy=0.9)
    area("contra_der",(0.75,0.05,0.35),0.1,45,color=(0.85,0.92,1),sy=0.9)
    area("clave",(-0.5,-0.9,0.9),0.5,18,color=(1,0.82,0.6))
for nombre,f in (("catalogo",look_catalogo),("heroe",look_heroe)):
    f(); sc.render.filepath=os.path.join(OUT,"s09-%s.png"%nombre); bpy.ops.render.render(write_still=True)
print("OK")
