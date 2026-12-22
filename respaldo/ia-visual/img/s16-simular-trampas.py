# IA Visual · Sesion 16 — Simula, con los fotogramas reales de Blender, las tres trampas tipicas de imagen a video
# y la version correcta. Uso: python3 s16-simular-trampas.py CARPETA_FOTOGRAMAS PILA_FIN.png SALIDA
#   bien     : el movimiento real entre 5,0 s y 8,0 s (la referencia)
#   fundido  : el modelo mezcla inicio y fin en vez de moverse
#   prisa    : se queda quieto y llega a la ultima imagen de golpe
#   lejano   : fin de otro eje de camara; el modelo "transforma" una imagen en otra
import sys, glob, os, subprocess, cv2, numpy as np
src, pila, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
F = [cv2.imread(p) for p in sorted(glob.glob(f'{src}/m*.png'))]; n = len(F); A, B = F[0].astype(np.float32), F[-1].astype(np.float32)
P = cv2.imread(pila).astype(np.float32)
ease = lambda t: t*t*(3-2*t)
def guarda(nombre, fr):
    tmp = f'{out}/{nombre}_tmp'; os.makedirs(tmp, exist_ok=True)
    for i, f in enumerate(fr): cv2.imwrite(f'{tmp}/{i:03d}.png', np.clip(f, 0, 255).astype(np.uint8))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%03d.png', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/s16-{nombre}.mp4'], check=True)
guarda('bien', F)
guarda('fundido', [A+(B-A)*ease(i/(n-1)) for i in range(n)])
k = 52; guarda('prisa', [F[0]]*k + [F[round(j*(n-1)/(n-k-1))] for j in range(n-k)])
def zoom(im, s):
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((w*.4, h*.55), 0, s); return cv2.warpAffine(im, M, (w, h), borderMode=cv2.BORDER_REFLECT)
guarda('lejano', [zoom(A, 1+.25*ease(i/(n-1)))*(1-ease(i/(n-1))) + zoom(P, 1.25-.25*ease(i/(n-1)))*ease(i/(n-1)) for i in range(n)])
print('OK')
