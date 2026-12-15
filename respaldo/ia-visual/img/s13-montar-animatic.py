# IA Visual · Sesion 13 — monta las cuatro versiones del animatic (sin giro, 2,5 s, 5,0 s y 7,3 s), su sonido y la curva de luz.
# Uso: python3 s13-montar-animatic.py DIR_RENDERS OUTDIR
import sys, os, json, math, wave, subprocess, shutil, tempfile, numpy as np
from PIL import Image
D, O = sys.argv[1:3]; FPS, N, SR = 12, 96, 32000
rng = np.random.default_rng(13)
def sonido(g):
    n = int(8*SR); t = np.arange(n)/SR; a = np.zeros(n)
    ruido = np.convolve(rng.normal(0, 1, n), np.ones(60)/60, 'same'); a += ruido*.06              # calle lejana
    a += .010*np.sin(2*np.pi*100*t) + .006*np.sin(2*np.pi*300*t)                                   # zumbido del fluorescente
    def golpe(s, f, dur, vol, br=.4):
        i = int(s*SR); m = min(n-i, int(dur*SR))
        if m <= 0: return
        u = np.arange(m)/SR; e = np.exp(-u/(dur/5))
        r = np.convolve(rng.normal(0, 1, m), np.ones(8)/8, 'same')
        a[i:i+m] += vol*e*((1-br)*np.sin(2*np.pi*f*u*(1-.2*u/dur)) + br*r)
    golpe(1.10, 85, .35, .55, .35); golpe(1.13, 240, .12, .18, .7)                                 # capo
    s = 2.35
    while s < (g or 8) + (.05 if g else 0): golpe(s, 120, .09, .20, .75); s += 1.15/2/.6          # pasos
    if g:
        golpe(g, 1900, .02, .5, .6); golpe(g+.09, 1500, .02, .35, .6); golpe(g+.17, 1900, .02, .5, .6)  # rele
        i = int((g+.17)*SR); u = np.arange(n-i)/SR
        a[i:] += .035*np.minimum(u/.5, 1)*(np.sin(2*np.pi*220*u)+.5*np.sin(2*np.pi*440*u))         # electricidad
        golpe(g+.32, 110, .12, .16, .8)                                                            # ultimo paso: se para
    f = int(.05*SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return np.clip(a*.9, -1, 1)
lum = {}
for k, g in dict(nada=None, pronto=2.5, justo=5.0, tarde=7.3).items():
    tmp = tempfile.mkdtemp(); L = []
    for i in range(N):
        if g is None or i < round(g*FPS): p = f'{D}/s13-base-{i:03d}.png'
        else: p = f"{D}/s13-g{int(g*10)}-{min(i, round(g*FPS)+15):03d}.png"
        shutil.copy(p, f'{tmp}/{i:03d}.png')
        L.append(round(float(np.asarray(Image.open(p).convert('L')).mean()), 2))
    lum[k] = L
    w = wave.open(tmp+'/a.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sonido(g)*32767).astype('<i2').tobytes()); w.close()
    subprocess.run(f'ffmpeg -y -v error -framerate {FPS} -i {tmp}/%03d.png -i {tmp}/a.wav -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -r 24 -c:a aac -b:a 64k -movflags +faststart -t 8 {O}/s13-{k}.mp4', shell=True, check=True)
json.dump(lum, open(f'{O}/s13-luz.json', 'w'))
