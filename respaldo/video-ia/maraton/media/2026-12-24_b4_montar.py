# Montaje del bloque 4 (2026-12-24, «La calle se enciende»): fotogramas a 8 fps -> MP4 24 fps con sonido guía.
# Sonido: lluvia de fondo; un relé por farola cada vez más cerca y más fuerte (P1); J-cut: el zumbido de la ciudad
# entra 0,5 s antes del corte a P3; la ventana de P2 suena como interruptor de casa (otro timbre: otro sitio).
# Uso: python3 2026-12-24_b4_montar.py <carpeta_fotogramas> <salida.mp4>
import sys, wave, subprocess, numpy as np
src, out = sys.argv[1:3]
R, D = 44100, 15.0
t = np.arange(int(R * D)) / R
rng = np.random.default_rng(24)


def env(a, b, ataque=0.005, cola=0.05):
    return np.clip((t - a) / ataque, 0, 1) * np.clip((b - t) / cola, 0, 1)


lluvia = np.convolve(rng.standard_normal(t.size), np.ones(30) / 30, "same")
s = lluvia * 0.45
s += rng.standard_normal(t.size) * env(0.6, 0.62) * 0.12                       # parpadeo de la primera
for n, ti in enumerate([1.0 + k * 0.6 for k in range(6)]):                    # relés hacia cámara
    s += rng.standard_normal(t.size) * env(ti, ti + 0.025) * (0.12 + 0.1 * n)
    s += np.sin(2 * np.pi * 100 * t) * env(ti, D, 0.05, 0.3) * 0.012          # cada farola suma zumbido
s += (np.sin(2 * np.pi * 2400 * t) * np.exp(-np.clip(t - 6.5, 0, None) * 60)) * (t >= 6.5) * 0.35  # interruptor de casa
ciudad = np.convolve(rng.standard_normal(t.size), np.ones(200) / 200, "same") * 6
s += ciudad * env(9.5, D, 1.2, 0.4) * 0.5                                     # J-cut: entra antes del corte de 10 s
s += (np.sin(2 * np.pi * 2400 * t) * np.exp(-np.clip(t - 12, 0, None) * 60)) * (t >= 12) * 0.3
s += np.sin(2 * np.pi * 55 * t) * env(12.5, D, 1.5, 0.5) * 0.18               # golpe grave final bajo el rótulo
s = s / np.max(np.abs(s)) * 0.8
with wave.open(out + ".wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((s * 32767).astype(np.int16).tobytes())
rotulo = ("drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='LA CIUDAD ABRE':"
          "fontcolor=0xFFC83D:fontsize=30:x=(w-tw)/2:y=h*0.78:enable='gte(t,12.5)'")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "8", "-i", f"{src}/f%03d.png", "-i", out + ".wav",
                "-vf", f"fps=24,{rotulo},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
                "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", out], check=True)
print("ok", out)
