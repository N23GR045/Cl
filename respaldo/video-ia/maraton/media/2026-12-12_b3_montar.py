# Monta los animatics del bloque 3 (2026-12-12, «El sonido manda el corte»): sonido guía sintético con J-cuts,
# L-cuts y raccord sonoro + rótulos. ffmpeg -preset veryfast.
# Uso: python3 2026-12-12_b3_montar.py <carpeta de frames> <silbido|lluvia> <salida.mp4>
import numpy as np, wave, subprocess, sys, os
D, PIEZA, SAL = sys.argv[1:4]
SR = 44100; FPS = 8
DUR = 15 if PIEZA == 'silbido' else 8
rng = np.random.default_rng(12)
FONT = next(f for f in ['/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f))


def t(d): return np.arange(int(d * SR)) / SR
def poner(b, ini, s): i = int(ini * SR); n = min(len(s), len(b) - i); b[i:i + n] += s[:n]
def ruido(d, suave=300):
    n = rng.standard_normal(int(d * SR)); k = np.ones(suave) / suave; return np.convolve(n, k, 'same') * np.sqrt(suave)
def tono(frec, d, a=1.0, arm=(1, 0.35, 0.15)):
    """Tono con frecuencia variable (array o número) y armónicos: el «silbido» de un rodamiento o una tetera."""
    f = np.full(int(d * SR), frec) if np.isscalar(frec) else frec
    fase = 2 * np.pi * np.cumsum(f) / SR
    return sum(w * np.sin((k + 1) * fase) for k, w in enumerate(arm)) * a
def env(n, sube=0.05, baja=0.1):
    e = np.ones(n); a, b = int(sube * SR), int(baja * SR)
    e[:a] = np.linspace(0, 1, a); e[n - b:] = np.linspace(1, 0, b); return e
def tic(f=1800, d=0.03, a=1.0): tt = t(d); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 160) * a


a = np.zeros(DUR * SR)
if PIEZA == 'silbido':
    poner(a, 0, ruido(DUR, 4000) * 0.02)                                     # aire de garaje
    # J-cut: el silbido entra a 0,6 s, antes de ver la polea (corte a 1,5 s)
    d = 5.0; tt = t(d); f = 1750 + 60 * np.sin(2 * np.pi * 0.7 * tt)
    s = tono(f, d, 0.22) * env(len(tt), 0.5, 1.2)
    poner(a, 0.6, s)                                                          # sigue en P3 (L-cut) y se apaga a 5,6 s
    poner(a, 0.6, ruido(5.0, 25) * 0.03 * env(len(tt), 0.5, 1.2))            # rumor del motor debajo
    for k in (5.1, 5.6, 6.2): poner(a, k, tic(300, 0.05, 0.3))     # parpadeos (relé)
    for k in (6.7, 6.95): poner(a, k, tic(3200, 0.08, 0.6))                   # J-cut: pitido del multímetro antes de verlo
    poner(a, 8.2, tic(3200, 0.08, 0.5))
    # J-cut 2: el acelerón entra a 9,6 s; corte a 10 s. El tono sigue a las vueltas (1500 → 3200 Hz)
    d = 3.4; tt = t(d); f = 1500 + 1700 * np.clip(tt / 2.6, 0, 1) ** 1.4
    poner(a, 9.6, tono(f, d, 0.25) * env(len(tt), 0.3, 0.05))
    poner(a, 9.6, ruido(3.4, 18) * 0.05 * np.linspace(0.4, 1, len(tt)))
    a[int(13.0 * SR):int(13.4 * SR)] *= 0.02                                  # corte seco: silencio
    poner(a, 13.4, tic(140, 0.4, 0.8))                                        # golpe grave del cartel
    R = [(0.1, 1.45, '¿Oyes ese silbido?'), (1.6, 3.9, 'Sube y baja con el motor'),
         (4.1, 6.9, 'Luces que bajan y parpadean'), (7.1, 9.9, 'Motor en marcha · 13,8–14,2 V'),
         (10.1, 12.9, 'Sigue a las vueltas · alternador'), (13.4, 15.0, 'Correa primero · luego, taller')]
else:
    lluvia = ruido(DUR, 6) * 0.10                                             # lluvia: ruido claro
    sordo = ruido(DUR, 120) * 0.16                                            # la misma lluvia oída tras el cristal
    m = np.zeros(DUR * SR)                                                    # mezcla: calle (1) ↔ dentro (0)
    tt = t(DUR)
    m = np.interp(tt, [0, 1.9, 2.0, 5.9, 6.0, 8.0], [1, 1, 0, 0, 1, 1])
    a += lluvia * m + sordo * (1 - m) * np.interp(tt, [0, 2, 4, 5, 8], [1, 1, 0.6, 0.25, 0.25])  # L-cut: la lluvia sigue dentro
    poner(a, 2.0, ruido(4.0, 2000) * 0.03)                                    # tono de habitación
    poner(a, 0.4, ruido(1.4, 60) * 0.12 * np.sin(np.linspace(0, np.pi, int(1.4 * SR))))  # coche sobre mojado
    # J-cut: la tetera empieza a silbar a 3,3 s, antes del corte a 4 s
    d = 2.7; ts = t(d); f = 1400 + 900 * np.clip(ts / 0.9, 0, 1)
    poner(a, 3.3, tono(f, d, 0.18, (1, 0.2)) * env(len(ts), 0.6, 0.05))
    # Raccord sonoro: a 5,8 s el silbido se funde con la bocina de dos tonos de la calle (corte a 6 s)
    d = 0.9; tb = t(d)
    bocina = (tono(392, d, 0.12, (1, 0.6, 0.4, 0.3)) + tono(494, d, 0.12, (1, 0.6, 0.4, 0.3))) * env(len(tb), 0.03, 0.3)
    poner(a, 5.8, bocina)
    R = [(0.2, 1.9, 'Fuera llueve.'), (2.1, 3.9, 'Dentro, la lluvia se queda.'),
         (4.1, 5.9, 'Y algo te llama.'), (6.1, 7.9, 'NATURAL LIFE RP')]
a = np.clip(a / (np.abs(a).max() + 1e-9) * 0.85, -1, 1)
WAV = SAL.replace('.mp4', '.wav')
with wave.open(WAV, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

fs = []
for ini, fin, txt in R:
    txt = txt.replace(':', '\\:').replace("'", "’").replace(',', '\\,')
    fs.append(f"drawtext=fontfile={FONT}:text='{txt}':fontsize=19:fontcolor=white:borderw=3:bordercolor=black@0.75:"
              f"x=(w-text_w)/2:y=h*0.14:enable='between(t,{ini},{fin})'")
fs.append(f"drawtext=fontfile={FONT}:text='ANIMATIC · %{{eif\\:t\\:d}}s':fontsize=13:fontcolor=0xFFC83D:x=12:y=h-26")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{D}/f%04d.png', '-i', WAV,
                '-vf', ','.join(fs) + ',fps=24,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
                '-c:a', 'aac', '-b:a', '96k', '-shortest', SAL], check=True)
# Forma de onda + espectrograma: para VER dónde entra cada sonido respecto al corte
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', WAV, '-lavfi',
                'showspectrumpic=s=720x200:legend=0:color=fire:scale=log', SAL.replace('.mp4', '_espectro.png')], check=True)
os.remove(WAV)
print('ok', SAL)
