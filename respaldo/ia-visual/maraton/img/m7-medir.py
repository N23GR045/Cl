# Maratón IA Visual 2026-12-11 · Bloque 2 — mide si el mono de Rita es «el mismo» en las tres escenas
# Lee escena-*.png y mascara-*.png (rojo = mono, verde = carta gris 18 %).
# 1) color medio del mono en bruto  2) equilibrio de blancos con la carta  3) ΔE2000 entre escenas
# 4) prueba de deriva: un mono «re-generado» con otro tono, que el control debe cazar
import json, os, sys
import numpy as np
from PIL import Image
D = sys.argv[1] if len(sys.argv) > 1 else 'm7'
ESC = ['taller', 'noche', 'cafeteria']
def lin(a): a = a / 255.0; return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255
def lab(rgb_lin):
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    x, y, z = M @ rgb_lin; x /= 0.95047; z /= 1.08883
    f = lambda t: np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    return np.array([116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))])
def de2000(l1, l2):
    L1, a1, b1 = l1; L2, a2, b2 = l2
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2); Cm = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cm**7 / (Cm**7 + 25**7)))
    a1p, a2p = a1 * (1 + G), a2 * (1 + G)
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p, h2p = np.degrees(np.arctan2(b1, a1p)) % 360, np.degrees(np.arctan2(b2, a2p)) % 360
    dL, dC = L2 - L1, C2p - C1p
    dh = h2p - h1p
    if C1p * C2p == 0: dh = 0
    elif dh > 180: dh -= 360
    elif dh < -180: dh += 360
    dH = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lm, Cmp = (L1 + L2) / 2, (C1p + C2p) / 2
    hm = (h1p + h2p) / 2 if abs(h1p - h2p) <= 180 else (h1p + h2p + 360) / 2
    T = 1 - 0.17*np.cos(np.radians(hm-30)) + 0.24*np.cos(np.radians(2*hm)) + 0.32*np.cos(np.radians(3*hm+6)) - 0.2*np.cos(np.radians(4*hm-63))
    SL = 1 + 0.015*(Lm-50)**2/np.sqrt(20+(Lm-50)**2); SC = 1 + 0.045*Cmp; SH = 1 + 0.015*Cmp*T
    RT = -2*np.sqrt(Cmp**7/(Cmp**7+25**7))*np.sin(np.radians(60*np.exp(-((hm-275)/25)**2)))
    return float(np.sqrt((dL/SL)**2 + (dC/SC)**2 + (dH/SH)**2 + RT*(dC/SC)*(dH/SH)))
res = {}
for e in ESC:
    im = lin(np.asarray(Image.open(f'{D}/escena-{e}.png').convert('RGB')).astype(float))
    m = np.asarray(Image.open(f'{D}/mascara-{e}.png').convert('RGB')).astype(int)
    mono = (m[..., 0] > 128) & (m[..., 1] < 60); carta = (m[..., 1] > 140) & (m[..., 0] < 120)
    mono_c = im[mono].mean(0); carta_c = im[carta].mean(0)
    gan = carta_c.mean() / carta_c                     # ganancias que dejan la carta neutra
    corr = im * gan
    Image.fromarray(srgb(corr).astype('uint8')).save(f'{D}/corregida-{e}.png')
    res[e] = dict(px_mono=int(mono.sum()), px_carta=int(carta.sum()),
                  carta_bruto=srgb(carta_c).round().tolist(), mono_bruto=srgb(mono_c).round().tolist(),
                  mono_corr=srgb(mono_c * gan).round().tolist(),
                  lab_bruto=lab(mono_c).round(1).tolist(), lab_corr=lab(mono_c * gan).round(1).tolist(),
                  ganancias=gan.round(3).tolist())
pares = []
for i in range(3):
    for j in range(i + 1, 3):
        a, b = ESC[i], ESC[j]
        pares.append(dict(par=f'{a} – {b}',
                          de_bruto=round(de2000(np.array(res[a]['lab_bruto']), np.array(res[b]['lab_bruto'])), 1),
                          de_corr=round(de2000(np.array(res[a]['lab_corr']), np.array(res[b]['lab_corr'])), 1)))
# prueba de deriva: en la escena de noche ya corregida, el mono «re-generado» vira a verde azulado (rota tono 35°)
e = 'noche'
im = np.asarray(Image.open(f'{D}/corregida-{e}.png').convert('RGB')).astype(float)
m = np.asarray(Image.open(f'{D}/mascara-{e}.png').convert('RGB')).astype(int)
mono = (m[..., 0] > 128) & (m[..., 1] < 60)
import colorsys
hsv = np.asarray(Image.fromarray(im.astype('uint8')).convert('HSV')).astype(int)
hsv[..., 0][mono] = (hsv[..., 0][mono] + 25) % 256
der = np.asarray(Image.fromarray(hsv.astype('uint8'), 'HSV').convert('RGB')).astype(float)
Image.fromarray(der.astype('uint8')).save(f'{D}/deriva-{e}.png')
lab_der = lab(lin(der)[mono].mean(0))
deriva = dict(lab=lab_der.round(1).tolist(),
              de_vs_taller=round(de2000(np.array(res['taller']['lab_corr']), lab_der), 1),
              de_vs_cafeteria=round(de2000(np.array(res['cafeteria']['lab_corr']), lab_der), 1))
out = dict(escenas=res, pares=pares, deriva=deriva, umbral=5.0)
json.dump(out, open(f'{D}/medidas.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(dict(pares=pares, deriva=deriva), ensure_ascii=False))
