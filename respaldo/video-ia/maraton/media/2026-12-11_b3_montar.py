# Monta los animatics del bloque 3 (2026-12-11) con sonido guía sintético y rótulos. ffmpeg -preset veryfast.
# Uso: python3 2026-12-11_b3_montar.py <carpeta de trabajo>
import numpy as np, wave, subprocess, os, sys
W = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work'
SR = 44100; FPS = 8
rng = np.random.default_rng(11)
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'


def wav(n, x):
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.8, -1, 1)
    with wave.open(n, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


def t(d): return np.arange(int(d * SR)) / SR
def poner(b, ini, s): i = int(ini * SR); b[i:i + len(s)] += s[:max(0, len(b) - i)]
def ruido(d, suave=400):
    n = rng.standard_normal(int(d * SR)); k = np.ones(suave) / suave; return np.convolve(n, k, 'same') * np.sqrt(suave)
def tic(f=1800, d=0.03, a=1.0): tt = t(d); return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 160) * a


def audio_carta():
    a = np.zeros(24 * SR)
    viento = ruido(8, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t(8))) * 0.5; poner(a, 0, viento)
    for k in range(28): poner(a, 0.1 + k * 0.14, tic(2600, 0.015, 0.25))                 # cadena de la bici
    poner(a, 4.0, tic(900, 0.08, 0.6))                                                    # freno / pie al suelo
    poner(a, 5.2, rng.standard_normal(int(0.35 * SR)) * np.exp(-t(0.35) * 12) * 0.25)    # papel del sobre
    lluvia = rng.standard_normal(16 * SR) * 0.12 * np.minimum(1, t(16) / 1.5); poner(a, 8, lluvia)
    for k in range(8): poner(a, 8.3 + k * 0.5, tic(220, 0.06, 0.7))                       # pasos L→R
    for k in range(3): poner(a, 14.2 + k * 0.32, tic(160, 0.09, 1.0))                     # tres golpes en la puerta
    poner(a, 16.6, rng.standard_normal(int(0.6 * SR)) * np.exp(-t(0.6) * 5) * 0.3)        # sobre que se desliza
    tt = t(3.5)                                                                           # se enciende la lámpara: zumbido + acorde cálido
    acorde = sum(np.sin(2 * np.pi * f * tt) for f in (196, 247, 294)) * np.minimum(1, tt * 1.5) * np.exp(-tt * 0.4) * 0.25
    poner(a, 20.5, acorde + np.sin(2 * np.pi * 100 * tt) * 0.08)
    wav(f'{W}/audio_carta.wav', a)


def audio_meca():
    a = np.zeros(15 * SR)
    tt = t(1.0); poner(a, 0, np.sign(np.sin(2 * np.pi * 30 * tt)) * np.exp(-tt * 3) * 0.5)   # motor que tose y muere
    for k in range(20): poner(a, 0.25 + k * 0.5, tic(1200, 0.02, 0.5) if k % 2 == 0 else tic(900, 0.02, 0.5))  # intermitentes
    for k in range(5): poner(a, 1.6 + k * 0.42, tic(240, 0.06, 0.8))                         # pasos
    poner(a, 2.6, tic(500, 0.15, 0.6))                                                        # capó
    for k in range(18): poner(a, 4.1 + k * 0.18, tic(3200, 0.012, 0.6))                       # carraca de la llave
    tt = t(3.0); motor = (np.sin(2 * np.pi * 42 * tt) + 0.4 * np.sign(np.sin(2 * np.pi * 21 * tt))) * np.minimum(1, tt * 2) * 0.45
    poner(a, 7.6, motor * np.linspace(1, 0.3, len(motor)))                                    # arranca y se aleja
    tt = t(1.8); poner(a, 12.5, np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 2) * 0.9)          # golpe grave del cartel
    wav(f'{W}/audio_meca.wav', a)


def textos(lista, tam, y):
    fs = []
    for i, (ini, fin, txt) in enumerate(lista):
        p = f'{W}/txt_{abs(hash(txt))}.txt'; open(p, 'w').write(txt)
        fs.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize={tam}:fontcolor=white:borderw=3:bordercolor=black@0.7:"
                  f"x=(w-text_w)/2:y={y}:enable='between(t,{ini},{fin})'")
    return fs


def run(c): subprocess.run(c, check=True)


def montar_carta():
    audio_carta()
    vf = ["scale=768:432:flags=neighbor"] + textos([(0, 8, 'CLIP 1 · dorado · bici L→R'), (8, 16, 'CLIP 2 · hora azul · a pie L→R'),
                                                   (16, 24, 'CLIP 3 · noche · la lámpara')], 22, 16)
    run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{W}/an_carta/f_%04d.png', '-i', f'{W}/audio_carta.wav',
         '-vf', ','.join(vf) + ',format=yuv420p', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30',
         '-c:a', 'aac', '-b:a', '64k', '-shortest', f'{W}/animatic_carta.mp4'])


def montar_meca():
    audio_meca()
    # 12,5–15 s: cartel final sobre violeta oscuro
    run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x1a0b2e:s=216x384:d=2.5:r=8',
         '-frames:v', '20', f'{W}/an_mecanica/cartel_%02d.png'])
    n = len([f for f in os.listdir(f'{W}/an_mecanica') if f.startswith('f_')])
    for i in range(20): os.replace(f'{W}/an_mecanica/cartel_{i + 1:02d}.png', f'{W}/an_mecanica/f_{n + i:04d}.png')
    vf = ["scale=432:768:flags=neighbor"]
    vf += textos([(0, 1.5, '¿Sabes arreglar esto?'), (1.5, 4, 'Esta ciudad tiene averías'), (4, 7.5, 'y nadie que las arregle'),
                  (7.5, 10.5, 'Tú lo arreglas. Vuelve a rodar.'), (10.5, 12.5, 'Y hay más esperando')], 30, 110)
    vf += textos([(12.5, 15, 'NATURAL LIFE RP')], 40, 300)
    vf += textos([(12.9, 15, 'Se buscan mecánicos')], 30, 360)
    vf += [f"drawtext=fontfile={FONT}:text='Discord en el perfil':fontsize=24:fontcolor=0xFFC83D:x=(w-text_w)/2:y=420:enable='between(t,13.3,15)'"]
    run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{W}/an_mecanica/f_%04d.png', '-i', f'{W}/audio_meca.wav',
         '-vf', ','.join(vf) + ',format=yuv420p', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30',
         '-c:a', 'aac', '-b:a', '64k', '-shortest', f'{W}/animatic_mecanica.mp4'])


if 'meca' in sys.argv: montar_meca()
if 'carta' in sys.argv: montar_carta()
