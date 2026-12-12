# Maratón IA Visual 2026-12-12 · Bloque 1 — medidas y carteles de la serie
# Uso: python3 m10-medir.py   (lee m10/*.png, escribe m10/*.jpg y m10/medidas.json)
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm10')
F = '/usr/share/fonts/opentype/inter/'
def fnt(n, s): return ImageFont.truetype(F + n, s)
def carga(n): return np.asarray(Image.open(os.path.join(D, n)).convert('RGB')).astype(np.float64) / 255
def codigo(n):
    a = (np.asarray(Image.open(os.path.join(D, n)).convert('RGB')) > 127).astype(int)
    return a[..., 0] * 4 + a[..., 1] * 2 + a[..., 2]
MONO, PAN, CI, CD, CS = 4, 6, 2, 1, 3
def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
def lab(rgb):
    r = lin(np.asarray(rgb, float))
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    x = M @ r / np.array([0.95047, 1.0, 1.08883])
    f = np.where(x > 216 / 24389, np.cbrt(x), (24389 / 27 * x + 16) / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])
def de2000(a, b):
    L1, a1, b1 = a; L2, a2, b2 = b
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2); Cm = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1 = np.degrees(np.arctan2(b1, a1p)) % 360; h2 = np.degrees(np.arctan2(b2, a2p)) % 360
    dL, dC = L2 - L1, C2p - C1p
    dh = h2 - h1; dh = dh - 360 if dh > 180 else (dh + 360 if dh < -180 else dh)
    dH = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lm, Cpm = (L1 + L2) / 2, (C1p + C2p) / 2
    hm = (h1 + h2) / 2 if abs(h1 - h2) <= 180 else (h1 + h2 + 360) / 2
    T = 1 - .17 * np.cos(np.radians(hm - 30)) + .24 * np.cos(np.radians(2 * hm)) + .32 * np.cos(np.radians(3 * hm + 6)) - .2 * np.cos(np.radians(4 * hm - 63))
    SL = 1 + .015 * (Lm - 50) ** 2 / np.sqrt(20 + (Lm - 50) ** 2); SC = 1 + .045 * Cpm; SH = 1 + .015 * Cpm * T
    RT = -2 * np.sqrt(Cpm ** 7 / (Cpm ** 7 + 25 ** 7)) * np.sin(np.radians(60 * np.exp(-((hm - 275) / 25) ** 2)))
    return float(np.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH)))
def interior(m, v):
    k = (m == v).astype(np.uint8) * 255
    k = np.asarray(Image.fromarray(k).filter(ImageFilter.MinFilter(5))) > 0
    return k
def media(img, msk): return img[msk].mean(0)
R = {}

# ---------- Pieza B: dónde va la carta gris ----------
img, msk = carga('cartas-noche.png'), codigo('mask-cartas-noche.png')
ref, mref = carga('cartas-neutra.png'), codigo('mask-cartas-neutra.png')
L = lin(img); Lr = lin(ref)
gris_ref = media(Lr, interior(mref, CS))           # la carta en luz neutra = el gris objetivo
mono_ref = srgb(media(Lr, interior(mref, MONO)))
ganancia_ref = gris_ref.mean() / gris_ref          # equilibrio de la propia referencia
mono_ref = srgb(media(Lr * ganancia_ref, interior(mref, MONO)))
Lref = lab(mono_ref)
cartas = {}
for nombre, v in (('Sin carta', None), ('Carta a la izquierda (farola de sodio)', CI), ('Carta a la derecha (escaparate azul)', CD), ('Carta en el pecho de Rita', CS)):
    if v is None: g = np.ones(3)
    else:
        c = media(L, interior(msk, v)); g = gris_ref / c
    corr = L * g
    m = srgb(media(corr, interior(msk, MONO)))
    Lm = lab(m)
    cartas[nombre] = dict(ganancia=[round(x, 3) for x in g], mono_rgb=[int(x * 255) for x in m],
                          L=round(float(Lm[0]), 1), tono=round(float(np.degrees(np.arctan2(Lm[2], Lm[1])) % 360), 1),
                          dE=round(de2000(Lref, Lm), 1))
    if v is not None:
        Image.fromarray((srgb(corr) * 255).astype(np.uint8)).save(os.path.join(D, f'corr-{"izq" if v == CI else "der" if v == CD else "pecho"}.jpg'), quality=86)
R['referencia_mono_rgb'] = [int(x * 255) for x in mono_ref]
R['cartas'] = cartas

# ---------- Pieza A: la serie ----------
ESC = ['noche', 'taller', 'cafeteria']
geo = {}
for tipo in ('serie', 'libre'):
    filas = []
    for e in ESC:
        m = codigo(f'mask-{tipo}-{e}.png'); H, W = m.shape
        fig = (m == MONO) | (m == PAN)
        ys, xs = np.nonzero(fig)
        py, px = np.nonzero(m == PAN)
        filas.append(dict(escena=e, cabeza_y=round(100 * py.mean() / H, 1), centro_x=round(100 * xs.mean() / W, 1),
                          alto=round(100 * (ys.max() - ys.min()) / H, 1)))
    arr = {k: np.array([f[k] for f in filas]) for k in ('cabeza_y', 'centro_x', 'alto')}
    geo[tipo] = dict(filas=filas, rango={k: round(float(v.max() - v.min()), 1) for k, v in arr.items()})
R['geometria'] = geo

# carteles
W, H = 1080, 1620; MX = 84
TXT = {'noche': ('GRÚA', 'sale a las 22:00', '01', (255, 178, 74)),
       'taller': ('TALLER', 'abre a las 8:00', '02', (150, 205, 255)),
       'cafeteria': ('CAFÉ', 'cierra a las 6:00', '03', (255, 200, 61))}
def lum(c):
    c = lin(np.asarray(c, float) / 255); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contraste(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
def track(d, xy, t, f, col, tr=0):
    x, y = xy
    for ch in t:
        d.text((x, y), ch, font=f, fill=col); x += d.textlength(ch, font=f) + tr
def fondo_bajo(base, caja):
    a = np.asarray(base.crop(caja)).reshape(-1, 3).astype(float); return a.mean(0)
cont = {}
for e in ESC:
    titulo, sub, num, acc = TXT[e]
    base = Image.open(os.path.join(D, f'serie-{e}.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    # degradado oscuro arriba (mismo en los tres): 0-680 px
    g = np.ones((H, W, 1)); y = np.arange(H)[:, None, None]
    g = np.where(y < 680, 0.20 + 0.80 * (y / 680) ** 2.2, 1.0)
    b = Image.fromarray((np.asarray(base) * g).astype(np.uint8))
    limpio = b.copy()
    d = ImageDraw.Draw(b)
    track(d, (MX, 92), 'NATURAL LIFE RP · SERIE DE INVIERNO', fnt('Inter-SemiBold.otf', 28), acc, 5)
    d.text((MX - 8, 138), titulo, font=fnt('InterDisplay-Black.otf', 190), fill=(244, 240, 230))
    d.text((MX, 372), sub, font=fnt('InterDisplay-MediumItalic.otf', 58), fill=(244, 240, 230))
    # pie: barra fija
    d.rectangle((0, H - 118, W, H), fill=(14, 14, 16))
    d.rectangle((MX, H - 118, MX + 96, H - 112), fill=acc)
    track(d, (MX, H - 82), f'{num} / 03', fnt('Inter-Bold.otf', 34), acc, 2)
    t2 = 'Rita · la de la grúa'; f2 = fnt('Inter-Medium.otf', 30)
    d.text((W - MX - d.textlength(t2, font=f2), H - 78), t2, font=f2, fill=(200, 196, 186))
    b.save(os.path.join(D, f'cartel-{e}.jpg'), quality=88)
    cont[e] = round(contraste((244, 240, 230), fondo_bajo(limpio, (MX, 160, MX + 600, 330))), 1)
# antiejemplo: cada cartel compuesto por separado
ANTI = {'noche': dict(t='GRÚA', f=('Inter-Thin.otf', 150), xy='centro', y=700, col=(255, 230, 120), sub=('sale a las 22:00', 40, 870)),
        'taller': dict(t='TALLER', f=('InterDisplay-Bold.otf', 120), xy='izq', y=1250, col=(255, 255, 255), sub=('abre a las 8:00', 52, 1390)),
        'cafeteria': dict(t='CAFÉ', f=('InterDisplay-Black.otf', 240), xy='der', y=60, col=(120, 70, 30), sub=('cierra a las 6:00', 34, 320))}
cont_anti = {}
for e in ESC:
    a = ANTI[e]
    b = Image.open(os.path.join(D, f'libre-{e}.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(b); f = fnt(*a['f']); tw = d.textlength(a['t'], font=f)
    x = {'centro': (W - tw) / 2, 'izq': 40, 'der': W - tw - 30}[a['xy']]
    d.text((x, a['y']), a['t'], font=f, fill=a['col'])
    s, ss, sy = a['sub']; fs = fnt('Inter-Medium.otf', ss)
    d.text(((W - d.textlength(s, font=fs)) / 2, sy), s, font=fs, fill=a['col'])
    b.save(os.path.join(D, f'anti-{e}.jpg'), quality=88)
    bb = d.textbbox((x, a['y']), a['t'], font=f)
    cont_anti[e] = round(contraste(a['col'], fondo_bajo(Image.open(os.path.join(D, f'libre-{e}.png')).convert('RGB').resize((W, H)), tuple(int(v) for v in bb))), 1)
R['contraste_titulo'] = dict(serie=cont, anti=cont_anti)
json.dump(R, open(os.path.join(D, 'medidas.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
