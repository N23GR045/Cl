# Montaje del bloque 3 (2026-12-13): fotogramas a 8 fps -> MP4 24 fps con sonido guía sintetizado.
# Uso: python3 2026-12-13_b3_montar.py <carpeta_fotogramas> <testigo|apagon> <salida.mp4>
import sys, wave, subprocess, numpy as np
src, pieza, out = sys.argv[1:4]
R, D = 44100, 8.0
t = np.arange(int(R * D)) / R
rng = np.random.default_rng(7)


def ruido_lluvia(gain):
    n = rng.standard_normal(t.size); k = np.ones(30) / 30
    return np.convolve(n, k, "same") * gain


def env(a, b, ataque=0.005, cola=0.05):
    e = np.clip((t - a) / ataque, 0, 1) * np.clip((b - t) / cola, 0, 1)
    return e


s = ruido_lluvia(0.5)
if pieza == "testigo":
    s += rng.standard_normal(t.size) * env(3.0, 3.03) * 0.5                       # clic de la llave
    s += np.sin(2 * np.pi * 55 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * t))) * env(3.05, 4.3, 0.05, 0.2) * 0.35  # arranque
    s += np.sin(2 * np.pi * 38 * t) * (0.8 + 0.2 * np.sin(2 * np.pi * 12 * t)) * env(4.2, 8, 0.3, 0.1) * 0.3  # ralentí
    s += np.sin(2 * np.pi * 1320 * t) * env(5.0, 5.25, 0.005, 0.15) * 0.18         # pitido del cuadro
else:
    zumbido = np.sin(2 * np.pi * 100 * t) * 0.08
    s += zumbido * (env(0, 5.0, 0.01, 0.05) + env(7.5, 8, 0.05, 0.01))
    for n, ti in enumerate([2.0, 2.6, 3.2, 3.8, 4.4, 5.0]):                        # un relé por farola, cada vez más cerca
        s += rng.standard_normal(t.size) * env(ti, ti + 0.025) * (0.15 + 0.12 * n)
    s += rng.standard_normal(t.size) * (np.sin(2 * np.pi * 30 * t) > 0.6) * env(7.0, 7.5) * 0.3  # chisporroteo
s = s / np.max(np.abs(s)) * 0.8
with wave.open(out + ".wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((s * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "8", "-i", f"{src}/f%03d.png", "-i", out + ".wav",
                "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
                "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", out], check=True)
print("ok", out)
