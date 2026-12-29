# IA Visual · Sesión 19 — Medidor de gancho para vídeo vertical 9:16.
# Mide el primer segundo de un clip: cuándo empieza a moverse, cuánto se mueve, cuánto destaca
# el primer fotograma y cuándo suena algo. Si le das el plan del montaje, comprueba también que
# los textos caen dentro de la zona segura común de TikTok, Reels y Shorts.
#
#   python3 s19-gancho.py medir clip.mp4 [--plan s19-plan.json --variante bien] [--zonas salida.png]
#   python3 s19-gancho.py capa-interfaz salida.png      # capa transparente que imita botones y pie
#
# Zonas seguras en 1080x1920 (márgenes en px). Fuentes: adaptlypost (act. 12-12-2026) y trymypost
# (10-03-2026); donde no coinciden se toma el margen mayor. Son orientativas: cada app cambia.
import sys, json, subprocess, tempfile, os, wave
import numpy as np
import cv2

ZONAS = {  # arriba, abajo, izquierda, derecha
    "TikTok": (108, 320, 60, 120),
    "Reels": (210, 310, 60, 90),
    "Shorts": (120, 300, 60, 96),
}
COMUN = tuple(max(z[i] for z in ZONAS.values()) for i in range(4))   # (210, 320, 60, 120) → 900x1390
UMBRAL = {"t_mov": 0.25, "t_sonido": 0.5, "contraste": 0.60, "energia": 4.0}

def fotogramas(ruta):
    cap = cv2.VideoCapture(ruta); fps = cap.get(cv2.CAP_PROP_FPS) or 24; fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr, fps

def audio(ruta):
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "a.wav")
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ruta, "-ac", "1", "-ar", "16000", w])
        if r.returncode or not os.path.exists(w): return None, 16000
        with wave.open(w) as f:
            x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768
    return x, 16000

def medir(ruta, plan=None, variante=None, zonas_png=None):
    fr, fps = fotogramas(ruta)
    g = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (135, 240), interpolation=cv2.INTER_AREA).astype(float) for f in fr]
    dif = [0.0] + [float(np.mean(np.abs(g[i] - g[i - 1]))) for i in range(1, len(g))]
    n1 = int(round(fps))
    t_mov = next((i / fps for i in range(1, len(dif)) if dif[i] > 1.5), None)
    energia = float(np.mean(dif[1:n1 + 1]) * 10)            # escala cómoda: 0 quieto, >4 se nota
    L = cv2.cvtColor(fr[0], cv2.COLOR_BGR2GRAY).astype(float) / 255
    contraste = float(np.percentile(L, 99.5) - np.percentile(L, 50))   # lo más brillante frente al fondo
    x, sr = audio(ruta)
    t_son = None
    if x is not None:
        v = int(sr * 0.01); rms = np.sqrt([np.mean(x[i:i + v] ** 2) for i in range(0, len(x) - v, v)])
        t_son = next((i * 0.01 for i, r in enumerate(rms) if r > 0.1), None)   # primer golpe a -20 dBFS
    res = {"clip": os.path.basename(ruta), "fps": fps, "t_mov": t_mov, "energia_1s": round(energia, 2),
           "contraste_f0": round(contraste, 3), "t_sonido": t_son}
    pruebas = {
        "arranca_en_marcha": t_mov is not None and t_mov <= UMBRAL["t_mov"],
        "se_mueve_el_primer_segundo": energia >= UMBRAL["energia"],
        "destaca_en_el_feed": contraste >= UMBRAL["contraste"],
        "suena_antes_de_medio_segundo": t_son is not None and t_son <= UMBRAL["t_sonido"],
    }
    if plan and variante:
        cajas = json.load(open(plan))["variantes"][variante]["cajas"]
        fuera = {}
        for nombre, (bx, by, bw, bh) in cajas.items():
            malas = [p for p, (a, b, i, d) in ZONAS.items()
                     if by < a or by + bh > 1920 - b or bx < i or bx + bw > 1080 - d]
            if malas: fuera[nombre] = malas
        res["texto_fuera"] = fuera
        pruebas["texto_en_zona_segura"] = not fuera
        if zonas_png: dibujar_zonas(fr[0], cajas, fuera, zonas_png)
    res["pruebas"] = pruebas
    res["veredicto"] = "gancho" if all(pruebas.values()) else "falla: " + ", ".join(k for k, v in pruebas.items() if not v)
    return res

def dibujar_zonas(f0, cajas, fuera, ruta):
    h, w = f0.shape[:2]; k = w / 1080; im = f0.copy()
    col = {"TikTok": (255, 220, 120), "Reels": (180, 120, 255), "Shorts": (90, 90, 255)}
    for p, (a, b, i, d) in ZONAS.items():
        cv2.rectangle(im, (int(i * k), int(a * k)), (int((1080 - d) * k), int((1920 - b) * k)), col[p], 1)
    a, b, i, d = COMUN
    sombra = im.copy()
    cv2.rectangle(sombra, (0, 0), (w, int(a * k)), (0, 0, 0), -1); cv2.rectangle(sombra, (0, int((1920 - b) * k)), (w, h), (0, 0, 0), -1)
    cv2.rectangle(sombra, (int((1080 - d) * k), 0), (w, h), (0, 0, 0), -1)
    im = cv2.addWeighted(sombra, 0.45, im, 0.55, 0)
    for nombre, (bx, by, bw, bh) in cajas.items():
        c = (90, 90, 255) if nombre in fuera else (120, 216, 123)
        cv2.rectangle(im, (int(bx * k), int(by * k)), (int((bx + bw) * k), int((by + bh) * k)), c, 2)
    cv2.imwrite(ruta, im)

def capa_interfaz(ruta, w=540, h=960):
    """Capa genérica (sin logos de ninguna app): columna de botones, pie con usuario y texto, barra arriba."""
    k = w / 1080; im = np.zeros((h, w, 4), np.uint8)
    blanco = (240, 240, 240, 235)
    for j, y in enumerate([1080, 1250, 1420, 1590]):
        cv2.circle(im, (int(990 * k), int(y * k)), int(44 * k), blanco, -1 if j == 0 else 3, cv2.LINE_AA)
        cv2.rectangle(im, (int(960 * k), int((y + 62) * k)), (int(1020 * k), int((y + 78) * k)), (240, 240, 240, 160), -1)
    cv2.circle(im, (int(90 * k), int(1640 * k)), int(36 * k), blanco, -1, cv2.LINE_AA)
    cv2.rectangle(im, (int(145 * k), int(1622 * k)), (int(420 * k), int(1656 * k)), blanco, -1)
    for y, x2 in [(1710, 860), (1765, 720)]:
        cv2.rectangle(im, (int(60 * k), int(y * k)), (int(x2 * k), int((y + 26) * k)), (240, 240, 240, 170), -1)
    cv2.rectangle(im, (0, int(1840 * k)), (w, h), (10, 10, 10, 200), -1)
    cv2.rectangle(im, (int(380 * k), int(70 * k)), (int(700 * k), int(100 * k)), (240, 240, 240, 150), -1)
    cv2.imwrite(ruta, im)

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "medir":
        arg = lambda n: a[a.index(n) + 1] if n in a else None
        print(json.dumps(medir(a[2], arg("--plan"), arg("--variante"), arg("--zonas")), ensure_ascii=False, indent=1))
    elif a[1] == "capa-interfaz":
        capa_interfaz(a[2])
