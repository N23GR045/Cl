# Maratón IA Visual 2026-12-11 · Bloque 3 — mide la corrección por zonas y prepara la pila anti-plástico
# Entrada: m8/escena.png, m8/neutra.png, m8/mascara.png  ·  Salida: m8/*.png y m8/medidas.json
import json, sys, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '.')
exec(open('m7-medir.py').read().split('res = {}')[0].split("D = sys.argv")[0])  # lin, srgb, lab
src = open('m7-medir.py').read()
exec(src[src.index('def lin'):src.index('res = {}')])
D = 'm8'
ld = lambda f: np.asarray(Image.open(f'{D}/{f}').convert('RGB')).astype(float)
esc, neu, m = lin(ld('escena.png')), lin(ld('neutra.png')), ld('mascara.png').astype(int)
R, G, B = m[..., 0] > 128, m[..., 1] > 128, m[..., 2] > 128
mono, pan, cW, cC = R & ~G, R & G, G & ~R & ~B, B & ~R & ~G
H, W = mono.shape
xs = np.arange(W)[None, :].repeat(H, 0)
cw, cc = esc[cW].mean(0), esc[cC].mean(0)
obj = neu[cW | cC].mean(0)                      # gris de la carta bajo luz neutra = objetivo
def corr(ilum): return esc * (obj / np.maximum(ilum, 1e-4))
def save(a, n): Image.fromarray(srgb(a).astype('uint8')).save(f'{D}/{n}.png')
# A · global con una carta (la del sodio)
A = corr(np.broadcast_to(cw, esc.shape))
# B · dos cartas + degradado lineal (como el filtro graduado de Lightroom) entre los centros de las cartas
xw, xc = xs[cW].mean(), xs[cC].mean()
wB = np.clip((xc - xs) / (xc - xw), 0, 1)
ilB = wB[..., None] * cw + (1 - wB[..., None]) * cc
Bc = corr(ilB)
# C · dos cartas + máscara de rango por color (log R/B del propio píxel, muy suavizada)
lr = lambda c: np.log(np.maximum(c[..., 0], 1e-4) / np.maximum(c[..., 2], 1e-4))
lw, lc = lr(cw), lr(cc)
bl = np.stack([np.asarray(Image.fromarray((esc[..., i] * 255).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(30))).astype(float) / 255 for i in range(3)], -1)
wC = np.clip((lr(bl) - lc) / (lw - lc), 0, 1)
ilC = wC[..., None] * cw + (1 - wC[..., None]) * cc
Cc = corr(ilC)
# D · B + máscara radial local en la cabeza (pincel de Lightroom): allí manda la farola
py, px = np.argwhere(pan).mean(0)
rad = np.exp(-((xs - px) ** 2 + (np.arange(H)[:, None] - py) ** 2) / (2 * 38 ** 2))
wD = np.clip(wB + rad * (1 - wB), 0, 1)
Dc = corr(wD[..., None] * cw + (1 - wD[..., None]) * cc)
for a, n in ((A, 'A-global'), (Bc, 'B-degradado'), (Cc, 'C-rango'), (Dc, 'D-degradado-radial')): save(a, n)
for w, n in ((wB, 'w-degradado'), (wC, 'w-rango'), (wD, 'w-radial')):
    Image.fromarray((np.stack([w, w * 0.78, 0.24 * (1 - w)], -1) * 255).astype('uint8')).save(f'{D}/{n}.png')
hue = lambda l: round(float(np.degrees(np.arctan2(l[2], l[1])) % 360), 1)
ref = {k: lab(neu[s].mean(0)) for k, s in (('mono', mono), ('panuelo', pan))}
res = {}
for n, img in (('bruto', esc), ('A · global, 1 carta', A), ('B · 2 cartas + degradado', Bc), ('C · 2 cartas + rango de color', Cc), ('D · degradado + radial en la cabeza', Dc)):
    r = {}
    for k, s in (('mono', mono), ('panuelo', pan)):
        l = lab(img[s].mean(0))
        r[k] = dict(lab=l.round(1).tolist(), de=round(de2000(ref[k], l), 1), tono=hue(l), dtono=round((hue(l) - hue(ref[k]) + 180) % 360 - 180, 1))
    # mitad izquierda y derecha del mono (la luz cambia dentro de la prenda)
    xm = xs[mono].mean()
    li, ld_ = lab(img[mono & (xs < xm)].mean(0)), lab(img[mono & (xs >= xm)].mean(0))
    r['mono_izq_der'] = round(de2000(li, ld_), 1)
    res[n] = r
ref_d = {k: dict(lab=v.round(1).tolist(), tono=hue(v)) for k, v in ref.items()}
# ---- pieza 2: pila anti-plástico sobre la versión D ----
base = srgb(Dc)
rng = np.random.default_rng(7)
def hp(a):  # energía de alta frecuencia (desv. típica del paso alto) en luces y sombras del fondo
    g = a.mean(-1); bl_ = np.asarray(Image.fromarray(g.clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2))).astype(float)
    d = g - bl_; fondo = ~(mono | pan | cW | cC)
    sombra, luzz = fondo & (g < 50), fondo & (g > 110)
    return dict(sombras=round(float(d[sombra].std()), 2), luces=round(float(d[luzz].std()), 2), mono=round(float(d[mono].std()), 2))
pila = {}
v0 = base.copy(); pila['0 · render limpio (plástico)'] = (v0, hp(v0))
# 1 · suavizado extra al 100 % (el error típico): más plástico aún
sua = np.stack([np.asarray(Image.fromarray(base[..., i].astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(float) for i in range(3)], -1)
v1 = sua; pila['1 · suavizado al 100 %'] = (v1, hp(v1))
# 2 · grano de luminancia que depende del tono (más en sombras, como un sensor a ISO 1600)
L = base.mean(-1, keepdims=True) / 255
gr = rng.normal(0, 1, base.shape[:2])[..., None]
gr = np.asarray(Image.fromarray(((gr[..., 0] * 40) + 128).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.6))).astype(float)[..., None] - 128
v2 = (base + gr / 40 * (2.0 + 5.0 * (1 - L))).clip(0, 255); pila['2 · grano según tono'] = (v2, hp(v2))
# 3 · textura local + aclarar/oscurecer (dodge & burn) al 65 % de opacidad
det = base - np.stack([np.asarray(Image.fromarray(base[..., i].astype('uint8')).filter(ImageFilter.GaussianBlur(6))).astype(float) for i in range(3)], -1)
yy = np.arange(H)[:, None] / H
db = (1 + 0.10 * np.exp(-((xs - xs[mono].mean()) ** 2 + ((yy * H) - np.argwhere(mono)[:, 0].mean()) ** 2) / (2 * 160 ** 2)) - 0.12 * (yy > 0.82))[..., None]
v3 = ((base + 0.35 * det) * db).clip(0, 255)
v3 = base + 0.65 * (v3 - base)
v3 = (v3 + gr / 40 * (2.0 + 5.0 * (1 - L))).clip(0, 255); pila['3 · textura + luces y sombras al 65 % + grano'] = (v3, hp(v3))
for i, (k, (v, _)) in enumerate(pila.items()): Image.fromarray(v.astype('uint8')).save(f'{D}/pila-{i}.jpg', quality=88)
out = dict(cartas=dict(calida=srgb(cw).round().tolist(), fria=srgb(cc).round().tolist(), objetivo=srgb(obj).round().tolist()),
           referencia=ref_d, metodos=res, pila={k: v[1] for k, v in pila.items()}, umbral=dict(de=5.0, tono=10.0))
json.dump(out, open(f'{D}/medidas.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False, indent=1))
