# Pega el texto del rótulo de dos formas y mide: (a) ingenua: texto plano, recto y de color fijo;
# (b) integrada: homografía a las 4 esquinas + la luz del render multiplicada + desenfoque y grano de la escena.
import json, os, sys, subprocess, difflib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = sys.argv[1]; TXT = 'TALLER RITA · GRÚAS 24 H'
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
base = Image.open(os.path.join(D, 'fachada.png')).convert('RGB'); W, H = base.size
E = json.load(open(os.path.join(D, 'esquinas.json')))['esquinas']
PINTURA = np.array([0.11, 0.16, 0.24])            # azul de rotulista, en albedo (0-1)
ALBEDO = np.array([0.80, 0.76, 0.66])             # el albedo del letrero en la escena (m11-rotulo.py)

# Lienzo plano del letrero (proporción real 3,5 x 0,72 m)
LW, LH = 1750, 360
plano = Image.new('L', (LW, LH), 0); d = ImageDraw.Draw(plano)
t_ = 200
while True:
    f = ImageFont.truetype(F, t_); bb = d.textbbox((0, 0), TXT, font=f)
    if bb[2] - bb[0] <= LW * 0.86 and bb[3] - bb[1] <= LH * 0.5: break
    t_ -= 2
d.text(((LW - (bb[2] - bb[0])) / 2 - bb[0], (LH - (bb[3] - bb[1])) / 2 - bb[1]), TXT, font=f, fill=255)

def homografia(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    b = np.array(dst).reshape(8); return np.linalg.solve(np.array(A), b)
# PIL pide la inversa: de píxel destino a píxel origen
coef = homografia(E, [(0, 0), (LW, 0), (LW, LH), (0, LH)])
alfa = plano.transform((W, H), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.7))
a = np.asarray(alfa).astype(float)[..., None] / 255
img = np.asarray(base).astype(float) / 255
luz = img / ALBEDO                                  # cuánta luz recibe cada píxel del letrero
integ = img * (1 - a) + np.clip(luz * PINTURA, 0, 1) * a
rng = np.random.default_rng(7); integ = np.clip(integ + a * rng.normal(0, 0.012, integ.shape), 0, 1)
Image.fromarray((integ * 255).astype(np.uint8)).save(os.path.join(D, 'rotulo-integrado.png'))

# Ingenua: el mismo texto, recto, encima del recuadro del letrero, color fijo sin luz
ing = base.copy(); di = ImageDraw.Draw(ing); xs = [p[0] for p in E]; ys = [p[1] for p in E]
ti = 60
while True:
    fi = ImageFont.truetype(F, ti); bb = di.textbbox((0, 0), TXT, font=fi)
    if bb[2] - bb[0] <= (E[1][0] - E[0][0]) * 0.86: break
    ti -= 1
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
di.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), TXT, font=fi, fill=tuple(int(c * 255) for c in PINTURA * 1.9))
ing.save(os.path.join(D, 'rotulo-ingenuo.png'))
mask_ing = np.asarray(ing).astype(int).sum(2) != np.asarray(base).astype(int).sum(2)

def ocr(im, nombre):
    x0, x1, y0, y1 = int(min(xs)) - 10, int(max(xs)) + 10, int(min(ys)) - 10, int(max(ys)) + 10
    p = f'/tmp/claude-0/r-{nombre}.png'; im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * 2, (y1 - y0) * 2)).save(p)
    t = subprocess.run(['tesseract', p, '-', '--psm', '6', '-l', 'spa'], capture_output=True, text=True).stdout.strip()
    if not t: t = subprocess.run(['tesseract', p, '-', '--psm', '6'], capture_output=True, text=True).stdout.strip()
    return t, round(100 * difflib.SequenceMatcher(None, t.replace(' ', ''), TXT.replace(' ', '')).ratio())
def lum(arr, m, lado):
    xx = np.where(m.any(0))[0]; c = xx.min() + (xx.max() - xx.min()) * (0.15 if lado == 'i' else 0.85)
    sel = m.copy(); sel[:, :int(c) - 60] = False; sel[:, int(c) + 60:] = False
    return (arr[sel] @ [0.2126, 0.7152, 0.0722]).mean()
mi = a[..., 0] > 0.6
R = {}
# Letrero sin texto: cuánto cae la luz de izquierda a derecha (referencia)
sign = np.zeros((H, W), bool); sign[int(min(ys)):int(max(ys)), int(min(xs)):int(max(xs))] = True
sign &= (np.asarray(alfa) == 0)
R['letrero_caida'] = round(lum(img, sign & (img.sum(2) > 0.9), 'i') / lum(img, sign & (img.sum(2) > 0.9), 'd'), 2)
for n, im, m in [('ingenuo', np.asarray(ing).astype(float) / 255, mask_ing), ('integrado', integ, mi)]:
    t, acierto = ocr(Image.fromarray((im * 255).astype(np.uint8)), n)
    R[n] = dict(ocr=t, acierto=acierto, caida=round(lum(im, m, 'i') / max(lum(im, m, 'd'), 1e-4), 2),
                lum_texto=round(float((im[m] @ [0.2126, 0.7152, 0.0722]).mean()), 3))
# Inclinación: borde superior del letrero frente a la línea base del texto
ang = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
R['angulo_borde_sup'] = round(ang(E[0], E[1]), 1); R['angulo_borde_inf'] = round(ang(E[3], E[2]), 1)
print(json.dumps(R, ensure_ascii=False, indent=1)); json.dump(R, open(os.path.join(D, 'medidas-rotulo.json'), 'w'), ensure_ascii=False, indent=1)
