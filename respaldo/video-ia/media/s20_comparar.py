# Sesión 20 · Comparativa antes/después: cifras y hojas de contacto.
# Uso: python3 s20_comparar.py CARPETA_PLACAS DIR_ANTES DIR_DESPUES SALIDA_PREFIJO
import sys, os, json, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PL, ANTES, DESP, PRE = sys.argv[1:5]
F = '/usr/share/fonts/opentype/inter/'
fb = ImageFont.truetype(F + 'InterDisplay-Bold.otf', 30); fs = ImageFont.truetype(F + 'Inter-Medium.otf', 20)
ORO, CREMA, NEGRO = (255, 200, 61), (246, 242, 232), (8, 8, 10)
gris = lambda im: np.asarray(im.convert('L'), dtype=np.float32)

def nitidez(im):   # varianza del laplaciano: más alto = más detalle fino
    g = gris(im); l = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(l.var())

def unicas(video):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', video, '-vf', 'mpdecimate=hi=64*4:lo=64*2:frac=0.2', '-an', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return int(re.findall(r'frame=\s*(\d+)', o)[-1])

def fotograma(video, t, w=None):
    tmp = f'{PRE}_tmp.png'
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('RGB'); os.remove(tmp); return im

def etiqueta(im, txt, sub=''):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width, 70 if sub else 46), fill=NEGRO)
    d.text((16, 8), txt, font=fb, fill=ORO)
    if sub: d.text((16, 44), sub, font=fs, fill=CREMA)
    return im

# 1. La imagen inventada: buscar el fotograma impar (interpolado) con más movimiento y sin corte
dif = []
for f in range(1, 655, 2):
    a, b = gris(Image.open(f'{PL}/doses/a{f-1:03d}.jpg')), gris(Image.open(f'{PL}/doses/a{f+1:03d}.jpg'))
    dif.append((float(np.abs(a - b).mean()), f))
dif = [x for x in dif if x[0] < 25]          # >25 de media = corte de plano: ahí no se interpola
mov, F_MOV = max(dif)
caja = (90, 380, 630, 920)                   # zona del coche y el humo
tiras = []
for nom, tit, sub in [('doses', 'A doses', 'la misma imagen dos veces'), ('mezcla', 'Fundido', 'fantasma: dos imágenes a la vez'),
                      ('mci', 'Movimiento (mci)', 'inventa el salto y lo derrite'),
                      ('final', 'Protegido', 'salto seco: se repite la imagen')]:
    im = Image.open(f'{PL}/{nom}/a{F_MOV:03d}.jpg').crop(caja).resize((540, 540), Image.LANCZOS)
    tiras.append(etiqueta(im, tit, sub))
hoja = Image.new('RGB', (540 * 4 + 50, 600), NEGRO)
for i, t in enumerate(tiras): hoja.paste(t, (10 + i * 550, 50))
ImageDraw.Draw(hoja).text((10, 10), f'Fotograma {F_MOV} (inventado entre {F_MOV-1} y {F_MOV+1}) · movimiento medio {mov:.1f}', font=fs, fill=CREMA)
hoja.save(f'{PRE}_hoja_interpolacion.jpg', quality=90)

# 2. Antes/después del acabado en el mismo instante, ampliado al 200 %
t = 290 / 24
a = fotograma(f'{ANTES}/V1_vertical_27s.mp4', t); d = fotograma(f'{DESP}/V1_vertical_27s.mp4', t)
zona = (180, 640, 540, 1000)
za, zd = a.crop(zona).resize((720, 720), Image.NEAREST), d.crop(zona).resize((720, 720), Image.NEAREST)
h2 = Image.new('RGB', (1460, 780), NEGRO)
h2.paste(etiqueta(za, 'Antes', 'doses + lanczos, ruido de render'), (10, 50)); h2.paste(etiqueta(zd, 'Después', 'mci protegido + limpieza + CAS + deband + grano'), (730, 50))
ImageDraw.Draw(h2).text((10, 12), 'Mismo instante (12,1 s), recorte ampliado al 200 % sin suavizar', font=fs, fill=CREMA)
h2.save(f'{PRE}_hoja_acabado.jpg', quality=90)

# 3. Las cuatro versiones, antes y después, con cifras
VERS = ['V1_vertical_27s', 'V2_vertical_12s', 'V3_horizontal_27s', 'V4_feed_4x5_27s']
filas, datos = [], {}
for v in VERS:
    fila = []
    for lado, dirx in [('antes', ANTES), ('después', DESP)]:
        p = f'{dirx}/{v}.mp4'
        pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,bit_rate:stream=width,height,nb_frames',
                                        '-select_streams', 'v', '-of', 'json', p], capture_output=True, text=True).stdout)
        dur = float(pr['format']['duration']); n = int(pr['streams'][0]['nb_frames']); u = unicas(p)
        im = fotograma(p, min(dur - .2, 290 / 24 if dur > 20 else 6.2))
        datos.setdefault(v, {})[lado] = dict(seg=round(dur, 2), fotogramas=n, distintos=u, distintos_por_seg=round(u / dur, 1),
                                             nitidez=round(nitidez(im), 1), mbps=round(int(pr['format']['bit_rate']) / 1e6, 2),
                                             mb=round(os.path.getsize(p) / 1e6, 2))
        im.thumbnail((360, 360)); fila.append(im)
    filas.append(fila)
H3 = Image.new('RGB', (10 + 4 * 2 * 370, 470), NEGRO); dr = ImageDraw.Draw(H3)
for i, (v, fila) in enumerate(zip(VERS, filas)):
    for j, im in enumerate(fila):
        x = 10 + (i * 2 + j) * 370; H3.paste(im, (x, 60 + (360 - im.height) // 2))
        k = datos[v]['antes' if j == 0 else 'después']
        dr.text((x, 10), f"{v.split('_')[0]} · {'antes' if j == 0 else 'después'}", font=fs, fill=ORO if j else CREMA)
        dr.text((x, 34), f"{k['distintos_por_seg']} img/s distintas · nitidez {k['nitidez']}", font=fs, fill=CREMA)
H3.save(f'{PRE}_hoja_versiones.jpg', quality=88)
json.dump(dict(fotograma_inventado=F_MOV, movimiento=round(mov, 1), versiones=datos), open(f'{PRE}_cifras.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(datos, ensure_ascii=False, indent=1))
