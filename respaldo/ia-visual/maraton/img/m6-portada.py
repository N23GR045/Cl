# Maratón IA Visual 2026-12-11 · Bloque 1 — Portada con espacio negativo (Averías Comunes)
# Reutiliza el disco y la receta de luz de m3-lab.py. Uso: python3 m6-portada.py OUTDIR
# Renderiza 2 pasadas: la foto (4:5, sujeto en el tercio inferior gracias al desplazamiento óptico
# de cámara, sin inclinarla) y la máscara alfa del disco para poner tipografía «detrás» del objeto.
import sys, os, math
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'m3-lab.py')).read().split("s=reset(); mesa()")[0]
OUTDIR=sys.argv[1]; sys.argv=[sys.argv[0],OUTDIR,'disco','receta']
exec(src)
s=reset(); s.render.resolution_x=1080; s.render.resolution_y=1350
mesa(); obj,t,sz=disco()
camara(t,1.75,85)
cam=s.camera; cam.data.shift_y=0.17        # el disco baja al tercio inferior; arriba queda pared limpia
esquema('receta',t,sz)
# luz de barrido suave en el fondo para que el espacio negativo no sea un negro muerto
luz('barrido',(0.0,1.0,1.45),(0,1.6,0.9),1.6,0.25,18,(1,0.93,0.85))
s.render.filepath=os.path.join(OUTDIR,'m6-foto.png'); bpy.ops.render.render(write_still=True)
# pasada 2: solo el disco, fondo transparente -> máscara
for o in bpy.data.objects:
    if o.type=='MESH' and o is not obj: o.hide_render=True
s.render.film_transparent=True; s.cycles.samples=16
s.render.image_settings.color_mode='RGBA'
s.render.filepath=os.path.join(OUTDIR,'m6-mascara.png'); bpy.ops.render.render(write_still=True)
print('OK')
