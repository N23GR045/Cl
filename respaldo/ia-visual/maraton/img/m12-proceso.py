# Maratón IA Visual 2026-12-12 · Bloque 4 — revelado, rótulo integrado, cartel 04/04 y antiejemplo
# Uso: python3 m12-proceso.py   (lee m12/ y m10/cartas-neutra.png, escribe m12/*.jpg y m12/medidas.json)
import json, os, subprocess, difflib, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(B, 'm12'); D10 = os.path.join(B, 'm10')
# reutiliza lab / de2000 / lin / srgb de m10-medir.py sin ejecutar su parte de medidas
src = open(os.path.join(B, 'm10-medir.py')).read().split("R = {}")[0]
g = {}; exec(src.replace("D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm10')", f"D = {D10!r}"), g)
lin, srgb, lab, de2000, interior = g['lin'], g['srgb'], g['lab'], g['de2000'], g['interior']
def carga(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float64) / 255
def codigo(p):
    a = (np.asarray(Image.open(p).convert('RGB')) > 127).astype(int); return a[..., 0] * 4 + a[..., 1] * 2 + a[..., 2]
MONO, PAN, CS, LET = 4, 6, 3, 5
R = {}

# ---------- 1. Carta gris en el pecho (toma aparte) -> ganancia para la toma limpia ----------
toma, mt = lin(carga(os.path.join(D, 'toma-carta.png'))), codigo(os.path.join(D, 'mask-toma-carta.png'))
limpia, ml = lin(carga(os.path.join(D, 'limpia.png'))), codigo(os.path.join(D, 'mask-limpia.png'))
ref, mr = lin(carga(os.path.join(D10, 'cartas-neutra.png'))), codigo(os.path.join(D10, 'mask-cartas-neutra.png'))
gris_ref = ref[interior(mr, CS)].mean(0)
mono_ref = lab(srgb((ref * (gris_ref.mean() / gris_ref))[interior(mr, MONO)].mean(0)))
gan = gris_ref / toma[interior(mt, CS)].mean(0)
def de_mono(img, m): return round(de2000(mono_ref, lab(srgb(img[interior(m, MONO)].mean(0)))), 1)
R['ganancia_carta_pecho'] = [round(float(x), 3) for x in gan]
R['dE_mono'] = {'sin_corregir': de_mono(limpia, ml), 'con_carta_del_pecho': de_mono(limpia * gan, ml)}
# corrección parcial: gan**k conserva parte del ambiente de noche; ambiente = tono medio del fondo (sin figura ni letrero)
fondo_m = (ml == 0)
def tono(img):
    c = lab(srgb(img[fondo_m].mean(0))); return round(float(np.degrees(np.arctan2(c[2], c[1])) % 360), 1)
R['barrido_k'] = {str(k): dict(dE=de_mono(limpia * gan ** k, ml), tono_fondo=tono(limpia * gan ** k)) for k in (0, 0.25, 0.5, 0.65, 0.8, 1.0)}
K = float(os.environ.get('K', 0.65)); R['k_elegido'] = K
gan_total = gan; gan = gan ** K

# ---------- 2. Rótulo pintado: homografía + la luz que recibe el letrero, ANTES de corregir ----------
E = json.load(open(os.path.join(D, 'esquinas.json'))); ESQ, ALB = E['esquinas'], np.array(E['albedo'])
TXT = 'TALLER RITA · GRÚAS 24 H'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
PINTURA = np.array([0.11, 0.16, 0.24])
H0, W0 = limpia.shape[:2]; LW, LH = 1300, 250
plano = Image.new('L', (LW, LH), 0); d = ImageDraw.Draw(plano); t_ = 200
while True:
    f = ImageFont.truetype(FB, t_); bb = d.textbbox((0, 0), TXT, font=f)
    if bb[2] - bb[0] <= LW * 0.86 and bb[3] - bb[1] <= LH * 0.5: break
    t_ -= 2
d.text(((LW - (bb[2] - bb[0])) / 2 - bb[0], (LH - (bb[3] - bb[1])) / 2 - bb[1]), TXT, font=f, fill=255)
def homografia(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    return np.linalg.solve(np.array(A), np.array(dst).reshape(8))
coef = homografia(ESQ, [(0, 0), (LW, 0), (LW, LH), (0, LH)])
alfa = np.asarray(plano.transform((W0, H0), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6))).astype(float)[..., None] / 255
luz = limpia / lin(ALB)
pintada = limpia * (1 - alfa) + luz * lin(PINTURA) * alfa
rng = np.random.default_rng(12); pintada = np.clip(pintada + alfa * rng.normal(0, 0.004, pintada.shape), 0, None)
final_lin = pintada * gan
final = Image.fromarray((srgb(final_lin) * 255).astype(np.uint8)); final.save(os.path.join(D, 'paso-2-integrado.png'))
Image.fromarray((srgb(limpia) * 255).astype(np.uint8)).save(os.path.join(D, 'paso-0-bruta.jpg'), quality=88)
Image.fromarray((srgb(limpia * gan_total) * 255).astype(np.uint8)).save(os.path.join(D, 'paso-1-carta.jpg'), quality=88)
Image.fromarray((srgb(limpia * gan) * 255).astype(np.uint8)).save(os.path.join(D, 'paso-1b-parcial.jpg'), quality=88)

# antiejemplo de rótulo: texto recto, color fijo, sin luz, sobre la toma SIN corregir
ing = Image.fromarray((srgb(limpia) * 255).astype(np.uint8)); di = ImageDraw.Draw(ing)
xs = [p[0] for p in ESQ]; ys = [p[1] for p in ESQ]; ti = 60
while True:
    fi = ImageFont.truetype(FB, ti); bb = di.textbbox((0, 0), TXT, font=fi)
    if bb[2] - bb[0] <= (max(xs) - min(xs)) * 0.86: break
    ti -= 1
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
di.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), TXT, font=fi, fill=(40, 70, 140))

def ocr(im, nombre):
    x0, x1, y0, y1 = int(min(xs)) - 8, int(max(xs)) + 8, int(min(ys)) - 8, int(max(ys)) + 8
    p = f'/tmp/claude-0/m12-{nombre}.png'; im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.LANCZOS).save(p)
    best = ('', 0)
    for psm in ('6', '7', '11'):
        for lang in ('spa', 'eng'):
            t = subprocess.run(['tesseract', p, '-', '--psm', psm, '-l', lang], capture_output=True, text=True).stdout.strip().replace('\n', ' ')
            a = round(100 * difflib.SequenceMatcher(None, t.replace(' ', ''), TXT.replace(' ', '')).ratio())
            if a > best[1]: best = (t, a)
    return best
R['ocr'] = {}
for n, im in (('integrado', final), ('ingenuo', ing)):
    t, a = ocr(im, n); R['ocr'][n] = dict(texto=t, acierto=a)
# ¿el texto sigue la luz? caída izquierda/derecha de la luminancia de las letras (y del letrero vacío)
def caida(arr, m):
    xx = np.where(m.any(0))[0]; lo, hi = xx.min(), xx.max(); w = (hi - lo) * 0.12
    li = lambda c: (arr[:, int(c - w):int(c + w)][m[:, int(c - w):int(c + w)]] @ [0.2126, 0.7152, 0.0722]).mean()
    return round(float(li(lo + w) / li(hi - w)), 2)
ml_let = interior(ml, LET) & (alfa[..., 0] < 0.05)
mi = alfa[..., 0] > 0.6
ing_arr = lin(np.asarray(ing).astype(float) / 255)
mask_ing = np.abs(ing_arr - limpia).sum(2) > 0.02
R['caida_luz'] = {'letrero_vacio': caida(limpia, ml_let), 'texto_integrado': caida(pintada, mi), 'texto_ingenuo': caida(ing_arr, mask_ing)}
ang = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
R['angulo_letrero'] = round(ang(ESQ[0], ESQ[1]), 1)

# ---------- 3. Geometría frente a la serie (cámara ancla) ----------
fig = (ml == MONO) | (ml == PAN); yy, xx = np.nonzero(fig); py, px = np.nonzero(ml == PAN)
R['geometria'] = dict(cabeza_y=round(100 * py.mean() / H0, 1), centro_x=round(100 * xx.mean() / W0, 1), alto=round(100 * (yy.max() - yy.min()) / H0, 1),
                      serie_m10=json.load(open(os.path.join(D10, 'medidas.json')))['geometria']['serie']['filas'][0])

# ---------- 4. Cartel 04 / 04 con la plantilla de la serie ----------
F = '/usr/share/fonts/opentype/inter/'
def fnt(n, s): return ImageFont.truetype(F + n, s)
def lumc(c): c = lin(np.asarray(c, float) / 255); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contraste(a, b): la, lb = sorted((lumc(a), lumc(b)), reverse=True); return round((la + 0.05) / (lb + 0.05), 1)
def track(d, xy, t, f, col, tr=0):
    x, y = xy
    for ch in t: d.text((x, y), ch, font=f, fill=col); x += d.textlength(ch, font=f) + tr
W, H, MX = 1080, 1620, 84; ACC = (255, 200, 61)
def cartel(base_img, nombre, anti=False):
    b = base_img.resize((W, H), Image.LANCZOS)
    if not anti:
        # degradado de la serie, pero recortado a 330 px para no apagar el rótulo (que empieza en ~330)
        y = np.arange(H)[:, None, None]; gr = np.where(y < 330, 0.20 + 0.80 * (y / 330) ** 2.2, 1.0)
        b = Image.fromarray((np.asarray(b) * gr).astype(np.uint8)); limpio = b.copy(); d = ImageDraw.Draw(b)
        track(d, (MX, 64), 'NATURAL LIFE RP · SERIE DE INVIERNO', fnt('Inter-SemiBold.otf', 28), ACC, 5)
        d.text((MX - 6, 100), 'CIERRE', font=fnt('InterDisplay-Black.otf', 150), fill=(244, 240, 230))
        d.text((MX + 560, 196), 'la última grúa vuelve a las 6:00', font=fnt('InterDisplay-MediumItalic.otf', 30), fill=(244, 240, 230))
        d.rectangle((0, H - 118, W, H), fill=(14, 14, 16)); d.rectangle((MX, H - 118, MX + 96, H - 112), fill=ACC)
        track(d, (MX, H - 82), '04 / 04', fnt('Inter-Bold.otf', 34), ACC, 2)
        t2 = 'Rita · la de la grúa'; f2 = fnt('Inter-Medium.otf', 30)
        d.text((W - MX - d.textlength(t2, font=f2), H - 78), t2, font=f2, fill=(200, 196, 186))
        fondo = np.asarray(limpio.crop((MX, 120, MX + 540, 250))).reshape(-1, 3).mean(0)
        c = contraste((244, 240, 230), fondo)
    else:
        d = ImageDraw.Draw(b); f = fnt('Inter-Thin.otf', 120); t = 'CIERRE'
        bb = d.textbbox(((W - d.textlength(t, font=f)) / 2, 560), t, font=f)
        fondo = np.asarray(b.crop(bb)).reshape(-1, 3).mean(0)
        d.text(((W - d.textlength(t, font=f)) / 2, 560), t, font=f, fill=(255, 230, 120))
        fs = fnt('Inter-Medium.otf', 36); s = 'la última grúa vuelve a las 6:00'
        d.text(((W - d.textlength(s, font=fs)) / 2, 720), s, font=fs, fill=(255, 230, 120))
        c = contraste((255, 230, 120), fondo)
    b.save(os.path.join(D, nombre), quality=88); return c
R['contraste_titulo'] = {'cartel': cartel(final, 'cartel-04.jpg'), 'anti': cartel(ing, 'cartel-anti.jpg', anti=True)}
json.dump(R, open(os.path.join(D, 'medidas.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
