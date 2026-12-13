# «Sombra de generador»: óvalo simétrico, centrado y difuminado bajo el recorte flotante
import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]; j = json.load(open(f'{D}/m14-flota.json'))
im = Image.open(f'{D}/m14-flota.png').convert('RGB'); W, H = im.size
cx, cy = j['centro']; rx = (j['borde_d'][0] - cx) * 1.25; ry = (j['frente'][1] - cy) * 1.6
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - rx, cy - ry*0.2, cx + rx, cy + ry*1.4), fill=150)
m = m.filter(ImageFilter.GaussianBlur(22))
# solo bajo el pistón no: el óvalo se pinta «detrás» del objeto -> se respeta la silueta del render flota
apo = np.asarray(Image.open(f'{D}/m14-flota.png').convert('RGB'), float)
ref = np.asarray(Image.open(f'{D}/m14-apoyada.png').convert('RGB'), float)
a = np.asarray(m, float)[..., None] / 255
out = apo * (1 - 0.75 * a)
# conservar la pieza tal cual: píxeles por encima del contacto (y < cy) sin tocar dentro de la silueta
yy, xx = np.mgrid[0:H, 0:W]
dentro = (((xx - cx) / (rx / 1.25)) ** 2 + ((yy - cy) / (ry / 1.6)) ** 2 < 1) | ((yy < cy) & (abs(xx - cx) < rx / 1.25))
out[dentro] = apo[dentro]
Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'{D}/m14-falsa.png')
json.dump(j, open(f'{D}/m14-falsa.json', 'w')); print('OK falsa')
