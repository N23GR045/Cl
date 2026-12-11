# Maratón IA Visual 2026-12-11 · Bloque 1 — Fondo vertical para cartel de evento (Natural Life RP)
# Reutiliza la calle de m4-calle.py con los «Qué mejorar» del bloque anterior: charcos más rotos
# y escaparate cálido. Plano vertical 4:5 con el cielo como espacio negativo para el titular.
# Uso: python3 m6-cartel.py OUTDIR
import sys, os
OUTDIR=sys.argv[1]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'m4-calle.py')).read().split("planos = {")[0]
src=src.replace("inputs['Scale'].default_value = 1.6","inputs['Scale'].default_value = 3.4")  # charcos más rotos
exec(src)
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
sc.cycles.samples = int(os.environ.get('SAMP','40'))
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 30; cam.data.shift_y = 0.12   # horizonte bajo: 55 % de cielo libre arriba
cam.location = (-22, 0.5, 1.5)
cam.rotation_euler = (Vector((10, 1.5, 1.6)) - Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
bg.inputs['Color'].default_value = (0.15, 0.3, 0.7, 1); bg.inputs['Strength'].default_value = 0.9
for L in farolas: L.data.color = (1.0, 0.62, 0.32); L.data.energy = 900
sc.render.filepath = os.path.join(OUTDIR, 'm6-calle-vertical.png')
bpy.ops.render.render(write_still=True); print('OK')
