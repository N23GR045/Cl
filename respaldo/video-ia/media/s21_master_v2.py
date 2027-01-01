# Sesión 21 · Arreglos reales del máster de «Cuatro humos» que encontró el auditor:
#  1) sonoridad: −18,3 LUFS → −14 LUFS con pico real ≤ −1,5 dBTP (TikTok/Reels/Shorts normalizan a unos −14)
#  2) cartela final congelada 1,4 s: empuje de cámara de un 3 % en los últimos 72 fotogramas para que siga «vivo»
# Uso: python3 s21_master_v2.py CARPETA_FRAMES_LIMPIOS AUDIO.wav SALIDA.mp4
import sys, os, glob, shutil, subprocess, numpy as np, cv2
SRC, WAV, OUT = sys.argv[1:4]; tmp = OUT + '_f'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
fs = sorted(glob.glob(f'{SRC}/f*.jpg')); N = len(fs); I0 = N - 72
for i, p in enumerate(fs):
    if i < I0: os.link(p, f'{tmp}/f{i:04d}.jpg'); continue
    x = cv2.imread(p); h, w = x.shape[:2]; t = (i - I0) / 71; z = 1 + 0.03 * (3 * t * t - 2 * t ** 3)   # suave al entrar y salir
    M = np.float32([[z, 0, w / 2 * (1 - z)], [0, z, h / 2 * (1 - z)]])
    cv2.imwrite(f'{tmp}/f{i:04d}.jpg', cv2.warpAffine(x, M, (w, h), flags=cv2.INTER_LANCZOS4), [cv2.IMWRITE_JPEG_QUALITY, 96])
ff = lambda *a: subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
ff('-i', WAV, '-af', 'loudnorm=I=-13:TP=-1.5:LRA=11,aresample=192000,alimiter=limit=0.82:level=false:attack=1:release=60,aresample=48000', OUT + '.wav')
ff('-framerate', '24', '-i', f'{tmp}/f%04d.jpg', '-i', OUT + '.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
   '-tune', 'grain', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT)
shutil.rmtree(tmp); os.remove(OUT + '.wav'); print('listo', OUT)
