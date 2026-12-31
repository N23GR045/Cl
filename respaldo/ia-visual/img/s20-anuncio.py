# IA Visual · Sesión 20 — Medidor de anuncio corto 9:16 (sirve con cualquier MP4 vertical, también ajeno).
# Novedad frente a s19-gancho.py: ya no necesita el plan del montaje. Lee los textos con OCR (Tesseract)
# cada 0,25 s y con eso comprueba zona segura, palabras del gancho, marca, llamada a la acción y portada 3:4.
#
#   python3 s20-anuncio.py clip.mp4 --marca "NATURAL LIFE" --cta "Discord" [--png salida.png] [--json salida.json]
#
# Pruebas (umbrales en UMBRAL; zonas de s19: TikTok, Reels y Shorts, se toma el margen mayor):
#   gancho      → las cuatro de s19 (arranca en marcha ≤0,25 s, energía, contraste, sonido ≤0,5 s)
#   palabras    → el texto del primer medio segundo tiene de 1 a 7 palabras
#   zona_segura → ninguna palabra leída cae fuera de 60..960 x 210..1600 (en 1080x1920)
#   marca_3s    → la marca se lee antes de 3,5 s
#   cta_3s      → la llamada a la acción se lee seguida 3 s o más y sigue en el último fotograma
#   portada_3_4 → el texto del primer fotograma con texto cabe en el recorte 3:4 central (y 240..1680)
#   sonoridad   → integrado entre -17,5 y -14,5 LUFS y pico real ≤ -1 dBTP
import sys, os, re, json, subprocess, tempfile, importlib.util, unicodedata
import numpy as np
import cv2

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("s19", os.path.join(AQUI, "s19-gancho.py"))
s19 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s19)
ARR, ABA, IZQ, DER = s19.COMUN                       # 210, 320, 60, 120
UMBRAL = {"palabras": 7, "marca_s": 3.5, "cta_s": 3.0, "lufs": (-17.5, -14.5), "tp": -1.0, "paso": 0.25, "conf": 60}   # conf 60: por debajo, el neón se lee como «ES»
R34 = (240, 1680)                                    # recorte 3:4 centrado de 1080x1920 (1080x1440)

def normal(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

def ocr(img_bgr):
    """Palabras leídas con su caja en coordenadas 1080x1920."""
    h, w = img_bgr.shape[:2]; k = 1080 / w
    big = cv2.resize(img_bgr, (1080, int(h * k)), interpolation=cv2.INTER_CUBIC)
    g = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    pal = []
    # psm 3 (página) lee bloques como un botón con texto oscuro; psm 11 (disperso) lee rótulos sueltos sobre la escena,
    # también invertido para texto claro sobre fondo oscuro
    for psm, inv in (("3", False), ("11", False), ("11", True)):
        im = 255 - g if inv else g
        with tempfile.NamedTemporaryFile(suffix=".png") as f:
            cv2.imwrite(f.name, im)
            r = subprocess.run(["tesseract", f.name, "stdout", "-l", "spa", "--psm", psm, "tsv"], capture_output=True, text=True)
        for ln in r.stdout.splitlines()[1:]:
            c = ln.split("\t")
            if len(c) < 12 or not c[11].strip(): continue
            conf = float(c[10]); txt = re.sub(r"[^\wáéíóúüñ¿?¡!.]", "", c[11], flags=re.I)
            if conf < UMBRAL["conf"] or len(re.sub(r"\W", "", txt)) < 2: continue
            if len(re.sub(r"\W", "", txt)) <= 3 and conf < 80: continue   # palabras cortas: solo si son muy claras (el neón da «NS», «Me»)
            x, y, bw, bh = map(int, c[6:10])
            if any(abs(x - p["x"]) < 12 and abs(y - p["y"]) < 12 for p in pal): continue
            pal.append({"t": txt, "x": x, "y": y, "w": bw, "h": bh, "conf": conf})
    return pal

def sonoridad(ruta):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", ruta, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)

def medir(ruta, marca, cta, png=None):
    base = s19.medir(ruta)                                     # pruebas del primer segundo (s19)
    cap = cv2.VideoCapture(ruta); fps = cap.get(cv2.CAP_PROP_FPS) or 24
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); dur = total / fps
    muestras = []
    t = 0.0
    while t < dur:
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(total - 1, int(round(t * fps)))); ok, fr = cap.read()
        if not ok: break
        muestras.append((round(t, 2), fr, ocr(fr))); t += UMBRAL["paso"]
    cap.set(cv2.CAP_PROP_POS_FRAMES, total - 1); ok, ult = cap.read()
    ult_pal = ocr(ult) if ok else []
    m_tok, c_tok = [normal(x) for x in marca.split()], normal(cta)
    tiene = lambda pal, toks: all(any(tk in normal(p["t"]) for p in pal) for tk in toks)
    # palabras del gancho: lo leído en t < 0.5 s
    gancho_pal = {normal(p["t"]) for (t, _, pal) in muestras if t < 0.5 for p in pal}
    # zona segura: todas las palabras de todas las muestras
    fuera = [(t, p["t"]) for (t, _, pal) in muestras for p in pal
             if p["x"] < IZQ or p["x"] + p["w"] > 1080 - DER or p["y"] < ARR or p["y"] + p["h"] > 1920 - ABA]
    t_marca = next((t for (t, _, pal) in muestras if tiene(pal, m_tok)), None)
    racha = mejor = 0.0
    for (t, _, pal) in muestras:
        racha = racha + UMBRAL["paso"] if tiene(pal, [c_tok]) else 0.0; mejor = max(mejor, racha)
    cta_final = tiene(ult_pal, [c_tok])
    portada = next(((t, fr, pal) for (t, fr, pal) in muestras if pal), None)
    port_fuera = [p["t"] for p in (portada[2] if portada else []) if p["y"] < R34[0] or p["y"] + p["h"] > R34[1]]
    lufs, tp = sonoridad(ruta)
    pr = dict(base["pruebas"])
    pr["palabras_gancho"] = 1 <= len(gancho_pal) <= UMBRAL["palabras"]
    pr["zona_segura"] = not fuera
    pr["marca_3s"] = t_marca is not None and t_marca <= UMBRAL["marca_s"]
    pr["cta_3s"] = mejor >= UMBRAL["cta_s"] and cta_final
    pr["portada_3_4"] = portada is not None and not port_fuera
    pr["sonoridad"] = lufs is not None and UMBRAL["lufs"][0] <= lufs <= UMBRAL["lufs"][1] and tp is not None and tp <= UMBRAL["tp"]
    res = {"clip": os.path.basename(ruta), "duracion": round(dur, 2), "t_mov": base["t_mov"], "t_sonido": base["t_sonido"],
           "energia_1s": base["energia_1s"], "contraste_f0": base["contraste_f0"],
           "palabras_gancho": sorted(gancho_pal), "fuera_de_zona": fuera[:8], "n_fuera": len(fuera),
           "t_marca": t_marca, "cta_seguida_s": mejor, "cta_en_ultimo": cta_final,
           "portada_t": portada[0] if portada else None, "portada_fuera_3_4": port_fuera,
           "lufs": lufs, "pico_dbtp": tp, "pruebas": pr}
    res["veredicto"] = "listo" if all(pr.values()) else "falla: " + ", ".join(k for k, v in pr.items() if not v)
    if png and portada: dibujar(portada[1], portada[2], png)
    return res

def dibujar(fr, pal, ruta):
    h, w = fr.shape[:2]; k = w / 1080; im = fr.copy()
    cv2.rectangle(im, (int(IZQ * k), int(ARR * k)), (int((1080 - DER) * k), int((1920 - ABA) * k)), (255, 220, 120), 1)
    cv2.rectangle(im, (1, int(R34[0] * k)), (w - 2, int(R34[1] * k)), (255, 255, 255), 1, cv2.LINE_4)
    for p in pal:
        dentro = IZQ <= p["x"] and p["x"] + p["w"] <= 1080 - DER and ARR <= p["y"] and p["y"] + p["h"] <= 1920 - ABA
        cv2.rectangle(im, (int(p["x"] * k), int(p["y"] * k)), (int((p["x"] + p["w"]) * k), int((p["y"] + p["h"]) * k)),
                      (90, 220, 90) if dentro else (60, 60, 255), 2)
    cv2.imwrite(ruta, im)

if __name__ == "__main__":
    a = sys.argv
    if len(a) < 2: print(__doc__ or "uso: s20-anuncio.py clip.mp4 --marca X --cta Y"); sys.exit(1)
    op = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    r = medir(a[1], op("--marca", "NATURAL LIFE"), op("--cta", "Discord"), op("--png"))
    js = json.dumps(r, ensure_ascii=False, indent=1)
    if op("--json"): open(op("--json"), "w").write(js)
    print(js)
