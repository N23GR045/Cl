# Sesión 20 · montaje de «Cuatro humos» sobre la placa ya acabada (copia de s18_montar.py con PASO).
# Uso: python3 s18_montar.py CARPETA_FOTOGRAMAS SONIDO.wav SALIDA.mp4
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s18_partitura import *
SRC, WAV, OUT = sys.argv[1:4]; TMP = SRC + '_r'; os.makedirs(TMP, exist_ok=True)
W, H = 720, 1280
PASO = int(os.environ.get("PASO", "2"))   # 2 = animatic a doses; 1 = cada fotograma (interpolado)
ZONA_ARRIBA, ZONA_ABAJO = 200, H - 380      # fuera de aquí manda la interfaz de la red
F = '/usr/share/fonts/opentype/inter/'
f_titulo = ImageFont.truetype(F + 'InterDisplay-Bold.otf', 76)
f_pastilla = ImageFont.truetype(F + 'InterDisplay-SemiBold.otf', 34)
f_sub = ImageFont.truetype(F + 'Inter-SemiBold.otf', 34)
f_peq = ImageFont.truetype(F + 'Inter-Medium.otf', 22)
CREMA, ORO = (246, 242, 232), (255, 200, 61)

def banda(img, caja, a, r=34, op=160):
    b = Image.new('RGBA', (W, H), (0,0,0,0)); ImageDraw.Draw(b).rounded_rectangle(caja, r, fill=(6, 8, 12, int(op*a)))
    return Image.alpha_composite(img, b.filter(ImageFilter.GaussianBlur(18)))

def texto(img, xy, txt, f, col, a, ancla='ma', sombra=True):
    c = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(c)
    if sombra:
        s = Image.new('RGBA', (W, H), (0,0,0,0)); ImageDraw.Draw(s).multiline_text((xy[0], xy[1]+3), txt, font=f, fill=(0,0,0,int(210*a)), anchor=ancla, align='center', spacing=8)
        img = Image.alpha_composite(img, s.filter(ImageFilter.GaussianBlur(6)))
    d.multiline_text(xy, txt, font=f, fill=(*col, int(255*a)), anchor=ancla, align='center', spacing=8)
    return Image.alpha_composite(img, c)

def partir(txt, f, ancho):
    pal, lin, act = txt.split(), [], ''
    for p in pal:
        prueba = (act + ' ' + p).strip()
        if f.getlength(prueba) > ancho and act: lin.append(act); act = p
        else: act = prueba
    return '\n'.join(lin + [act])

def rotulo(img, i0, i1, grande, peq, col, fr):
    a = min(1, (fr - i0 + 1) / 4, (i1 - fr) / 3)
    y = 262
    g = partir(grande, f_titulo, W - 120)
    bb = ImageDraw.Draw(img).multiline_textbbox((W//2, y), g, font=f_titulo, anchor='ma', align='center', spacing=8)
    img = banda(img, (bb[0]-40, bb[1]-26, bb[2]+40, bb[3]+(96 if peq else 30)), a)
    img = texto(img, (W//2, y), g, f_titulo, CREMA, a)
    if peq:   # pastilla del semáforo, entra 6 fotogramas después del título
        a2 = max(0, min(1, (fr - i0 - 5) / 4, (i1 - fr) / 3))
        tw = f_pastilla.getlength(peq); yp = bb[3] + 22
        p = Image.new('RGBA', (W, H), (0,0,0,0)); dp = ImageDraw.Draw(p)
        dp.rounded_rectangle((W//2 - tw/2 - 46, yp, W//2 + tw/2 + 26, yp + 52), 26, fill=(*col, int(235*a2)))
        dp.ellipse((W//2 - tw/2 - 32, yp + 17, W//2 - tw/2 - 14, yp + 35), fill=(20, 20, 20, int(255*a2)))
        img = Image.alpha_composite(img, p)
        img = texto(img, (W//2 + 10, yp + 26), peq, f_pastilla, (18, 18, 18), a2, ancla='mm', sombra=False)
    return img

def subtitulo(img, fr):
    for f0, dur, frase in VOZ:
        f1 = f0 + int(dur * FPS)
        if f0 <= fr < f1:
            a = min(1, (fr - f0 + 1) / 3, (f1 - fr) / 3)
            if any(frase.rstrip('.') == g for _, _, g, _, _ in ROTULOS): continue   # el cierre ya lo dice el título
            s = partir(frase, f_sub, W - 150); y = 456
            bb = ImageDraw.Draw(img).multiline_textbbox((W//2, y), s, font=f_sub, anchor='ma', align='center', spacing=8)
            img = banda(img, (bb[0]-26, bb[1]-16, bb[2]+26, bb[3]+20), a, 24, 140)
            img = texto(img, (W//2, y), s, f_sub, CREMA, a)
    return img

def linea_peq(img, fr, tramo, y, col=(210, 214, 222)):
    i0, i1, txt = tramo
    if i0 <= fr < i1:
        a = min(1, (fr - i0 + 1) / 4, (i1 - fr) / 3)
        t = partir(txt, f_peq, W - 160)
        bb = ImageDraw.Draw(img).multiline_textbbox((W//2, y), t, font=f_peq, anchor='ma', align='center', spacing=6)
        img = banda(img, (bb[0]-18, bb[1]-10, bb[2]+18, bb[3]+12), a, 16, 150)
        img = texto(img, (W//2, y), t, f_peq, col, a)
    return img

def fichas(img, fr):   # cierre: los cuatro humos en fila, con su veredicto
    i0 = 34 * T
    if fr < i0: return img
    datos = [((236, 239, 244), 'Blanco fino', VERDE), ((235, 235, 235), 'Blanco espeso', ROJO), ((118, 148, 214), 'Azul', AMBAR), ((14, 14, 14), 'Negro', AMBAR)]
    for k, (c, n, v) in enumerate(datos):
        a = max(0, min(1, (fr - i0 - 3*k) / 5))
        x = 90 + k * 180; y = 600
        p = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(p)
        d.ellipse((x - 52, y - 52, x + 52, y + 52), fill=(*c, int(255*a)), outline=(*v, int(255*a)), width=7)
        img = Image.alpha_composite(img, p)
        img = texto(img, (x, y + 70), n, f_peq, CREMA, a)
    return img

for fr in range(TOTAL):
    base = fr - fr % PASO
    img = Image.open(f'{SRC}/a{base:03d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
    if 34 * T <= fr < 36 * T or fr >= 36 * T:      # pausa y cierre: se oscurece el fondo para las fichas
        k = .42 if fr < 36 * T else .55
        img = Image.blend(img, Image.new('RGBA', (W, H), (6, 8, 12, 255)), 1 - k)
    for i0, i1, g, p, c in ROTULOS:
        if i0 <= fr < i1: img = rotulo(img, i0, i1, g, p, c, fr)
    img = fichas(img, fr)
    img = linea_peq(img, fr, HUECO_P3, 566, ORO)
    img = linea_peq(img, fr, AVISO_P4, 566, (255, 190, 180))
    img = subtitulo(img, fr)
    d = ImageDraw.Draw(img); d.text((W//2, ZONA_ARRIBA + 6), AVISO_IA, font=f_peq, fill=(170, 174, 182, 230), anchor='ma')
    img.convert('RGB').save(f'{TMP}/r{fr:03d}.jpg', quality=90)
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate',str(FPS),'-i',f'{TMP}/r%03d.jpg','-i',WAV,
    '-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',OUT], check=True)
print('ok', OUT)
