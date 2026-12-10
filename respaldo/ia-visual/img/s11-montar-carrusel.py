# IA Visual · Sesión 11 — etalonaje con el Style DNA «Asfalto mojado» y montaje del carrusel 4:5.
# Uso: python3 -I s11-montar-carrusel.py <carpeta_renders> <carpeta_salida>
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage import color

src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(11)
SW, SH = 1080, 1350
def lum(a): return a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)

# Mismo ADN que el Bloque 2 del maratón (copiado palabra por palabra en números)
P = dict(negro=0.045, blanco=0.95, s=0.42, sombra=(-0.03, 0.015, 0.035), luz=(0.05, 0.015, -0.045), sat=0.82, naranja=1.12)
def grade(a):
    x = a + (np.sin((a - 0.5) * np.pi) * 0.5 + 0.5 - a) * P['s']
    L = lum(x)[..., None]; ws = np.clip(1 - L * 2, 0, 1); wh = np.clip(L * 2 - 1, 0, 1)
    x = x + ws * np.array(P['sombra']) + wh * np.array(P['luz'])
    hsv = color.rgb2hsv(np.clip(x, 0, 1)); t = hsv[..., 0]
    nar = np.exp(-((t - 0.07) / 0.06) ** 2)
    hsv[..., 1] = np.clip(hsv[..., 1] * P['sat'] * (1 + (P['naranja'] - 1) * nar), 0, 1)
    return P['negro'] + color.hsv2rgb(hsv) * (P['blanco'] - P['negro'])
def textura(a, semilla_vineta=True):
    h, w, _ = a.shape
    brillo = np.clip(lum(a) - 0.72, 0, 1)[..., None] * np.array([1.0, 0.45, 0.25])
    im = Image.fromarray((np.clip(brillo, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    a = a + np.asarray(im, dtype=np.float32) / 255 * 0.35
    if semilla_vineta:
        yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
        a = a * (1 - 0.22 * np.clip(r - 0.45, 0, 1) ** 1.6)[..., None]
    g = rng.normal(0, 0.02, (h, w, 1)).astype(np.float32)
    return np.clip(a + g * (0.6 + 0.4 * (1 - lum(a)[..., None])), 0, 1)
def exposicion_comun(a, objetivo=0.24):
    med = np.median(lum(a)); return np.clip(a, 0, 1) ** (np.log(objetivo) / np.log(max(med, 1e-3)))

def carga(n, size):
    im = Image.open(f'{src}/s11-{n}.png').convert('RGB').resize(size, Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255
def guarda(a, ruta): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(ruta, quality=90)

# Panorámica: se etaloniza ENTERA y luego se corta (si cortas antes, la viñeta deja una costura)
pano = carga('pano', (SW * 2, SH))
crudos = {'1': pano[:, :SW], '2': pano[:, SW:]}
pano_g = textura(grade(exposicion_comun(pano)), semilla_vineta=False)
yy, xx = np.mgrid[0:SH, 0:SW * 2]; r = np.hypot((xx - SW) / SW, (yy - SH / 2) / (SH / 2))
pano_g *= (1 - 0.22 * np.clip(r - 0.45, 0, 1) ** 1.6)[..., None]
laminas = {'1': pano_g[:, :SW], '2': pano_g[:, SW:]}
for k, n in (('3', 'medio'), ('4', 'primer'), ('5', 'cierre')):
    c = carga(n, (SW, SH)); crudos[k] = c; laminas[k] = textura(grade(exposicion_comun(c)))

def media_lab(a): return color.rgb2lab(np.clip(a, 0, 1)).reshape(-1, 3).mean(0)
def dispersion(d):
    labs = [media_lab(v) for v in d.values()]; c = np.mean(labs, 0)
    return round(float(np.mean([np.linalg.norm(l - c) for l in labs])), 1)
costura = float(np.abs(laminas['1'][:, -1] - laminas['2'][:, 0]).mean() * 255)
vecinas = float(np.abs(laminas['1'][:, -3] - laminas['1'][:, -2]).mean() * 255)
medidas = dict(dispersion_crudo=dispersion(crudos), dispersion_adn=dispersion(laminas), salto_costura_8bit=round(costura, 2), salto_columnas_vecinas_8bit=round(vecinas, 2))

# ---------- Tipografía: un sistema, cinco láminas ----------
F = '/usr/share/fonts/opentype/inter/'
def f(peso, t): return ImageFont.truetype(F + {'b': 'InterDisplay-Bold.otf', 'sb': 'InterDisplay-SemiBold.otf', 'm': 'Inter-Medium.otf'}[peso], t)
ACENTO = (255, 200, 61); BLANCO = (244, 238, 228); M = 84
TEXTOS = {
    '1': ('22:47', 'Alguien ha dejado\nun coche en\nmi puerta.'),
    '2': ('', 'Sin nota.\nSin llaves.\nCon el capó abierto.'),
    '3': ('VERA · MECÁNICA', 'Tres años arreglando\nlo que otros dejan\ntirado.'),
    '4': ('', 'Esta noche\nno cierra.'),
    '5': ('¿QUÉ LE PASA AL COCHE?', 'Tu diagnóstico,\nen comentarios.\nMañana, en el servidor.'),
}
def sombra_texto(img, box_h, arriba=True):
    a = np.asarray(img, dtype=np.float32) / 255; h = a.shape[0]
    y = np.arange(h)[:, None, None] / h
    m = np.clip((box_h - y) / box_h, 0, 1) if arriba else np.clip((y - (1 - box_h)) / box_h, 0, 1)
    return Image.fromarray(((a * (1 - .55 * m ** 1.4)) * 255).astype(np.uint8))
def rotula(k, arr):
    img = Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8))
    abajo = k in ('3', '4', '5')
    img = sombra_texto(img, .42, arriba=not abajo); d = ImageDraw.Draw(img)
    etiqueta, titular = TEXTOS[k]
    ft = f('b', 74 if k != '4' else 92); lineas = titular.split('\n'); lh = int(ft.size * 1.08)
    bloque = len(lineas) * lh + (70 if etiqueta else 0)
    y = M + 40 if not abajo else SH - M - 90 - bloque
    if etiqueta:
        d.rectangle([M, y + 8, M + 44, y + 14], fill=ACENTO)
        d.text((M + 60, y - 6), etiqueta, font=f('sb', 30), fill=ACENTO); y += 70
    for ln in lineas:
        d.text((M, y), ln, font=ft, fill=BLANCO); y += lh
    # Pie común: progreso + nombre del servidor (texto, no logotipo)
    for i in range(5):
        x = M + i * 26; on = str(i + 1) == k
        d.rounded_rectangle([x, SH - M - 4, x + (18 if on else 10), SH - M + 6], 5, fill=ACENTO if on else (244, 238, 228, 90))
    pie = 'Natural Life RP · rol en GTA'
    d.text((SW - M - d.textlength(pie, font=f('m', 26)), SH - M - 12), pie, font=f('m', 26), fill=(214, 206, 192))
    if k in ('1', '2', '3', '4'):   # flecha de deslizar en el borde (solo hasta la penúltima)
        cx, cy = SW - 54, SH // 2
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], outline=(244, 238, 228), width=3)
        d.line([cx - 10, cy, cx + 10, cy], fill=(244, 238, 228), width=4)
        d.line([cx + 2, cy - 9, cx + 11, cy], fill=(244, 238, 228), width=4); d.line([cx + 2, cy + 9, cx + 11, cy], fill=(244, 238, 228), width=4)
    return img

for k in '12345':
    guarda(laminas[k], f'{out}/s11-lamina{k}-limpia.jpg')
    rotula(k, laminas[k]).save(f'{out}/s11-lamina{k}.jpg', quality=90)
guarda(crudos['3'], f'{out}/s11-crudo-medio.jpg')
# Tira de control: las cinco láminas seguidas, como se ven al deslizar
tira = Image.new('RGB', (SW * 5 + 40 * 4, SH), (16, 16, 18))
for i, k in enumerate('12345'):
    tira.paste(Image.open(f'{out}/s11-lamina{k}.jpg'), (i * (SW + 40), 0))
tira.resize((tira.width // 3, SH // 3), Image.LANCZOS).save(f'{out}/s11-tira.jpg', quality=88)
json.dump(medidas, open(f'{out}/s11-medidas.json', 'w'), indent=1); print(medidas)
