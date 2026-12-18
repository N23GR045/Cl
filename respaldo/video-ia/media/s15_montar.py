# Sesión 15 · montaje: textos, tres ganchos, costura y medidas. Uso: python3 s15_montar.py <fotogramas> <sonido.wav> <salida>
import sys, os, subprocess, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
FR, WAV, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 56)
def rot(im, lines, y):
    d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        b = d.textbbox((0, 0), s, font=F); x0, yy = 52, y + i * 80
        d.rounded_rectangle((x0, yy, x0 + b[2] + 36, yy + 76), 12, fill='#FFC83D'); d.text((x0 + 18, yy + 38), s, font=F, fill='#111', anchor='lm')
    return im
def frame(g, f):
    im = Image.open(f'{FR}/{g}{f:03d}.jpg').resize((720, 1280), Image.LANCZOS)
    if 2 <= f < 34: rot(im, ['Otra vez', 'se me ha caído'], 150)
    elif 110 <= f < 131: rot(im, ['Aquí.'], 150)
    return im
def video(name, seq, ss=None, dur=None, crf=23, w=720):
    c = ['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '24', '-c:v', 'mjpeg', '-i', '-']
    if ss is not None: c += ['-stream_loop', '1', '-ss', str(ss), '-i', WAV, '-t', str(dur), '-c:a', 'aac', '-b:a', '128k']
    c += ['-vf', f'scale={w}:-2', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{OUT}/{name}.mp4']
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    for g, f in seq: frame(g, f).save(p.stdin, 'JPEG', quality=95)
    p.stdin.close(); assert p.wait() == 0
video('s15_animatic', [('B', f) for f in range(168)], 0, 7)
video('s15_costura', [('B', f) for f in list(range(144, 168)) + list(range(0, 24))], 6, 2, 25, 540)
for g in 'ABC': video(f's15_gancho_{g}', [(g, f) for f in range(36)], 0, 1.5, 25, 540)
M = {}; px = json.load(open(os.path.join(os.path.dirname(FR.rstrip('/')), 's15_tuerca_px.json')))
for g in 'ABC':
    a = [np.asarray(Image.open(f'{FR}/{g}{f:03d}.jpg').convert('L'), float) for f in range(25)]
    mv = [(np.abs(a[i + 1] - a[i]) > 12).mean() * 100 for i in range(24)]
    ws = [w for w, h in px[g]]
    M[g] = dict(mueve_pct=round(float(np.mean(mv)), 1), tuerca_pct_ancho=round(float(np.median(ws)) / 3.6, 0), f0_pct=round(ws[0] / 3.6, 0), curva=[round(float(x), 1) for x in mv])
z = lambda t: .055 + 2.9 * (1 - (t / 13) ** 2)
M['costura_caida_cm_por_fotograma'] = {'antes': round((z(9) - z(10)) * 10, 1), 'cruzando': round((z(10) - z(11)) * 10, 1), 'despues': round((z(11) - z(12)) * 10, 1)}
json.dump(M, open(f'{OUT}/s15_medidas.json', 'w'), indent=1); print({k: {a: b for a, b in v.items() if a != 'curva'} for k, v in M.items()})
