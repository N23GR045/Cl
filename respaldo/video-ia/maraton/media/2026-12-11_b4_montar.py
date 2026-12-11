# Monta el animatic del bloque 4 (2026-12-11) «La mañana que no arrancó»: sonido guía sintético + rótulos. ffmpeg -preset veryfast.
# Uso: python3 2026-12-11_b4_montar.py <carpeta de trabajo con frames/>  → animatic_b4.mp4
import numpy as np, wave, subprocess, sys
W = sys.argv[1]
SR = 44100; FPS = 8; DUR = 24
rng = np.random.default_rng(4)
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


def t(d): return np.arange(int(d * SR)) / SR
def poner(b, ini, s): i = int(ini * SR); n = min(len(s), len(b) - i); b[i:i + n] += s[:n]
def ruido(d, suave=300):
    n = rng.standard_normal(int(d * SR)); k = np.ones(suave) / suave; return np.convolve(n, k, 'same') * np.sqrt(suave)
def suma(x, y):
    n = max(len(x), len(y)); r = np.zeros(n); r[:len(x)] += x; r[:len(y)] += y; return r
def tic(f=1800, d=0.03, a=1.0): tt = t(d); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 160) * a


a = np.zeros(DUR * SR)
# Bloque 1 · gancho: clic-clic del motor de arranque en el fotograma 0 (+ viento frío de fondo)
poner(a, 0, ruido(16, 1500) * 0.08)
for k in range(4): poner(a, 0.05 + k * 0.25, suma(tic(700, 0.05, 1.0), tic(2400, 0.01, 0.5)))
for k in range(6): poner(a, 1.4 + k * 0.45, tic(260, 0.07, 0.6))                    # pasos D→I
poner(a, 4.6, ruido(0.4, 40) * np.exp(-t(0.4) * 8) * 0.4)                           # rasqueta que sale del bolsillo
# Bloque 2 · ASMR de escarcha: tres pasadas de rasqueta, cerca y secas
for k in range(3):
    d = 0.8; tt = t(d); env = np.sin(np.pi * tt / d) ** 0.6
    grano = rng.standard_normal(len(tt)) * (0.5 + 0.5 * (rng.random(len(tt)) > 0.97)) * env * 0.55
    poner(a, 8.2 + k * 0.95, grano)
poner(a, 11.0, tic(420, 0.25, 0.9))                                                  # capó
poner(a, 12.0, tic(3000, 0.04, 0.5)); poner(a, 12.08, tic(3000, 0.04, 0.5))          # pitido del multímetro
for k in range(5): poner(a, 14.1 + k * 0.3, tic(1400, 0.015, 0.4))                    # cables que se desenrollan
# Bloque 3 · pinza roja, pausa, arranque
poner(a, 17.9, suma(tic(1100, 0.06, 1.0), tic(5000, 0.01, 0.6)))                         # «clac» de la pinza en el borne
a[int(19.0 * SR):int(19.5 * SR)] *= np.linspace(1, 0.15, int(0.5 * SR))
a[int(19.5 * SR):int(20.5 * SR)] *= 0.15                                             # silencio antes del impacto
tt = t(0.9); poner(a, 19.6, np.sign(np.sin(2 * np.pi * 14 * tt)) * np.exp(-tt * 1.5) * 0.4)  # arranque que gira
tt = t(3.5); motor = (np.sin(2 * np.pi * 38 * tt) + 0.35 * np.sign(np.sin(2 * np.pi * 19 * tt))) * np.minimum(1, tt * 3) * 0.5
poner(a, 20.5, motor * np.linspace(1, 0.55, len(motor)))
acorde = sum(np.sin(2 * np.pi * f * tt) for f in (220, 277, 330)) * np.minimum(1, tt * 0.8) * 0.12
poner(a, 20.5, acorde)
a = np.clip(a / (np.abs(a).max() + 1e-9) * 0.85, -1, 1)
with wave.open(f'{W}/audio_b4.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

# Rótulos: «clic clic» visual en el gancho (68 % ve sin sonido), datos en montaje, nunca en el prompt
R = [(0.0, 1.0, 'clic· clic· clic'), (1.2, 3.8, '¿Tu coche hace esto con helada?'),
     (12.2, 14.8, '11,9 V · batería floja'), (16.2, 18.8, 'Primero la ROJA (+)'),
     (21.2, 24.0, 'Revisa la batería antes del frío')]
fs = []
for i, (ini, fin, txt) in enumerate(R):
    p = f'{W}/r{i}.txt'; open(p, 'w').write(txt)
    fs.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize=21:fontcolor=white:borderw=3:bordercolor=black@0.75:"
              f"x=(w-text_w)/2:y=h*0.72:enable='between(t,{ini},{fin})'")
fs.append(f"drawtext=fontfile={FONT}:text='ANIMATIC · PREVIS':fontsize=13:fontcolor=0xFFC83D:x=12:y=12")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{W}/frames/f_%04d.png', '-i', f'{W}/audio_b4.wav',
                '-vf', ','.join(fs) + ',scale=540:960:flags=lanczos,format=yuv420p', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast',
                '-crf', '26', '-c:a', 'aac', '-b:a', '96k', '-shortest', f'{W}/animatic_b4.mp4'], check=True)
print('OK')
