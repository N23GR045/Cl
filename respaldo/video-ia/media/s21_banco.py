# Sesión 21 · Banco de fallos: estropea a propósito el máster limpio de «Cuatro humos» (sesión 20)
# con los seis fallos típicos de un clip de IA, en fotogramas conocidos, para comprobar que el
# auditor los encuentra y que el arreglo los quita (y medir cuánto se parece al original).
# Uso: python3 s21_banco.py MASTER.mp4 CARPETA   → CARPETA/limpio/, CARPETA/sucio/, CARPETA/sucio.mp4
import sys, os, glob, json, subprocess
import numpy as np, cv2
SRC, OUT = sys.argv[1:3]
def ff(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
for d in ('limpio', 'sucio'): os.makedirs(f'{OUT}/{d}', exist_ok=True)
ff('-i', SRC, '-q:v', '1', '-start_number', '0', f'{OUT}/limpio/f%04d.jpg')
ff('-i', SRC, '-vn', '-c:a', 'pcm_s16le', f'{OUT}/limpio.wav')
N = len(glob.glob(f'{OUT}/limpio/f*.jpg'))
rd = lambda i: cv2.imread(f'{OUT}/limpio/f{i:04d}.jpg').astype(np.float32)
img = {}
VERDAD = {}

# F1 parpadeo: pulsos de exposición de 1-2 imágenes (el clásico de los modelos al «respirar»)
for f, g in {203: 1.14, 204: 1.14, 209: 0.88, 212: 1.10, 213: 1.10}.items(): img[f] = rd(f) * g
VERDAD['parpadeo'] = [203, 213]
# F2 congelado + salto: 7 imágenes repiten la 250 y la 258 llega de golpe (el generador se «atasca»)
for f in range(251, 258): img[f] = rd(250)
VERDAD['congelado'] = [250, 258]
# F3 inventado: en el corte de la 544, la primera imagen del plano nuevo es un fundido de los dos
img[544] = 0.5 * rd(543) + 0.5 * rd(545)
VERDAD['inventado'] = [544, 544]
# F4 color: el plano se calienta de golpe en la 400 y vuelve en la 460 (sin corte)
for f in range(400, 460):
    x = rd(f); x[..., 2] *= 1.16; x[..., 1] *= 1.02; x[..., 0] *= 0.86; img[f] = x
VERDAD['color'] = [400, 459]
# F5 negro: dos imágenes que se caen a negro
for f in (480, 481): img[f] = rd(f) * 0.03
VERDAD['negro'] = [480, 481]

for i in range(N):
    p = f'{OUT}/sucio/f{i:04d}.jpg'
    if i in img: cv2.imwrite(p, np.clip(img[i], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
    else: os.link(f'{OUT}/limpio/f{i:04d}.jpg', p) if not os.path.exists(p) else None

# F6 audio: 1,5 s subido 15 dB y recortado contra el techo (la voz «rompe»)
VERDAD['audio_s'] = [14.0, 15.5]
ff('-i', f'{OUT}/limpio.wav', '-af',
   "volume=enable='between(t,14,15.5)':volume=15dB,alimiter=limit=1:level=false:attack=0.1:release=1:enable='0',"
   "aformat=sample_fmts=s16", f'{OUT}/sucio.wav')
ff('-framerate', '24', '-i', f'{OUT}/sucio/f%04d.jpg', '-i', f'{OUT}/sucio.wav', '-c:v', 'libx264', '-preset', 'veryfast',
   '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{OUT}/sucio.mp4')
json.dump(VERDAD, open(f'{OUT}/verdad.json', 'w'))
print('banco listo', N, 'imágenes', VERDAD)
