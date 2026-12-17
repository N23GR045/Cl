# IA Visual · Sesion 14 — monta las cinco camaras con el mismo sonido (clic del rele a los 5,0 s).
# Uso: python3 s14-montar-animatic.py DIR_RENDERS OUTDIR   (necesita s13-montar-animatic.py en la misma carpeta, por el sonido)
import sys, os, shutil, tempfile, subprocess, wave, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); D, O = sys.argv[1:3]
exec(open(f'{AQUI}/s13-montar-animatic.py').read().split('lum = {}')[0])
pista = (sonido(5.0)*32767).astype('<i2').tobytes()
for k in ('fija', 'motivada', 'seguir', 'adorno', 'pila'):
    tmp = tempfile.mkdtemp()
    for i in range(N):
        p = f'{D}/{k}-{i:03d}.png'
        if k == 'motivada' and i < 63: p = f'{D}/fija-{i:03d}.png'      # hasta 5,25 s es la camara fija, fotograma a fotograma
        shutil.copy(p, f'{tmp}/{i:03d}.png')
    w = wave.open(tmp+'/a.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pista); w.close()
    subprocess.run(f'ffmpeg -y -v error -framerate {FPS} -i {tmp}/%03d.png -i {tmp}/a.wav -c:v libx264 -preset slow -crf 23 -g 12 -pix_fmt yuv420p -r 24 -c:a aac -b:a 64k -movflags +faststart -t 8 {O}/s14-{k}.mp4', shell=True, check=True)
print('OK')
