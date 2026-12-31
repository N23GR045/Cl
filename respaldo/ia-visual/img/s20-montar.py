# IA Visual · Sesión 20 — Monta las cuatro versiones del anuncio de 15 s con el mismo material.
# Fotogramas del plató (12 fps, f0-131) + cierre de Orshot + textos + sonido sintetizado y normalizado a -16 LUFS.
# Uso: python3 s20-montar.py DIR_FOTOGRAMAS CIERRE.png DIR_SALIDA
# Escribe s20-<version>.mp4 (540x960, 24 fps, 15 s) y s20-plan.json con los tiempos de cada texto.
import sys, os, json, subprocess, shutil, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FR, CIERRE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
FPS, W, H, K, SR, DUR = 24, 540, 960, 0.5, 48000, 15.0
N = int(FPS * DUR)
NEGRA = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MEDIA = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
AMARILLO, BLANCO = (255, 200, 61), (244, 241, 234)

# Textos del anuncio bueno: (desde_s, hasta_s, texto, tamaño a 1080, color, caja [x, y] en 1080x1920, ancla)
TEXTOS_BIEN = [
    (0.0, 2.5, "¿NPC o jugador?", 96, AMARILLO, (540, 430), "mm"),
    (2.5, 5.0, "Es un jugador.\nComo tú.", 84, BLANCO, (540, 430), "mm"),
    (5.0, 6.0, "Taller", 96, AMARILLO, (540, 430), "mm"),
    (6.0, 7.0, "Policía", 96, AMARILLO, (540, 430), "mm"),
    (7.0, 8.0, "Negocios", 96, AMARILLO, (540, 430), "mm"),
    (8.0, 11.0, "Aquí nadie es NPC", 84, BLANCO, (540, 430), "mm"),
]
MARCA = (2.5, 11.0, "NATURAL LIFE RP", 40, AMARILLO, (96, 250), "lm")          # firma pequeña: marca en 3 s
TEXTOS_ABAJO = [  # versión «texto abajo»: frases largas en la franja de la interfaz
    (0.0, 2.5, "Te lo juro, pensaba que era\nun NPC y resulta que no", 44, BLANCO, (330, 1640), "lm"),
    (2.5, 5.0, "Es un jugador de verdad,\nigual que tú cuando entras", 44, BLANCO, (330, 1640), "lm"),
    (5.0, 8.0, "Taller, policía, negocios\ny mucho más en la ciudad", 44, BLANCO, (330, 1640), "lm"),
    (8.0, 11.0, "Aquí nadie es un NPC,\ntodos son personas", 44, BLANCO, (330, 1640), "lm"),
]

# Cada versión es una lista de segmentos: ("plato", f_ini, f_fin) a 12 fps, ("cierre", s), ("congelado", f, s)
VERSIONES = {
    "bien":    {"seg": [("plato", 0, 131), ("cierre", 4.0)], "textos": TEXTOS_BIEN + [MARCA], "desfase": 0.0,
                "nota": "Gancho en movimiento desde el fotograma 0, marca pequeña a los 2,5 s, cierre de 4 s."},
    "marca":   {"seg": [("cierre", 2.0), ("plato", 0, 107), ("cierre", 4.0)], "textos": TEXTOS_BIEN + [MARCA], "desfase": 2.0,
                "nota": "Abre con 2 s de cierre (logo y nombre): la marca llega antes que el gancho y se pierde el plano de la promesa."},
    "corto":   {"seg": [("plato", 0, 131), ("congelado", 131, 3.0), ("cierre", 1.0)], "textos": TEXTOS_BIEN + [MARCA], "desfase": 0.0,
                "nota": "La calle vacía se queda 3 s y la llamada a la acción dura 1 s: no da tiempo a leerla."},
    "abajo":   {"seg": [("plato", 0, 131), ("cierre", 4.0)], "textos": TEXTOS_ABAJO, "desfase": 0.0,
                "nota": "Mismo vídeo, pero los textos son frases largas en la franja de abajo, debajo del pie y los botones de la app; sin firma."},
}

def fnt(ruta, t): return ImageFont.truetype(ruta, t)
# Viñeta suave (etalonaje): oscurece bordes y fondo para que el sujeto y el texto destaquen en el feed
yy, xx = np.mgrid[0:H, 0:W]
VIN = (1 - 0.45 * np.clip(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H * 0.55) / (H / 2)) ** 2, 0, 1))[..., None]
def vineta(im):
    a = np.asarray(im.convert("RGB")).astype(float) * VIN
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

def normalizar(wav_in, wav_out):
    """Compresión suave y loudnorm dinámico (con su limitador de pico real) a -16 LUFS y -2,5 dBTP.
    El sonido sintético tiene golpes muy secos: sin comprimir, el limitador se come el volumen y se queda en -17,5."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_in, "-af",
                    "acompressor=threshold=-22dB:ratio=4:attack=3:release=90:makeup=2,loudnorm=I=-16:TP=-2.5:LRA=9",
                    "-ar", "48000", wav_out], check=True)

cierre = Image.open(CIERRE).convert("RGB").resize((W, H), Image.LANCZOS)

def linea_tiempo(seg):
    """Devuelve, para cada fotograma de salida, (tipo, dato, t_local)."""
    tl = []
    for s in seg:
        if s[0] == "plato":
            for f in range(s[1], s[2] + 1):
                tl += [("plato", f, 0), ("plato", f, 0)]          # 12 → 24 fps
        elif s[0] == "cierre":
            n = int(s[1] * FPS); tl += [("cierre", None, i / FPS) for i in range(n)]
        elif s[0] == "congelado":
            tl += [("plato", s[1], 0)] * int(s[2] * FPS)
    return (tl + [tl[-1]] * N)[:N]

def capa(textos, t, tl_i):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (a, b, txt, tam, col, (x, y), anc) in textos:
        if a <= t < b:
            f = fnt(NEGRA if tam >= 60 else MEDIA, int(tam * K))
            kw = dict(font=f, anchor=anc, align="center" if anc == "mm" else "left", spacing=int(tam * K * 0.15))
            # sombra suave para leer sobre cualquier fondo
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).multiline_text((x * K + 2, y * K + 3), txt, fill=(0, 0, 0, 200), **kw)
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
            d.multiline_text((x * K, y * K), txt, fill=(*col, 255), **kw)
    return im

def sonido(seg):
    """Eventos colocados según la línea de tiempo: golpe y llaves, golpe de corte, ritmo a 120 BPM, sirena, motor y cierre."""
    n = int(SR * DUR); a = np.zeros(n); rng = np.random.default_rng(20)
    # tiempo de salida de un fotograma del plató (primera aparición)
    tl = linea_tiempo(seg); pos = {}
    for i, (tp, f, _) in enumerate(tl):
        if tp == "plato" and f not in pos: pos[f] = i / FPS
    ini_cierre = [i / FPS for i, (tp, _, tlc) in enumerate(tl) if tp == "cierre" and tlc == 0]
    def pon(t, x, g=1.0):
        i = int(t * SR)
        if 0 <= i < n: L = min(n - i, len(x)); a[i:i + L] += g * x[:L]
    def tono(f, d, dec, f2=None):
        t = np.arange(int(d * SR)) / SR; fr = f if f2 is None else np.linspace(f, f2, len(t))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * dec)
    def ruido(d, suav=4, dec=8):
        r = np.convolve(rng.standard_normal(int(d * SR)), np.ones(suav) / suav, "same")
        return r * np.exp(-np.arange(len(r)) / SR * dec)
    if 1 in pos:   # golpe de la mano sobre el mostrador + tintineo de llaves
        pon(pos[1], tono(95, 0.3, 18), 0.8); pon(pos[1], ruido(0.08, 2, 40), 0.4)
        for k, fq in enumerate((3100, 4200, 3650, 5200)):
            pon(pos[1] + 0.03 + 0.05 * k, tono(fq, 0.18, 30), 0.12)
    if 6 in pos:
        for k, fq in enumerate((3900, 4800, 3300)): pon(pos[6] + 0.06 * k, tono(fq, 0.15, 32), 0.09)
    cortes = [pos[f] for f in (30, 60, 72, 84, 96) if f in pos]
    for c in cortes:   # golpe 2 fotogramas después del corte, con un soplo delante
        pon(c - 0.25, ruido(0.3, 12, 2) * np.linspace(0, 1, int(0.3 * SR)), 0.18)
        pon(c + 2 / FPS, tono(60, 0.5, 7, 42), 0.55)
    if 30 in pos:      # ritmo a 120 BPM (12 fotogramas a 24 fps) desde la revelación hasta el final
        t0 = pos[30] + 2 / FPS; b = 0.5; k = 0
        while t0 + k * b < DUR - 0.6:
            t = t0 + k * b
            pon(t, tono(52, 0.35, 9, 40), 0.45)
            if k % 2: pon(t, ruido(0.12, 1, 30), 0.12)
            pon(t + b / 2, ruido(0.04, 1, 80), 0.06)
            k += 1
    if 72 in pos:      # sirena genérica de dos tonos, corta
        t = np.arange(int(1.0 * SR)) / SR; f = np.where((t * 4).astype(int) % 2, 960, 720)
        pon(pos[72], np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 * np.minimum(1, t * 10), 0.18)
    if 96 in pos:      # motor que arranca y se aleja
        d = 3.0; t = np.arange(int(d * SR)) / SR; fr = 38 + 30 * np.minimum(1, t / 0.8)
        m = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
        pon(pos[96], m * np.exp(-np.maximum(0, t - 0.8) * 0.9) * 0.35)
    for c in ini_cierre:   # golpe de cierre + nota sostenida
        pon(c + 2 / FPS, tono(48, 1.2, 3), 0.7)
        t = np.arange(int(2.5 * SR)) / SR
        pad = sum(np.sin(2 * np.pi * f * t) for f in (220, 277.2, 329.6)) / 3 * np.minimum(1, t * 3) * np.exp(-t * 0.6)
        pon(c, pad, 0.12)
    a += 0.003 * rng.standard_normal(n)
    fade = int(0.4 * SR); a[-fade:] *= np.linspace(1, 0, fade)
    return np.clip(a, -1, 1)

def wav(ruta, x):
    with wave.open(ruta, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32000).astype(np.int16).tobytes())

plan = {"tam": [1080, 1920], "fps": FPS, "duracion": DUR, "versiones": {}}
for nombre, v in VERSIONES.items():
    tl = linea_tiempo(v["seg"]); tmp = os.path.join(OUT, f"_{nombre}")
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    textos = [(a + v["desfase"], b + v["desfase"], *r) for (a, b, *r) in v["textos"]]
    for i, (tp, f, tlc) in enumerate(tl):
        t = i / FPS
        if tp == "plato":
            im = vineta(Image.open(os.path.join(FR, f"f{f:03d}.png")))
            im.alpha_composite(capa(textos, t, i))
        else:   # cierre: entra con un pequeño empuje (102 % → 100 % en 0,3 s)
            z = 1 + 0.02 * max(0, 1 - tlc / 0.3)
            c = cierre.resize((int(W * z), int(H * z)), Image.LANCZOS)
            im = c.crop(((c.width - W) // 2, (c.height - H) // 2, (c.width - W) // 2 + W, (c.height - H) // 2 + H)).convert("RGBA")
        im.convert("RGB").save(os.path.join(tmp, f"{i:03d}.png"))
    w0 = os.path.join(tmp, "a0.wav"); wav(w0, sonido(v["seg"])); w = os.path.join(tmp, "a.wav"); normalizar(w0, w)
    mp4 = os.path.join(OUT, f"s20-{nombre}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%03d.png"), "-i", w,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                    "-t", str(DUR), "-movflags", "+faststart", mp4], check=True)
    shutil.rmtree(tmp)
    plan["versiones"][nombre] = {"nota": v["nota"], "textos": [{"de": a, "a": b, "texto": tx, "xy": list(xy)} for (a, b, tx, _, _, xy, _) in textos]}
    print("ok", mp4)
json.dump(plan, open(os.path.join(OUT, "s20-plan.json"), "w"), ensure_ascii=False, indent=1)
