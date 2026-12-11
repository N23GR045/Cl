# Monta los animatics del bloque 2 con sonido guía sintético y rótulos (ffmpeg -preset veryfast)
import numpy as np, wave, subprocess, os, sys, glob
W = '/home/claude/work'; SR = 44100
rng = np.random.default_rng(1)

def wav(nombre, x):
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.8, -1, 1)
    with wave.open(nombre, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())

def t(d): return np.arange(int(d * SR)) / SR
def poner(buf, ini, s): i = int(ini * SR); buf[i:i + len(s)] += s[:max(0, len(buf) - i)]
def clic(): tt = t(0.03); return np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 180)
def ruido_marron(d):
    w = rng.standard_normal(int(d * SR)); b = np.cumsum(w); b -= np.convolve(b, np.ones(2000) / 2000, 'same'); return b / (np.abs(b).max() + 1e-9)

def audio_a():
    a = np.zeros(15 * SR)
    for s in (0.5, 0.62, 0.74): poner(a, s, clic())
    poner(a, 2.4, rng.standard_normal(int(0.25 * SR)) * np.exp(-t(0.25) * 20) * 0.3)        # crujido de hielo
    hum = np.sin(2 * np.pi * 60 * t(4)) * np.linspace(0.25, 0, int(4 * SR)); poner(a, 5, hum)  # zumbido que se apaga
    tt = t(0.4); poner(a, 10.5, np.sin(2 * np.pi * (500 - 400 * tt) * tt) * np.exp(-tt * 8) * 0.5)  # goteo viscoso
    poner(a, 13.4, np.sin(2 * np.pi * 2200 * t(0.12)) * 0.25)                                 # pitido
    tt = t(1.6); motor = (np.sin(2 * np.pi * 38 * tt) + 0.5 * np.sign(np.sin(2 * np.pi * 19 * tt))) * np.minimum(1, tt * 3) * 0.35
    poner(a, 13.4 + 0.2, motor)
    wav(f'{W}/audio_a.wav', a)

def audio_b():
    a = np.zeros(8 * SR)
    for ini, d, tono in ((0.0, 3.0, 1.0), (3.2, 2.8, 0.7)):
        n = ruido_marron(d) * 0.5 + rng.standard_normal(int(d * SR)) * 0.25 * tono
        env = (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * t(d)))) * np.minimum(1, t(d) * 30)
        poner(a, ini, n * env)
    for k in range(10): poner(a, 3.5 + k * 0.25 + rng.random() * 0.1, clic() * 0.15)       # escamas en el capó
    tt = t(0.08); poner(a, 7.2, np.sin(2 * np.pi * 700 * tt) * np.exp(-tt * 60) * 0.6)      # toque de plástico
    wav(f'{W}/audio_b.wav', a)

FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def rotulos(textos):
    fs = []
    for i, (ini, fin, txt) in enumerate(textos):
        p = f'{W}/rot{i}.txt'; open(p, 'w').write(txt)
        fs.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize=15:expansion=none:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=8:"
                  f"x=(w-text_w)/2:y=h*0.62:enable='between(t,{ini},{fin})'")
    return ','.join(fs)

def montar(carpeta, shots, fps, audio, salida, textos=None):
    lista = f'{W}/{carpeta}_lista.txt'
    with open(lista, 'w') as f:
        for s in shots:
            for p in sorted(glob.glob(f'{W}/{carpeta}/{s}_*.png')):
                f.write(f"file '{p}'\nduration {1 / fps}\n")
    vf = 'scale=360:640:flags=lanczos,fps=24' + (',' + rotulos(textos) if textos else '')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-i', audio,
                    '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', salida], check=True)

if __name__ == '__main__':
    os.makedirs(f'{W}/kf', exist_ok=True)
    if sys.argv[1] == 'a':
        audio_a()
        montar('an_a', ['a1', 'a2', 'a3', 'a4', 'a5'], 12, f'{W}/audio_a.wav', f'{W}/animatic_clic_frio.mp4', [
            (0, 2, '¿Clic-clic y nada?'), (2, 5, '−5 °C esta mañana'), (5, 9, '0 °C: ~20 % menos · −18 °C: hasta la mitad'),
            (9, 12, 'Y el aceite frío pide más fuerza'), (12, 15, '12,6 V bien · 12,4 V o menos: cárgala')])
    else:
        audio_b()
        montar('an_b', ['b1', 'b2', 'b3'], 6, f'{W}/audio_b.wav', f'{W}/animatic_escarcha.mp4')
