# Maratón IA Visual 2026-12-11 · Bloque 4 — proceso del cartel de Rita
# Entrada: renders de m9-cartel.py. Salida: m9/paso-*.jpg, m9/cartel*.jpg y m9/medidas.json
# Pasos: 1 cartas grises -> ganancias izquierda/derecha -> degradado horizontal (método D del bloque 3)
#        2 exposición: se parte de la toma protegida (-2,4 EV) y se sube +0,8 EV con hombro suave
#        3 pila anti-plástico al 65 %: grano con estructura (dos escalas), más fuerte en sombras
#        4 etalonaje suave (sodio / cian) y cartel con titular en el espacio negativo
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm9')
ld = lambda f: np.asarray(Image.open(os.path.join(D, f)).convert('RGB')).astype(np.float64) / 255
def lin(s): return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
def lab(rgb):
    l = lin(rgb); M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    x = l @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def save(a, f, q=92): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(D, f), quality=q)

cartas = ld('toma-cartas.png'); limpia = ld('limpia.png'); prot = ld('protegida.png'); neutra = ld('neutra.png')
m = np.asarray(Image.open(os.path.join(D, 'mascara.png')).convert('RGB')) > 128
zona = {'mono': m[..., 0] & ~m[..., 1] & ~m[..., 2], 'panuelo': m[..., 0] & m[..., 1] & ~m[..., 2],
        'cartaW': ~m[..., 0] & m[..., 1] & ~m[..., 2], 'cartaC': ~m[..., 0] & ~m[..., 1] & m[..., 2]}
H, W = m.shape[:2]
med = {k: int(v.sum()) for k, v in zona.items()}

# 1 · ganancias por carta (en lineal) y degradado entre sus centros
def gan(z):
    c = lin(cartas[z]).mean(0); return c.mean() / c, c
gW, cWl = gan(zona['cartaW']); gC, cCl = gan(zona['cartaC'])
xW = np.where(zona['cartaW'])[1].mean(); xC = np.where(zona['cartaC'])[1].mean()
t = np.clip((np.arange(W) - xW) / (xC - xW), 0, 1)[None, :, None]
G = gW[None, None] * (1 - t) + gC[None, None] * t
G1 = (gW + gC) / 2  # una sola ganancia global (antiejemplo)

def mono_de(img):
    a = lab(img)[zona['mono']].mean(0); b = lab(neutra)[zona['mono']].mean(0)
    return a, float(np.hypot(a[1] - b[1], a[2] - b[2]))  # ΔE de cromaticidad (a*, b*), la luz es distinta a propósito
def quemado(img): return float((img[zona['panuelo']].max(1) >= 0.98).mean() * 100)

# 2 · exposición: +0,8 EV sobre la protegida con hombro suave (Reinhard extendido sobre la luminancia)
def expo(l, ev, blanco=1.6):
    l = l * 2 ** ev; Y = l @ np.array([0.2126, 0.7152, 0.0722])
    Yn = Y * (1 + Y / blanco ** 2) / (1 + Y); r = np.where(Y > 1e-6, Yn / np.maximum(Y, 1e-6), 1)
    return l * r[..., None]
base_lin = lin(prot)
A_glob = srgb(lin(limpia) * G1)                    # antiejemplo: una carta media, toma normal
B_corr = srgb(expo(base_lin * G, 0.8))              # degradado entre cartas + toma protegida
save(limpia, 'paso-0-bruta.jpg'); save(A_glob, 'paso-1-global.jpg'); save(B_corr, 'paso-2-cartas.jpg')

# 3 · grano con estructura: dos escalas de ruido filtrado, peso por luminancia (más en sombras)
rng = np.random.default_rng(1211)
def capa(sigma):
    n = rng.standard_normal((H, W)); im = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(sigma))).astype(np.float64) - 128
    return a / (a.std() + 1e-9)
grano = 0.65 * capa(0.6) + 0.35 * capa(1.4)
grano /= grano.std()
Y = B_corr @ np.array([0.2126, 0.7152, 0.0722])
peso = 0.022 * (1.0 - 0.75 * np.clip(Y / 0.8, 0, 1))      # sombras ~2,2 %, luces ~0,6 %
cromo = 0.25 * np.stack([capa(0.8) for _ in range(3)], -1)  # un poco de ruido de color, poco
C_grano = B_corr + (grano[..., None] + cromo * 0.4) * peso[..., None]
# textura local suave (paso alto 6 px) al 65 %
blur = np.asarray(Image.fromarray((np.clip(B_corr, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float64) / 255
pila = 0.65
# protección de luces: la pila no toca lo que ya está cerca del blanco (el pañuelo)
prot_luz = np.clip((0.88 - B_corr.max(2)) / 0.18, 0, 1)[..., None]
C = np.clip(B_corr + pila * prot_luz * ((C_grano - B_corr) + 0.35 * (B_corr - blur)), 0, 1)
C_sin = np.clip(B_corr + pila * ((C_grano - B_corr) + 0.35 * (B_corr - blur)), 0, 1)
save(C_sin, 'paso-3b-pila-sin-proteger.jpg')
save(C, 'paso-3-pila65.jpg')

# 4 · etalonaje: sombras hacia cian, luces hacia sodio, saturación -8 %
Y = C @ np.array([0.2126, 0.7152, 0.0722])
s = np.clip(1 - Y / 0.5, 0, 1)[..., None]; h = np.clip((Y - 0.5) / 0.5, 0, 1)[..., None]
E = C + s * np.array([-0.012, 0.004, 0.018]) + h * np.array([0.02, 0.008, -0.018])
Yg = (E @ np.array([0.2126, 0.7152, 0.0722]))[..., None]; E = Yg + (E - Yg) * 0.92
E = np.clip(E, 0, 1); save(E, 'paso-4-etalonaje.jpg')

def detalle(img, z):
    g = img @ np.array([0.2126, 0.7152, 0.0722]); b = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float64) / 255
    return float(((g - b)[z]).std() * 1000)
Ysh = (B_corr @ np.array([0.2126, 0.7152, 0.0722])) < 0.15
for nombre, img in [('0_bruta', limpia), ('1_global', A_glob), ('2_cartas', B_corr), ('3b_pila_sin_proteger', C_sin), ('3_pila65', C), ('4_etalonaje', E)]:
    a, de = mono_de(img)
    med[nombre] = {'mono_lab': [round(float(v), 1) for v in a], 'mono_dE_ab': round(de, 1), 'panuelo_quemado_pct': round(quemado(img), 1),
                   'detalle_sombras': round(detalle(img, Ysh), 2), 'detalle_mono': round(detalle(img, zona['mono']), 2)}
med['neutra_mono_lab'] = [round(float(v), 1) for v in lab(neutra)[zona['mono']].mean(0)]
med['ganancias_W'] = [round(float(v), 3) for v in gW]; med['ganancias_C'] = [round(float(v), 3) for v in gC]

# cartel 1280×1920: titular en el cielo vacío (tercio superior), datos abajo sobre el asfalto oscuro
img = Image.fromarray((E * 255 + .5).astype(np.uint8)).resize((1280, 1920), Image.LANCZOS)
d = ImageDraw.Draw(img)
F = '/usr/share/fonts/opentype/inter/'
def fnt(n, s):
    for c in (n, 'InterDisplay-Bold.otf', 'Inter-Bold.otf'):
        p = F + c
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
crema = (236, 234, 228); oro = (255, 200, 61)
def centro(txt, y, f, col, track=0):
    if track:
        ws = [d.textlength(ch, font=f) for ch in txt]; tot = sum(ws) + track * (len(txt) - 1); x = (1280 - tot) / 2
        for ch, w in zip(txt, ws): d.text((x, y), ch, font=f, fill=col); x += w + track
    else:
        w = d.textlength(txt, font=f); d.text(((1280 - w) / 2, y), txt, font=f, fill=col)
centro('NATURAL LIFE RP · TEMPORADA DE INVIERNO', 150, fnt('Inter-SemiBold.otf', 30), oro, track=6)
centro('RITA', 205, fnt('InterDisplay-Black.otf', 300), crema, track=-6)
centro('turno de noche', 545, fnt('InterDisplay-MediumItalic.otf', 64), crema)
centro('LA GRÚA SALE A LAS 22:00', 655, fnt('Inter-SemiBold.otf', 30), oro, track=8)
img.save(os.path.join(D, 'cartel.jpg'), quality=92)
# antiejemplo: titular sobre la figura y fecha en zona clara
img2 = Image.fromarray((limpia * 255 + .5).astype(np.uint8)).resize((1280, 1920), Image.LANCZOS); d = ImageDraw.Draw(img2)
centro('RITA', 900, fnt('InterDisplay-Black.otf', 300), (255, 255, 255))
centro('TURNO DE NOCHE · LA GRÚA SALE A LAS 22:00', 1300, fnt('Inter-SemiBold.otf', 34), (255, 220, 120))
img2.save(os.path.join(D, 'cartel-anti.jpg'), quality=92)

# contraste del titular frente al fondo que tiene detrás
def contraste(imgp, box, col):
    a = np.asarray(imgp.crop(box).convert('RGB')).astype(np.float64) / 255
    Yb = np.median(lin(a) @ np.array([0.2126, 0.7152, 0.0722])); Yt = (lin(np.array(col) / 255) @ np.array([0.2126, 0.7152, 0.0722]))
    return round(float((max(Yb, Yt) + 0.05) / (min(Yb, Yt) + 0.05)), 1)
base_c = Image.fromarray((E * 255 + .5).astype(np.uint8)).resize((1280, 1920), Image.LANCZOS)
base_a = Image.fromarray((limpia * 255 + .5).astype(np.uint8)).resize((1280, 1920), Image.LANCZOS)
med['contraste_titular_cartel'] = contraste(base_c, (300, 230, 980, 520), crema)
med['contraste_pie_cartel'] = contraste(base_c, (300, 655, 980, 690), crema)
med['contraste_fecha_anti'] = contraste(base_a, (250, 1300, 1030, 1340), (255, 220, 120))
json.dump(med, open(os.path.join(D, 'medidas.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(med, indent=1, ensure_ascii=False))
