# Compone el texto exacto sobre la plancha renderizada: perspectiva + luz de la escena + desgaste.
# Uso: python3 componer_placa.py plancha.jpg salida.jpg
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
placa = Image.open(src).convert('RGB')
W, H = 1200, 580
capa = Image.new('L', (W, H), 0); d = ImageDraw.Draw(capa)
f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', 250)
f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', 92)
d.text((W / 2, 215), 'TALLER', font=f1, fill=255, anchor='mm')
d.text((W / 2, 455), 'REVISIÓN EN 1 HORA', font=f2, fill=255, anchor='mm')
d.rectangle((60, 365, W - 60, 375), fill=255)  # filete
# Desgaste: ruido grueso que se come el esmalte blanco en los bordes
rng = np.random.default_rng(7)
ruido = Image.fromarray((rng.random((H // 8, W // 8)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
desg = np.array(ruido) > 205
a = np.array(capa).astype(float); a[desg] *= .25
capa = Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(.8))

# Esquinas de la placa en el render (TL, TR, BR, BL), con margen interior
q = [(150, 222), (770, 240), (770, 500), (150, 510)]
r = [(0, 0), (W, 0), (W, H), (0, H)]
A = []; B = []
for (x, y), (u, v) in zip(q, r):  # PIL pide la transformación salida→entrada
    A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
coef = np.linalg.solve(np.array(A), np.array(B))
mask = capa.transform(placa.size, Image.PERSPECTIVE, coef, Image.BICUBIC)

# Luz de la escena: el blanco toma la luminancia local de la placa (no queda «pegado»)
lum = np.array(placa.convert('L').filter(ImageFilter.GaussianBlur(25))).astype(float) / 255
lum = np.clip(lum / lum[200:520, 100:800].mean(), .75, 1.25)
blanco = np.dstack([235 * lum, 232 * lum, 222 * lum])
m = np.array(mask).astype(float)[..., None] / 255
out = np.array(placa).astype(float) * (1 - m) + blanco * m
Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(dst, quality=90)
print('OK', dst)
