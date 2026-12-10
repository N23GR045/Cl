# Rejilla 2×3: las seis cámaras del bucle de dominó a la vez (formato «grid» de los virales)
import bpy
bpy.ops.wm.open_mainfile(filepath="/home/claude/work/b1/domino.blend")
sc = bpy.context.scene
sc.timeline_markers.clear()
sc.render.resolution_x, sc.render.resolution_y = 270, 320
sc.frame_step = 2
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True
for c in [o for o in sc.objects if o.type == "CAMERA"]:
    sc.camera = c
    sc.render.filepath = f"/home/claude/work/b1/grid/{c.name}_"
    bpy.ops.render.render(animation=True)
