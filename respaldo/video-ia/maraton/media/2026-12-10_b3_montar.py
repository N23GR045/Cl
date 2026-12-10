# Monta el animatic: fotogramas (cada 4) → 24 fps, rótulos, audio sintético (zumbido, chasquidos de encendido, silencio, golpe grave)
# Uso: python3 montar.py h|v
import numpy as np, wave, subprocess, sys, os
fmt = sys.argv[1]
SR = 44100; FPS = 24
if fmt == "h":
    dur = 15.0; frames_dir = "ha"; outv = "animatic_h.mp4"
    clics = [14] + list(range(48, 104, 7)) + [116, 130, 144, 160, 176, 188, 198, 206]
    fallos = [262, 270]; silencio = (216, 252); golpe = 288
    rotulos = [(1.6, 4.4, "Una ciudad nueva."), (6.6, 9.0, "18 plazas de beta."), (10.6, 12.0, "La última la enciendes tú."),
               (12.2, 15.0, "NATURAL LIFE RP")]
    sub = (12.9, 15.0, "Beta abierta · gratis · sin pay to win · enlace en la bio")
    W, Hh, fs1, fs2, y1 = 960, 540, 44, 22, "h*0.80"
else:
    dur = 8.0; frames_dir = "va"; outv = "animatic_v.mp4"
    clics = [1, 9, 16] + [28 + i*4 for i in range(17)]
    fallos = [6, 11, 17]; silencio = (96, 126); golpe = 145
    rotulos = [(0.0, 1.0, "¿Ves la que no enciende?"), (1.1, 4.0, "18 plazas. Beta abierta."), (4.1, 6.0, "Esa es la tuya."), (6.05, 8.0, "NATURAL LIFE RP")]
    sub = (6.6, 8.0, "Gratis · sin pay to win · enlace en la bio")
    W, Hh, fs1, fs2, y1 = 540, 960, 46, 24, "h*0.62"
n = int(dur*SR); t = np.arange(n)/SR
a = 0.05*np.sin(2*np.pi*55*t) + 0.03*np.sin(2*np.pi*110*t)          # zumbido eléctrico de la ciudad
a += 0.012*np.random.default_rng(1).standard_normal(n)              # lluvia fina
def evento(f, kind):
    i = int(f/FPS*SR)
    if i >= n: return
    if kind == "clic":
        L = int(0.06*SR); env = np.exp(-np.linspace(0, 8, L))
        seg = env*(np.random.default_rng(f).standard_normal(L)*0.35 + 0.25*np.sin(2*np.pi*1800*np.arange(L)/SR))
    elif kind == "fallo":
        L = int(0.12*SR); env = np.exp(-np.linspace(0, 5, L))
        seg = env*0.3*np.sign(np.sin(2*np.pi*120*np.arange(L)/SR))
    else:
        L = int(1.6*SR); env = np.exp(-np.linspace(0, 4, L))
        seg = env*0.8*np.sin(2*np.pi*48*np.arange(L)/SR*(1-0.3*np.linspace(0, 1, L)))
    j = min(n, i+L); a[i:j] += seg[:j-i]
for f in clics: evento(f, "clic")
for f in fallos: evento(f, "fallo")
s0, s1 = int(silencio[0]/FPS*SR), int(silencio[1]/FPS*SR); a[s0:s1] *= 0.04   # el silencio antes del golpe
evento(golpe, "golpe")
a = np.clip(a/np.max(np.abs(a))*0.9, -1, 1)
with wave.open("audio_%s.wav" % fmt, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"; R = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
if not os.path.exists(B): B = R = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def esc(s): return s.replace(":", r"\:").replace("'", r"\'")
dt = []
for a0, a1, txt in rotulos:
    big = txt == "NATURAL LIFE RP"
    dt.append(f"drawtext=fontfile={B}:text='{esc(txt)}':fontcolor=white:fontsize={int(fs1*(1.3 if big else 0.8))}:x=(w-text_w)/2:y={('h*0.74' if (fmt=='v' and a0==0) else y1) if not big else 'h*0.42'}:borderw=0:shadowcolor=black@0.7:shadowx=0:shadowy=3:enable='between(t,{a0},{a1})'")
dt.append(f"drawtext=fontfile={R}:text='{esc(sub[2])}':fontcolor=0xC9A8FF:fontsize={fs2}:x=(w-text_w)/2:y=h*0.42+{int(fs1*1.7)}:enable='between(t,{sub[0]},{sub[1]})'")
vf = f"scale={W}:{Hh}:flags=lanczos,fps={FPS}," + ",".join(dt) + ",format=yuv420p"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "6", "-pattern_type", "glob", "-i", f"{frames_dir}/*.jpg",
                "-i", f"audio_{fmt}.wav", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-c:a", "aac", "-b:a", "96k",
                "-t", str(dur), "-movflags", "+faststart", outv], check=True)
print(outv, os.path.getsize(outv))
