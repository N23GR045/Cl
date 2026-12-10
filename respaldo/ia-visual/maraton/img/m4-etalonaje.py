# Maratón IA Visual 2026-12-10 · Bloque 2 — etalonaje en 3 pasadas + Style DNA + LUT .cube
# Uso: python3 -I m4-etalonaje.py <carpeta_con_crudos> <carpeta_salida>
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
from skimage import color
from sklearn.cluster import KMeans

src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
nombres = ['a_calle', 'b_cafeteria', 'c_coche']
rng = np.random.default_rng(3)

def carga(n): return np.asarray(Image.open(f'{src}/m4-crudo-{n}.png').convert('RGB'), dtype=np.float32) / 255
def guarda(a, ruta, q=88): Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(ruta, quality=q)
def lum(a): return a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)

# PASADA 1 · Corregir a base neutra: balance de grises, exposición y contraste comunes
def neutral(a):
    m = a.reshape(-1, 3); L = lum(m)
    medios = m[(L > np.percentile(L, 20)) & (L < np.percentile(L, 80))]
    g = medios.mean(0); a = a * (g.mean() / g) ** 0.6              # mundo gris al 60 %: corrige el dominante sin borrar la luz cálida
    L = lum(a); lo, hi = np.percentile(L, 1), np.percentile(L, 99.5)
    a = (a - lo) / (hi - lo)                                      # mismos negros y blancos
    med = np.median(lum(np.clip(a, 0, 1)))
    gam = np.log(0.30) / np.log(max(med, 1e-3))                   # mediana a 0,30
    return np.clip(a, 0, 1) ** gam

# PASADA 2 · Grade «Asfalto mojado» (Style DNA): sombras petróleo, luces ámbar, negros levantados
ADN = {
    'asfalto': dict(negro=0.045, blanco=0.95, s=0.42, sombra=(-0.03, 0.015, 0.035), luz=(0.05, 0.015, -0.045), sat=0.82, naranja=1.18),
    'verano':  dict(negro=0.07, blanco=0.97, s=0.25, sombra=(0.02, 0.01, -0.02), luz=(0.04, 0.03, -0.01), sat=0.68, naranja=1.0),
}
def grade(a, p):
    x = a
    x = x + (np.sin((x - 0.5) * np.pi) * 0.5 + 0.5 - x) * p['s']  # curva en S
    L = lum(x)[..., None]
    ws = np.clip(1 - L * 2, 0, 1); wh = np.clip(L * 2 - 1, 0, 1)
    x = x + ws * np.array(p['sombra']) + wh * np.array(p['luz'])  # split toning
    hsv = color.rgb2hsv(np.clip(x, 0, 1))
    tono = hsv[..., 0]; naranja = np.exp(-((tono - 0.07) / 0.06) ** 2)
    hsv[..., 1] = np.clip(hsv[..., 1] * p['sat'] * (1 + (p['naranja'] - 1) * naranja), 0, 1)
    x = color.hsv2rgb(hsv)
    return p['negro'] + x * (p['blanco'] - p['negro'])           # negros levantados, blancos sin quemar

# PASADA 3 · Textura: halación suave, viñeta y grano (rompe el aspecto plástico)
def textura(a):
    h, w, _ = a.shape
    brillo = np.clip(lum(a) - 0.75, 0, 1)[..., None] * np.array([1.0, 0.45, 0.25])
    im = Image.fromarray((np.clip(brillo, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))
    a = a + np.asarray(im, dtype=np.float32) / 255 * 0.35
    yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    a = a * (1 - 0.22 * np.clip(r - 0.45, 0, 1) ** 1.6)[..., None]
    grano = rng.normal(0, 0.022, (h, w, 1)).astype(np.float32)
    return np.clip(a + grano * (0.6 + 0.4 * (1 - lum(a)[..., None])), 0, 1)

def media_lab(a): return color.rgb2lab(np.clip(a, 0, 1)).reshape(-1, 3).mean(0)
def dispersion(ims):
    labs = [media_lab(i) for i in ims]; c = np.mean(labs, 0)
    return float(np.mean([np.linalg.norm(l - c) for l in labs]))

res = {}; crudos = {n: carga(n) for n in nombres}
etapas = {'crudo': {}, 'neutro': {}, 'grade': {}, 'final': {}, 'verano': {}}
for n in nombres:
    a = crudos[n]; etapas['crudo'][n] = a
    b = neutral(a); etapas['neutro'][n] = b
    c = grade(b, ADN['asfalto']); etapas['grade'][n] = c
    etapas['final'][n] = textura(c)
    etapas['verano'][n] = textura(grade(b, ADN['verano']))
    for e in ('crudo', 'neutro', 'final', 'verano'):
        guarda(etapas[e][n], f'{out}/m4-{e}-{n}.jpg')
for e in etapas: res[f'dE_{e}'] = round(dispersion(list(etapas[e].values())), 1)

# Paleta del ADN: k-means en Lab sobre los tres finales
px = np.concatenate([color.rgb2lab(etapas['final'][n][::4, ::4]).reshape(-1, 3) for n in nombres])
km = KMeans(6, n_init=4, random_state=0).fit(px)
orden = np.argsort(km.cluster_centers_[:, 0]); cuenta = np.bincount(km.labels_, minlength=6)
pal = []
for i in orden:
    rgb = np.clip(color.lab2rgb(km.cluster_centers_[i][None, None])[0, 0], 0, 1)
    pal.append({'hex': '#%02X%02X%02X' % tuple((rgb * 255).round().astype(int)), 'peso': round(float(cuenta[i] / cuenta.sum()) * 100)})
res['paleta'] = pal

# LUT .cube 33³ con el grade (pasada 2) — se aplica después de neutralizar
N = 33; g = np.linspace(0, 1, N, dtype=np.float32)
b_, g_, r_ = np.meshgrid(g, g, g, indexing='ij')
ident = np.stack([r_, g_, b_], -1).reshape(-1, 1, 3)
lut = np.clip(grade(ident, ADN['asfalto']).reshape(-1, 3), 0, 1)
with open(f'{out}/m4-asfalto-mojado.cube', 'w') as f:
    f.write('TITLE "Asfalto mojado - Natural Life RP"\n# Aplicar sobre imagen ya neutralizada (pasada 1)\nLUT_3D_SIZE 33\n')
    for v in lut: f.write('%.5f %.5f %.5f\n' % tuple(v))
json.dump(res, open(f'{out}/m4-medidas.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False))
