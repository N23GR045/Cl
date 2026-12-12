# Monta los animatics del bloque 1 (2026-12-12): sonido guía sintético + rótulos. ffmpeg -preset veryfast.
# Uso: python3 2026-12-12_b1_montar.py <carpeta de frames> <turron|gira> <salida.mp4>
import numpy as np, wave, subprocess, sys
D, PIEZA, SAL = sys.argv[1:4]
SR = 44100; FPS = 8; DUR = 8
rng = np.random.default_rng(12)
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


def t(d): return np.arange(int(d * SR)) / SR
def poner(b, ini, s): i = int(ini * SR); n = min(len(s), len(b) - i); b[i:i + n] += s[:n]
def ruido(d, suave=300):
    n = rng.standard_normal(int(d * SR)); k = np.ones(suave) / suave; return np.convolve(n, k, 'same') * np.sqrt(suave)
def tic(f=1800, d=0.03, a=1.0): tt = t(d); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 160) * a


a = np.zeros(DUR * SR)
if PIEZA == 'turron':
    poner(a, 0, ruido(8, 2000) * 0.05)                                         # sala: murmullo de sobremesa
    for k in range(16): poner(a, k * 0.5, tic(2600, 0.012, 0.25))             # reloj de pared: tic-tac
    for k in range(6): poner(a, 0.02 + k * 0.16, tic(900, 0.02, 0.35))       # tambaleo: tac-tac del turrón contra el plato
    poner(a, 2.6, tic(3800, 0.25, 1.0) + 0)                                    # ¡cling! tenedores que chocan
    tt = t(1.3); poner(a, 2.7, ruido(1.3, 25) * np.linspace(0.5, 0.1, len(tt)))  # resbala por el mantel
    a[int(4.0 * SR):int(4.9 * SR)] *= 0.08                                     # silencio de la caída
    poner(a, 4.95, tic(520, 0.12, 1.0))                                        # «toc» suave en el plato de la abuela
    for k in range(3): poner(a, 6.0 + k * 0.5, tic(260, 0.07, 0.5))           # zapatillas que se alejan
    R = [(1.2, 3.9, 'Nochebuena. Queda uno.'), (5.9, 8.0, 'La abuela siempre gana.')]
else:
    bpm = 120; beat = 60 / bpm
    for k in range(int(DUR / beat)):                                           # pulso continuo que cruza los cortes
        poner(a, k * beat, tic(90, 0.18, 0.9) if k % 2 == 0 else tic(1800, 0.03, 0.35))
    capas = [lambda d: ruido(d, 3) * 0.04 * (rng.random(int(d * SR)) > 0.995),  # crujido de vinilo
             lambda d: np.sin(2 * np.pi * 55 * t(d)) * 0.18,                    # zumbido del tambor
             lambda d: ruido(d, 400) * 0.05,                                     # viento nocturno de la bici
             lambda d: ruido(d, 2000) * 0.03]                                    # cocina en calma
    for i, f in enumerate(capas): poner(a, i * 2, f(2))
    for k in range(14): poner(a, 4 + k * 0.14, tic(3200, 0.01, 0.3))          # trinquete de la rueda libre
    for k in range(4): poner(a, 6 + k * 0.5, tic(2400, 0.015, 0.6))           # segundero del reloj
    for k in (2, 4, 6): poner(a, k - 0.02, ruido(0.06, 5) * 0.5)               # «swish» en cada corte por forma
    R = []
a = np.clip(a / (np.abs(a).max() + 1e-9) * 0.85, -1, 1)
WAV = SAL.replace('.mp4', '.wav')
with wave.open(WAV, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

fs = []
for ini, fin, txt in R:
    fs.append(f"drawtext=fontfile={FONT}:text='{txt}':fontsize=24:fontcolor=white:borderw=3:bordercolor=black@0.7:"
              f"x=(w-text_w)/2:y=h*0.18:enable='between(t,{ini},{fin})'")
fs.append(f"drawtext=fontfile={FONT}:text='ANIMATIC · %{{eif\\:t\\:d}}s':fontsize=13:fontcolor=0xFFC83D:x=12:y=h-26")
vf = ','.join(fs)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{D}/f%04d.png', '-i', WAV,
                '-vf', vf + ',fps=24,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
                '-c:a', 'aac', '-b:a', '96k', '-shortest', SAL], check=True)
print('ok', SAL)
