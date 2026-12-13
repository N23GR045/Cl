# Mide (A) la geometría del reflejo y (B) el ruido/halo/saturación de variantes «slop» y «foto».
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
D = 'img/m13/'; R = {}
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
# ---------- A: reflejos ----------
for modo in ['real', 'falso']:
    d = json.load(open(D + f'm13-{modo}.json')); vp = d['vp']
    im = Image.open(D + f'm13-{modo}.png').convert('RGB'); dr = ImageDraw.Draw(im, 'RGBA'); errs = {}
    for k, p in d['puntos'].items():
        P, Q = p['P'], p['refl']
        a1 = math.atan2(Q[0] - P[0], Q[1] - P[1]); a2 = math.atan2(vp[0] - P[0], vp[1] - P[1])
        e = abs(math.degrees(a1 - a2)); errs[k] = round(e, 2)
        dx = (P[0] - Q[0]) / 1.0
        L = 900; ux, uy = math.sin(a2), math.cos(a2)
        dr.line([P, (P[0] + ux * L, P[1] + uy * L)], fill=(255, 200, 61, 150), width=2)  # hacia el punto de fuga
        col = (120, 230, 140, 255) if e < 0.5 else (255, 80, 80, 255)
        dr.line([P, Q], fill=col, width=3)
        for c in (P, Q): dr.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], outline=col, width=3)
        dr.text((P[0] + 10, P[1] - 28), f'{e:.1f}°', font=F, fill=col)
    im.save(D + f'm13-{modo}-lineas.jpg', quality=88)
    R[f'reflejo_{modo}'] = {'errores_grados': errs, 'media': round(sum(errs.values()) / len(errs), 2), 'max': max(errs.values())}
# ---------- B: ruido, halo, saturación ----------
base = np.asarray(Image.open(D + 'm13-real.png').convert('RGB')).astype(np.float32) / 255
rng = np.random.default_rng(13)
H, W, _ = base.shape
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
viñ = (1 - 0.22 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]
def grano_fisico(img, k=0.045, croma=0.25):
    # ruido de sensor: crece con la raíz de la señal lineal, más visible en sombras tras la curva
    lin = img ** 2.2; sig = np.sqrt(lin + 0.0015) * k
    nY = rng.normal(0, 1, (H, W, 1)) * sig.mean(axis=2, keepdims=True)
    nC = rng.normal(0, 1, (H, W, 3)) * sig * croma
    out = np.clip(lin + nY + nC, 0, 1) ** (1 / 2.2)
    return out
def ca(img, s=1):
    o = img.copy(); o[..., 0] = np.roll(img[..., 0], s, 1); o[..., 2] = np.roll(img[..., 2], -s, 1); return o
def sat(img, f):
    return np.asarray(ImageEnhance.Color(Image.fromarray((img * 255).astype(np.uint8))).enhance(f)).astype(np.float32) / 255
def halo(img, rad=18, amt=0.9):
    p = Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=rad, percent=int(amt * 100), threshold=0))
    return np.asarray(p).astype(np.float32) / 255
def liso(img):
    p = Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)); return np.asarray(p).astype(np.float32) / 255
V = {}
V['foto'] = ca(grano_fisico(base) * viñ)
V['slop'] = halo(sat(liso(base), 1.45))
V['sobre'] = np.clip(base + rng.normal(0, 0.07, (H, W, 1)), 0, 1)
V['deslop'] = ca(grano_fisico(sat(V['slop'], 0.69)) * viñ)
def Y(img): return 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
def ruido(img, y0, y1, x0, x1):
    y = Y(img) * 255
    from scipy.ndimage import gaussian_filter
    b = gaussian_filter(y, 3)
    return float((y - b)[y0:y1, x0:x1].std())
# zonas: sombra (suelo oscuro abajo a la izquierda) y luz (pared iluminada a la derecha)
Zs = (600, 700, 60, 300); Zl = (250, 340, 700, 820)
def borde(img):
    # halo: brillo justo fuera del hueco iluminado (columna x=500..508) frente a más lejos (440..470)
    y = Y(img) * 255; return float(y[290:370, 496:508].mean() - y[290:370, 440:470].mean())
def croma(img):
    mx, mn = img.max(2), img.min(2); m = mx > 0.15; return float(((mx - mn) / (mx + 1e-6))[m].mean())
for k, v in [('render', base)] + list(V.items()):
    s, l = ruido(v, *Zs), ruido(v, *Zl)
    R[k] = {'ruido_sombra': round(s, 2), 'ruido_luz': round(l, 2), 'cociente_sombra_luz': round(s / max(l, 1e-3), 2), 'halo': round(borde(v), 1), 'saturacion': round(croma(v), 3)}
    Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).save(D + f'm13-b-{k}.jpg', quality=90)
    # recorte ampliado de sombra + borde del hueco para ver grano y halo
    Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).crop((420, 260, 620, 400)).resize((600, 420), Image.NEAREST).save(D + f'm13-b-{k}-zoom.jpg', quality=90)
json.dump(R, open(D + 'm13-medidas.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(R, indent=1, ensure_ascii=False))
