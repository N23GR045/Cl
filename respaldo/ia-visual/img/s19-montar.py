# IA Visual · Sesión 19 — Monta las cinco versiones del gancho a partir de los mismos fotogramas.
# Mismo material, distinto primer segundo: así se ve que el gancho es montaje, no presupuesto.
# Uso: python3 s19-montar.py DIR_FOTOGRAMAS DIR_SALIDA
# Escribe s19-plan.json (textos y cajas en coordenadas 1080x1920), WAV y MP4 de 540x960 a 24 fps.
import sys, os, json, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

FR, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FPS, W, H, K = 24, 540, 960, 0.5          # K: de coordenadas 1080x1920 a 540x960
ENTRA, GOLPE = 24, 34                     # fotograma en que la mano asoma y en que golpea
SR = 48000
FUENTE = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(FUENTE):
    FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

GANCHO = "¿Ese chirrido\nal frenar?"
SUB = "3 señales de un disco gastado"
# Cajas en 1080x1920: [x, y, ancho, alto]
ARRIBA = {"titulo": [108, 300, 840, 260], "sub": [108, 580, 840, 70]}
ABAJO = {"titulo": [300, 1560, 760, 230], "sub": [300, 1800, 760, 70]}

PLAN = {
    "bien":    {"desde": 29, "intro": 0, "cajas": ARRIBA, "plano": False,
                "nota": "Empieza con la mano ya en marcha; golpe y sonido antes de medio segundo; texto en la zona segura."},
    "lento":   {"desde": 0, "intro": 0, "cajas": ARRIBA, "plano": False,
                "nota": "Mismo plano desde el principio: un segundo de banco vacío antes de que pase nada."},
    "tapado":  {"desde": 29, "intro": 0, "cajas": ABAJO, "plano": False,
                "nota": "Igual que el bueno, pero el texto cae abajo a la derecha, debajo de los botones y el pie de la app."},
    "intro":   {"desde": 29, "intro": 24, "cajas": ARRIBA, "plano": False,
                "nota": "Un segundo de cartela con el nombre de la serie antes de la acción."},
    "plano":   {"desde": 29, "intro": 0, "cajas": ARRIBA, "plano": True,
                "nota": "El bueno, pero etalonado plano y con el texto gris: se mueve, pero no destaca en el feed."},
}
N = 72  # 3 s

def fuente(t):
    return ImageFont.truetype(FUENTE, t)

def capa_texto(cajas, plano):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y, w, h = [v * K for v in cajas["titulo"]]
    col = (150, 150, 150, 255) if plano else (255, 200, 61, 255)
    d.multiline_text((x, y), GANCHO, font=fuente(int(56)), fill=col, spacing=6)
    x, y, w, h = [v * K for v in cajas["sub"]]
    d.text((x, y), SUB, font=fuente(22), fill=(120, 120, 120, 255) if plano else (238, 241, 244, 255))
    return im

def cartela():
    im = Image.new("RGB", (W, H), (13, 15, 18)); d = ImageDraw.Draw(im)
    d.text((W / 2, H / 2 - 30), "EPISODIO 3", font=fuente(26), fill=(163, 172, 183), anchor="mm")
    d.text((W / 2, H / 2 + 20), "FRENOS", font=fuente(64), fill=(255, 200, 61), anchor="mm")
    return im

def sonido(desde, intro):
    """Silbido de entrada, golpe seco y traqueteo; colocados según el fotograma de origen."""
    n = int(SR * N / FPS); a = np.zeros(n); rng = np.random.default_rng(19)
    def t_salida(f_src):  # segundo en la salida de un fotograma de origen
        return (intro + f_src - desde) / FPS
    # silbido: ruido filtrado que sube de 0,35 s antes del golpe hasta el golpe
    t0, t1 = t_salida(ENTRA), t_salida(GOLPE)
    i0, i1 = max(0, int(t0 * SR)), int(t1 * SR)
    if i1 > 0:
        r = rng.standard_normal(i1 - max(0, int(t0 * SR)))
        r = np.convolve(r, np.ones(6) / 6, mode="same")
        env = np.linspace(0, 1, len(r)) ** 2
        a[i0:i0 + len(r)] += 0.25 * r * env
    # golpe: grave de 58 Hz que cae y un chasquido metálico
    ig = int(t1 * SR)
    if 0 <= ig < n:
        L = min(n - ig, int(0.6 * SR)); t = np.arange(L) / SR
        a[ig:ig + L] += 0.9 * np.sin(2 * np.pi * 58 * t * (1 - 0.3 * t)) * np.exp(-t * 9)
        a[ig:ig + L] += 0.35 * np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 40) + 0.2 * np.sin(2 * np.pi * 2630 * t) * np.exp(-t * 55)
    # rebote
    ir = int(t_salida(GOLPE + 3) * SR)
    if 0 <= ir < n:
        L = min(n - ir, int(0.25 * SR)); t = np.arange(L) / SR
        a[ir:ir + L] += 0.18 * np.sin(2 * np.pi * 1600 * t) * np.exp(-t * 45)
    a += 0.004 * rng.standard_normal(n)          # aire del taller
    a = np.clip(a, -1, 1)
    return (a * 32000).astype(np.int16)

def wav(ruta, x):
    import wave
    with wave.open(ruta, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(x.tobytes())

total = int(sorted(os.listdir(FR))[-1][1:4])
plan_json = {"tam": [1080, 1920], "fps": FPS, "golpe_origen": GOLPE, "variantes": {}}
for nombre, p in PLAN.items():
    tmp = os.path.join(OUT, f"_{nombre}"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    capa = capa_texto(p["cajas"], p["plano"])
    for i in range(N):
        if i < p["intro"]:
            im = cartela()
        else:
            f = min(total, p["desde"] + i - p["intro"])
            im = Image.open(os.path.join(FR, f"f{f:03d}.png")).convert("RGB")
            if p["plano"]:
                im = ImageEnhance.Contrast(im).enhance(0.45)
                im = ImageEnhance.Brightness(im).enhance(1.6)
                im = ImageEnhance.Color(im).enhance(0.45)
            im = im.convert("RGBA"); im.alpha_composite(capa); im = im.convert("RGB")
        im.save(os.path.join(tmp, f"{i:03d}.png"))
    w = os.path.join(OUT, f"s19-{nombre}.wav"); wav(w, sonido(p["desde"], p["intro"]))
    mp4 = os.path.join(OUT, f"s19-{nombre}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%03d.png"), "-i", w,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                    "-shortest", "-movflags", "+faststart", mp4], check=True)
    shutil.copy(os.path.join(tmp, "000.png"), os.path.join(OUT, f"s19-{nombre}-f0.png"))
    shutil.rmtree(tmp)
    plan_json["variantes"][nombre] = {"cajas": p["cajas"], "intro_fotogramas": p["intro"], "desde_origen": p["desde"], "nota": p["nota"]}
    print("ok", mp4)
json.dump(plan_json, open(os.path.join(OUT, "s19-plan.json"), "w"), ensure_ascii=False, indent=1)
