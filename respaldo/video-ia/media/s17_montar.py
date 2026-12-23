# Rótulos sobre los fotogramas y montaje final, todo leído de la partitura.
# Uso: python3 s17_montar.py CARPETA_FOTOGRAMAS SONIDO.wav SALIDA.mp4
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s17_partitura import *
SRC, WAV, OUT = sys.argv[1:4]; TMP = SRC + '_r'; os.makedirs(TMP, exist_ok=True)
W, H = 720, 1280   # se escala el render de 360x640 al doble
F = '/usr/share/fonts/opentype/inter/'
FT = {'grande': ImageFont.truetype(F + 'InterDisplay-Bold.otf', 96), 'medio': ImageFont.truetype(F + 'InterDisplay-SemiBold.otf', 52),
      'titulo': ImageFont.truetype(F + 'InterDisplay-Black.otf', 124), 'cierre': ImageFont.truetype(F + 'InterDisplay-SemiBold.otf', 44),
      'aviso': ImageFont.truetype(F + 'Inter-Medium.otf', 22)}
VIO = (176, 120, 255)
def rotulo(img, txt, est, a):
    capa = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(capa); f = FT[est]
    sp = 10 if est != 'titulo' else -6
    bb = d.multiline_textbbox((0,0), txt, font=f, spacing=sp, align='center'); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    # zona segura vertical: ni arriba (200 px) ni abajo (380 px), donde van los botones de la red
    y = {'grande': 300, 'medio': 250, 'titulo': H//2 - th//2 - 60, 'cierre': H - 380 - th}[est]
    x = (W - tw)//2
    col = VIO if est == 'titulo' else (240, 236, 228)
    if est != 'titulo':   # banda oscura y difusa detrás del texto para que se lea sobre cualquier fondo
        banda = Image.new('RGBA', (W, H), (0,0,0,0)); ImageDraw.Draw(banda).rounded_rectangle((x-60, y-36, x+tw+60, y+th+44), 40, fill=(5,4,10,int(150*a)))
        img = Image.alpha_composite(img, banda.filter(ImageFilter.GaussianBlur(28)))
    sombra = Image.new('RGBA', (W, H), (0,0,0,0)); ds = ImageDraw.Draw(sombra)
    ds.multiline_text((x, y+3), txt, font=f, fill=(0,0,0,int(200*a)), spacing=sp, align='center')
    sombra = sombra.filter(ImageFilter.GaussianBlur(8 if est != 'titulo' else 18))
    if est == 'titulo':
        brillo = Image.new('RGBA', (W, H), (0,0,0,0)); ImageDraw.Draw(brillo).multiline_text((x, y), txt, font=f, fill=(*VIO, int(160*a)), spacing=sp, align='center')
        sombra = Image.alpha_composite(sombra, brillo.filter(ImageFilter.GaussianBlur(26)))
    d.multiline_text((x, y), txt, font=f, fill=(*col, int(255*a)), spacing=sp, align='center')
    return Image.alpha_composite(Image.alpha_composite(img, sombra), capa)
for fr in range(TOTAL):
    img = Image.open(f'{SRC}/a{fr:03d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
    t0, t1 = int(19.5*T), int(23.5*T)
    if t0 <= fr < t1:   # el título cae sobre el tablero casi a oscuras
        img = ImageEnhance.Brightness(img.convert('RGB')).enhance(.32 + .1*min(1, (fr - t0)/30)).convert('RGBA')
    for i0, i1, txt, est in ROTULOS:
        if i0 <= fr < i1:
            a = min(1, (fr - i0 + 1)/4, (i1 - fr)/3)     # entra en 4 fotogramas, sale en 3
            img = rotulo(img, txt, est, a)
    if fr >= int(23.5*T):
        d = ImageDraw.Draw(img); bb = d.textbbox((0,0), AVISO, font=FT['aviso'])
        d.text(((W-bb[2])//2, H - 300), AVISO, font=FT['aviso'], fill=(165,160,152,255))
    img.convert('RGB').save(f'{TMP}/r{fr:03d}.jpg', quality=90)
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate',str(FPS),'-i',f'{TMP}/r%03d.jpg','-i',WAV,
    '-af','loudnorm=I=-14:TP=-1.5:LRA=9','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-ar','48000','-shortest','-movflags','+faststart',OUT], check=True)
print('ok', OUT)
