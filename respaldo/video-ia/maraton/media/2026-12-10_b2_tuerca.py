# «Tuerca», presentador original de Averías Comunes — Maratón Vídeo IA 2026-12-10 · Bloque 2
# Uso: python3 tuerca.py giro <salida>     → hoja de giro (4 vistas, EEVEE)
#      python3 tuerca.py entrada <salida>  → animatic de entrada con caída, aplastamiento, rebote y tambaleo (4 s, Workbench)
import bpy, math, sys
from mathutils import Vector

modo = sys.argv[1] if len(sys.argv) > 1 else "giro"
out = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/work/b2/tuerca/"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
W = sc.world = bpy.data.worlds.new("mundo"); W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.024, 1); W.color = (0.02, 0.02, 0.024)

def mat(n, rgb, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; m.diffuse_color = (*rgb, 1); return m
M_zinc = mat("zinc_amarillo", (1.0, 0.72, 0.16), 0.28, 0.85)   # tuerca cincada amarilla (≈ #FFC83D)
M_ojo = mat("ojo", (0.95, 0.95, 0.93), 0.2)
M_pupila = mat("pupila", (0.02, 0.02, 0.025), 0.1)
M_pata = mat("acero_oscuro", (0.12, 0.12, 0.14), 0.45, 1.0)
M_trapo = mat("trapo_rojo", (0.62, 0.06, 0.05), 0.9)
M_suelo = mat("suelo_taller", (0.08, 0.08, 0.09), 0.7)

# raíz que se anima: todo cuelga de ella; el pivote está en la base (para aplastar contra el suelo)
raiz = bpy.data.objects.new("Tuerca", None); sc.collection.objects.link(raiz)
def hijo(o): o.parent = raiz; return o
# cuerpo: prisma hexagonal con agujero (boolean)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=1.0, depth=0.9, location=(0, 0, 0.75))
cuerpo = hijo(bpy.context.object); cuerpo.data.materials.append(M_zinc); cuerpo.rotation_euler.z = math.radians(30)
bv = cuerpo.modifiers.new("bisel", "BEVEL"); bv.width = 0.06; bv.segments = 3
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.42, depth=2, location=(0, 0, 0.75))
agujero = bpy.context.object
bo = cuerpo.modifiers.new("agujero", "BOOLEAN"); bo.object = agujero; bo.operation = "DIFFERENCE"
agujero.hide_render = True; agujero.hide_viewport = True
# rosca sugerida dentro del agujero: anillos
for i in range(5):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.43, minor_radius=0.025, location=(0, 0, 0.42 + i*0.16))
    t = hijo(bpy.context.object); t.data.materials.append(M_pata)
# ojos en la cara frontal (-Y), la cara plana mira a cámara gracias al giro de 30°
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(s*0.27, -0.84, 0.8))
    o = hijo(bpy.context.object); o.scale = (1, 0.45, 1.15); o.data.materials.append(M_ojo); o.name = f"ojo{s}"
    for p in o.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(s*0.25, -0.93, 0.78))
    p_ = hijo(bpy.context.object); p_.scale = (1, 0.4, 1.2); p_.data.materials.append(M_pupila); p_.name = f"pupila{s}"
# patas cortas con pies de arandela
for s in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.07, depth=0.3, location=(s*0.38, 0, 0.17))
    hijo(bpy.context.object).data.materials.append(M_pata)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.05, location=(s*0.38, -0.04, 0.04))
    hijo(bpy.context.object).data.materials.append(M_pata)
# rasgo firma: trapo rojo de taller anudado a un lado (asimetría = se reconoce de espaldas)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.98, 0.1, 0.92))
tr = hijo(bpy.context.object); tr.scale = (0.1, 0.42, 0.2); tr.rotation_euler = (0.3, 0, -0.5); tr.data.materials.append(M_trapo)
bpy.ops.mesh.primitive_cube_add(size=1, location=(1.02, 0.28, 0.52))
tr2 = hijo(bpy.context.object); tr2.scale = (0.06, 0.22, 0.55); tr2.rotation_euler = (0.15, 0.2, -0.5); tr2.data.materials.append(M_trapo)

bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(M_suelo)

def luz(n, loc, e, col, size):
    d = bpy.data.lights.new(n, "AREA"); d.energy = e; d.color = col; d.size = size
    o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.7)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luz("llave", (-3, -4, 4), 700, (1, 0.85, 0.65), 3)
luz("contra", (3, 3, 3), 600, (0.6, 0.75, 1), 3)
luz("relleno", (3, -4, 1), 150, (1, 1, 1), 4)

def camara(loc, mira, lente):
    d = bpy.data.cameras.new("cam"); d.lens = lente
    o = bpy.data.objects.new("cam", d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; return o
sc.render.image_settings.file_format = "PNG"

if modo == "giro":
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    sc.render.resolution_x = sc.render.resolution_y = 640
    camara((0, -5.0, 2.3), (0, 0, 0.6), 50)
    for nombre, ang in (("frente", 0), ("tres_cuartos", 40), ("perfil", 90), ("espalda", 180)):
        raiz.rotation_euler.z = math.radians(ang)
        sc.render.filepath = out + nombre + ".png"
        bpy.ops.render.render(write_still=True)
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"
    sh.show_cavity = True; sh.show_shadows = True; sh.show_specular_highlight = True; sh.background_type = "WORLD"
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.frame_start, sc.frame_end = 1, 96
    camara((1.2, -6.2, 1.5), (0, 0, 1.2), 38)
    raiz.rotation_euler.z = math.radians(15)
    # caída (f1-12), aplastamiento (12-15), rebote (15-24), tambaleo amortiguado (24-60), parpadeo (70-74)
    def k(f, z, sx, sz, ry=0.0):
        raiz.location = (0, 0, z); raiz.scale = (sx, sx, sz); raiz.rotation_euler.y = ry
        raiz.keyframe_insert("location", frame=f); raiz.keyframe_insert("scale", frame=f); raiz.keyframe_insert("rotation_euler", frame=f)
    k(1, 6.0, 0.9, 1.15)          # cae estirada
    k(11, 0.0, 0.92, 1.12)
    k(13, 0.0, 1.22, 0.70)        # aplasta (volumen ≈ constante)
    k(16, 0.0, 0.95, 1.08)
    k(21, 0.55, 1.0, 1.0)         # pequeño rebote
    k(25, 0.0, 1.12, 0.82)
    k(28, 0.0, 1.0, 1.0)
    for i, f in enumerate(range(30, 62, 4)):   # tambaleo: «casi» se cae y se recompone
        k(f, 0.0, 1.0, 1.0, math.radians(14) * math.exp(-0.45*i) * (1 if i % 2 == 0 else -1))
    k(62, 0.0, 1.0, 1.0, 0.0)
    k(96, 0.0, 1.0, 1.0, 0.0)
    for o in [ob for ob in raiz.children if ob.name.startswith(("ojo", "pupila"))]:
        for f, z in ((69, o.scale.z), (71, 0.08), (73, o.scale.z)):
            o.scale.z = z; o.keyframe_insert("scale", frame=f)
    sc.render.filepath = out + "e_"
    bpy.ops.render.render(animation=True)
