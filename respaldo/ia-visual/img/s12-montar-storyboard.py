# IA Visual · Sesión 12 — monta la hoja de storyboard (3x2) y la planta de cámaras. Uso: python3 s12-montar-storyboard.py DIR
import sys, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from skimage.color import rgb2lab
D = sys.argv[1]
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
AC, BG, TX, MU = (255, 200, 61), (14, 15, 18), (236, 233, 226), (150, 150, 158)
P = [  # n, plano, tiempo, nota de cámara, flecha (dx,dy) del movimiento
 (1, 'GENERAL', '0,0–2,0 s', 'Fija, 24 mm. Situación: farola, taller, coche.', None),
 (2, 'MEDIO CONTRAPICADO', '2,0–3,5 s', 'Empuje lento hacia ella, 30 mm.', (1, 0)),
 (3, 'DETALLE', '3,5–5,0 s', 'Panorámica a la caja roja, 38 mm.', (-1, .3)),
 (4, 'PRIMER PLANO 3/4', '5,0–6,5 s', 'Fija, 60 mm. Luz del taller en contra.', None),
 (5, 'SOBRE EL HOMBRO', '6,5–8,0 s', 'Mismo lado del eje. Foco al coche.', (0, 0)),
 (6, 'AMERICANO DE CIERRE', '8,0–10,0 s', 'Retroceso lento; aire sobre la cabeza.', (-1, 0)),
]
PW, PH, G, M = 600, 338, 28, 60
W = M*2 + PW*3 + G*2; H = 190 + (PH + 112)*2 + 40
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
d.text((M, 44), 'STORYBOARD · «EL TALLER DE VERA» · 10 s · 16:9', font=f(34, True), fill=TX)
d.text((M, 96), 'Natural Life RP · eje de acción Vera → coche · todas las cámaras al sur del eje (regla de 180°) · una sola luz', font=f(20), fill=MU)
d.rectangle([M, 140, M+120, 144], fill=AC)
labs = []
for k, (n, plano, t, nota, mov) in enumerate(P):
    x = M + (k % 3)*(PW + G); y = 175 + (k//3)*(PH + 112)
    p = Image.open(f'{D}/s12-p{n}.png').convert('RGB').resize((PW, PH), Image.LANCZOS)
    labs.append(rgb2lab(np.asarray(p)/255.).reshape(-1, 3).mean(0))
    im.paste(p, (x, y)); d.rectangle([x-1, y-1, x+PW, y+PH], outline=(60, 62, 68), width=2)
    d.rectangle([x, y, x+46, y+40], fill=AC); d.text((x+14, y+5), str(n), font=f(26, True), fill=BG)
    if mov and mov != (0, 0):
        cx, cy = x + PW - 70, y + 34; ex, ey = cx + mov[0]*40, cy + mov[1]*40
        d.line([cx - mov[0]*10, cy - mov[1]*10, ex, ey], fill=AC, width=5)
        a = math.atan2(ey-cy, ex-cx); 
        d.polygon([(ex+12*math.cos(a), ey+12*math.sin(a)), (ex+12*math.cos(a+2.4), ey+12*math.sin(a+2.4)), (ex+12*math.cos(a-2.4), ey+12*math.sin(a-2.4))], fill=AC)
    d.text((x, y+PH+14), plano, font=f(21, True), fill=TX)
    d.text((x+PW, y+PH+14), t, font=f(19), fill=AC, anchor='ra')
    d.text((x, y+PH+48), nota, font=f(18), fill=MU)
im.save(f'{D}/s12-storyboard.jpg', quality=92)
L = np.array(labs); spread = float(np.sqrt(((L - L.mean(0))**2).sum(1)).mean())

# Planta esquemática (coordenadas reales de la escena de Blender)
S, ox, oy = 70, 760, 520   # px por metro, origen
w2 = Image.new('RGB', (1600, 900), BG); e = ImageDraw.Draw(w2)
X = lambda x: ox + x*S; Y = lambda y: oy - y*S
e.rectangle([X(-9), Y(4.2), X(10), Y(3.8)], fill=(80, 78, 74)); e.text((X(-8.8), Y(4.2)-36), 'FACHADA DEL TALLER', font=f(18), fill=MU)
e.rectangle([X(-1.1), Y(4.2), X(2.3), Y(3.8)], fill=(255, 196, 138)); e.text((X(.6), Y(4.2)-36), 'persiana (luz cálida)', font=f(18), fill=(255, 196, 138), anchor='ma')
e.rectangle([X(.15), Y(1.9), X(4.25), Y(.1)], outline=(70, 140, 146), width=4); e.text((X(2.2), Y(1)), 'COCHE', font=f(20, True), fill=(110, 180, 186), anchor='mm')
e.ellipse([X(-1.8)-16, Y(0)-16, X(-1.8)+16, Y(0)+16], fill=AC); e.text((X(-1.8), Y(0)+26), 'VERA', font=f(20, True), fill=AC, anchor='ma')
e.ellipse([X(-3.4)-12, Y(-1.2)-12, X(-3.4)+12, Y(-1.2)+12], fill=(255, 165, 82)); e.text((X(-3.4)-20, Y(-1.2)), 'farola (luz principal)', font=f(18), fill=(255, 165, 82), anchor='rm')
for xx in range(-9, 10, 1): e.line([X(xx), Y(0), X(xx+.5), Y(0)], fill=(220, 70, 60), width=3)
e.text((X(9.6), Y(0)-30), 'EJE DE ACCIÓN', font=f(18, True), fill=(220, 70, 60), anchor='ra')
e.text((X(9.6), Y(0)+10), 'no se cruza', font=f(16), fill=(220, 70, 60), anchor='ra')
cams = [(1, (.3, -9.5), (.3, 2)), (2, (-3.6, -2.9), (-1.4, .4)), (3, (-1.5, -1.3), (-.1, .5)), (4, (-2.25, -.95), (-1.8, 0)), (5, (-2.95, -.75), (1.6, 1)), (6, (-1.9, -3.6), (-.3, .6))]
for n, (cx, cy), (tx, ty) in cams:
    cy2 = max(cy, -5.2)
    a = math.atan2(-(ty-cy), tx-cx); px, py = X(cx), Y(cy2)
    e.line([px, py, px+60*math.cos(a), py+60*math.sin(a)], fill=(120, 120, 130), width=2)
    e.rectangle([px-17, py-17, px+17, py+17], fill=(40, 42, 48), outline=AC, width=3)
    e.text((px, py), str(n), font=f(20, True), fill=AC, anchor='mm')
e.text((X(.3)+26, Y(-5.2)), '(cámara 1 más lejos, a 9,5 m)', font=f(16), fill=MU, anchor='lm')
e.text((40, 40), 'PLANTA DE CÁMARAS · 1 m = 70 px', font=f(28, True), fill=TX)
w2.save(f'{D}/s12-planta.jpg', quality=92)
json.dump({'dispersion_color_dE': round(spread, 2), 'lab_medio_por_panel': [[round(v, 1) for v in r] for r in L.tolist()]}, open(f'{D}/s12-medidas.json', 'w'), indent=1)
print('dispersion', spread)
