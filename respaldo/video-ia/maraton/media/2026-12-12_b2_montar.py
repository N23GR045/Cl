# Monta los animatics del bloque 2 (2026-12-12): sonido guía sintético + rótulos. ffmpeg -preset veryfast.
# Uso: python3 2026-12-12_b2_montar.py <carpeta de frames> <manchas|cae> <salida.mp4>
import numpy as np, wave, subprocess, sys, os
D, PIEZA, SAL = sys.argv[1:4]
SR = 44100; FPS = 8; DUR = 15
rng = np.random.default_rng(22)
FONT = next(f for f in ['/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f))


def t(d): return np.arange(int(d * SR)) / SR
def poner(b, ini, s): i = int(ini * SR); n = min(len(s), len(b) - i); b[i:i + n] += s[:n]
def ruido(d, suave=300):
    n = rng.standard_normal(int(d * SR)); k = np.ones(suave) / suave; return np.convolve(n, k, 'same') * np.sqrt(suave)
def tic(f=1800, d=0.03, a=1.0): tt = t(d); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 160) * a
def plic(f=1200, a=0.8):  # gota: tono que sube rápido
    tt = t(0.08); return np.sin(2 * np.pi * (f + 4000 * tt) * tt) * np.exp(-tt * 60) * a


a = np.zeros(DUR * SR)
if PIEZA == 'manchas':
    poner(a, 0, ruido(15, 3000) * 0.03)                                    # zumbido de garaje
    poner(a, 1.1, plic(900, 1.0))                                           # primera gota del gancho
    for k in range(6):                                                       # una gota en cada corte: el corte suena
        poner(a, 1.5 + k * 2 - 0.02, plic(1000 + k * 120, 0.9))
    a[int(11.3 * SR):int(11.5 * SR)] *= 0.05                                 # silencio antes del amarillo
    poner(a, 11.5, tic(110, 0.5, 1.0))                                       # golpe grave: «no lo muevas»
    poner(a, 13.5, ruido(0.25, 40) * 0.4)                                    # cartón que se desliza
    R = [(0.1, 1.5, '¿De qué color es la mancha?'),
         (1.6, 3.4, 'Transparente · agua del aire. Tranquilo'),
         (3.6, 5.4, 'Azul · limpiaparabrisas. Tranquilo'),
         (5.6, 7.4, 'Marrón o negro · aceite. Pronto'),
         (7.6, 9.4, 'Verde, rosa o naranja · refrigerante'),
         (9.6, 11.4, 'Rojo · cambio o dirección. Al taller'),
         (11.6, 13.4, 'Amarillo claro · frenos. NO lo muevas'),
         (13.6, 15.0, 'Truco: cartón blanco una noche')]
else:
    bpm = 96; beat = 60 / bpm
    for k in range(int(13 / beat)): poner(a, k * beat, tic(70, 0.2, 0.6))  # pulso lento que cruza los cortes
    for ini in (0, 3.5, 7.0, 10.5):                                          # «whoosh» descendente continuo
        tt = t(3.4); poner(a, ini, np.sin(2 * np.pi * (900 - 150 * tt) * tt) * 0.06 * np.linspace(0.3, 1, len(tt)))
    poner(a, 3.45, tic(2600, 0.15, 0.8))                                     # tintineo de llaves
    poner(a, 6.95, tic(3400, 0.25, 0.9))                                     # moneda en la ranura
    poner(a, 10.45, plic(800, 1.0)); poner(a, 7, ruido(3.5, 6) * 0.05)       # gota + lluvia
    poner(a, 12.95, ruido(0.15, 30) * 0.9)                                   # mochila en la cama (golpe sordo)
    a[int(12.9 * SR):int(13.0 * SR)] *= 0.1
    R = [(0.3, 3.3, 'Te dan las llaves.'), (3.7, 6.8, 'Pagas tu sitio.'),
         (7.2, 10.3, 'La ciudad no duerme.'), (10.7, 12.9, 'Y vuelves a casa.'),
         (13.2, 15.0, 'NATURAL LIFE RP · empieza tu historia')]
a = np.clip(a / (np.abs(a).max() + 1e-9) * 0.85, -1, 1)
WAV = SAL.replace('.mp4', '.wav')
with wave.open(WAV, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

fs = []
for ini, fin, txt in R:
    txt = txt.replace(':', '\\:').replace("'", "’")
    fs.append(f"drawtext=fontfile={FONT}:text='{txt}':fontsize=19:fontcolor=white:borderw=3:bordercolor=black@0.75:"
              f"x=(w-text_w)/2:y=h*0.14:enable='between(t,{ini},{fin})'")
fs.append(f"drawtext=fontfile={FONT}:text='ANIMATIC · %{{eif\\:t\\:d}}s':fontsize=13:fontcolor=0xFFC83D:x=12:y=h-26")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{D}/f%04d.png', '-i', WAV,
                '-vf', ','.join(fs) + ',fps=24,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
                '-c:a', 'aac', '-b:a', '96k', '-shortest', SAL], check=True)
os.remove(WAV)
print('ok', SAL)
