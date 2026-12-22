# IA Visual · Sesion 16 — De fotograma a video. Renderiza a 1280x720 los fotogramas de inicio (5,0 s) y cierre (8,0 s)
# de la escena de Vera (camara motivada de la sesion 14), listos para subir a un modelo de imagen a video.
# Uso: python3 s16-fotogramas-blender.py OUTDIR MODO   (MODO: motivada | pila | fija)   MARCOS=60,95 por defecto
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('MARCOS', '60,95')
src = open(os.path.join(AQUI, 's14-camara-blender.py')).read().replace('W, H = 640, 360', 'W, H = 1280, 720')
__file__ = os.path.join(AQUI, 's14-camara-blender.py')
exec(compile(src, __file__, 'exec'))
