# Sesión 19 · Montaje, subtítulos y versiones por red de «Cuatro humos».
# Parte del máster de la sesión 18 y saca 4 versiones + subtítulos, todo leído de la partitura.
# Uso: python3 s19_versiones.py MASTER.mp4 CARPETA_SALIDA
import sys, os, re, subprocess, unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s18_partitura import FPS, T, TOTAL, VOZ, ROTULOS, HUECO_P3, AVISO_P4
M, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
W, H = 720, 1280
FONT = '/usr/share/fonts/opentype/inter/'
def run(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
def ts(s):  # tiempo ASS
    h, s = divmod(s, 3600); m, s = divmod(s, 60); return f'{int(h)}:{int(m):02d}:{s:05.2f}'
def srt_t(s):
    ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'

# ---------- 1. Sílabas: cada palabra dura lo que pesa al decirla ----------
def silabas(p):
    p = unicodedata.normalize('NFC', p.lower())
    grupos = re.findall(r'[aeiouáéíóúü]+', p)
    n = 0
    for g in grupos:   # hiato con vocal fuerte o tilde en débil = dos sílabas
        n += 1 + sum(1 for a, b in zip(g, g[1:]) if (a in 'aeoáéó' and b in 'aeoáéó') or a in 'íú' or b in 'íú')
    return max(1, n)

FUNCION = {'al','del','de','y','en','el','la','los','las','le','que','qué','o','a','un','una','se','te','tu','es'}
def trozos(frase, maxp=5):
    """Bloques de 2–5 palabras: corta en la puntuación, reparte parejo y nunca deja
    una palabra de función («al», «del», «y»…) colgando al final de un bloque."""
    clausulas, act = [], []
    for w in frase.split():
        act.append(w)
        if w[-1] in ',:.': clausulas.append(act); act = []
    if act: clausulas.append(act)
    # una cláusula de 1 palabra se pega a la siguiente («Azul: está quemando…»)
    j = 0
    while j < len(clausulas) - 1:
        if len(clausulas[j]) == 1 or (len(clausulas[j+1]) == 1 and len(clausulas[j]) < maxp):
            clausulas[j:j+2] = [clausulas[j] + clausulas[j+1]]
        else: j += 1
    bloques = []
    for c in clausulas:
        n = -(-len(c) // maxp); base = len(c) / n; cortes = [round(base * k) for k in range(1, n)]
        cortes = [k - 1 if c[k-1].lower().strip(',:.') in FUNCION and k - 1 > 0 else k for k in cortes]
        prev = 0
        for k in cortes + [len(c)]: bloques.append(c[prev:k]); prev = k
    return bloques

ADELANTO = 0.12  # el texto entra un pelín antes que la voz
FRASES = [(f0 / FPS, dur, fr) for f0, dur, fr in VOZ if not any(fr.rstrip('.') == g for _, _, g, _, _ in ROTULOS)]

def palabras_timing():
    out = []
    for t0, dur, frase in FRASES:
        ws = frase.split(); pesos = [silabas(w) + (0.8 if w[-1] in ',:.' else 0) for w in ws]
        tot = sum(pesos); t = t0
        tiempos = []
        for w, p in zip(ws, pesos):
            d = dur * p / tot; tiempos.append((w, t, t + d)); t += d
        i = 0
        for b in trozos(frase):
            out.append(tiempos[i:i + len(b)]); i += len(b)
    return out

# ---------- 2. Subtítulo palabra a palabra (ASS) ----------
ORO, CREMA = '&H003DC8FF', '&H00E8F2F6'   # ASS va en BGR
def ass_karaoke(path, resx, resy, y, size, desfase=0.0):
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {resx}
PlayResY: {resy}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Inter Display,{size},{CREMA},{CREMA},&H00101010,&H96000000,-1,0,0,0,100,100,0,0,1,3,2,8,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    bl = palabras_timing()
    for n_b, bloque in enumerate(bl):
        ini = bloque[0][1] - ADELANTO; fin = bloque[-1][2]
        if n_b + 1 < len(bl): fin = min(fin, bl[n_b + 1][0][1] - ADELANTO)   # nunca dos bloques a la vez
        for k, (w, a, b) in enumerate(bloque):
            a0 = ini if k == 0 else a - ADELANTO
            b0 = fin if k == len(bloque) - 1 else bloque[k + 1][1] - ADELANTO
            txt = ' '.join((r'{\c' + ORO + r'\fscx106\fscy106}' + x + r'{\c' + CREMA + r'\fscx100\fscy100}') if j == k else x
                           for j, (x, _, _) in enumerate(bloque))
            fad = r'{\fad(70,0)}' if k == 0 else ''
            ev.append(f'Dialogue: 0,{ts(a0 + desfase)},{ts(b0 + desfase)},K,,0,0,0,,{{\\pos({resx // 2},{y})}}{fad}{txt}')
    open(path, 'w').write(cab + '\n'.join(ev) + '\n')

def srt_frases(path):
    lin = []
    for i, (t0, dur, fr) in enumerate([(f0 / FPS, d, f) for f0, d, f in VOZ], 1):
        lin += [str(i), f'{srt_t(t0 - ADELANTO)} --> {srt_t(t0 + dur)}', fr, '']
    open(path, 'w').write('\n'.join(lin))

# ---------- 3. Panel esmerilado que tapa el subtítulo quemado del máster ----------
# El máster lleva la frase entera quemada (y = 424–560). Para la versión palabra a palabra se
# esmerila esa banda solo mientras hay frase; el hueco «Aquí va tu clip real» también se tapa,
# el aviso de seguridad (AVISO_P4) se respeta siempre.
def esmerilado(lbl, y, h, sigma, out, enable):
    """Banda esmerilada con bordes fundidos de 28 px: no se lee como una barra."""
    return (f"[{lbl}]crop={W}:{h}:0:{y},gblur=sigma={sigma},eq=brightness=-0.10,format=yuva420p,"
            f"geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1,min(Y,H-1-Y)/28)'[{out}_m];"
            f"[{out}_b][{out}_m]overlay=0:{y}:enable='{enable}'[{out}]")

def esmerilar_filtro():
    ventanas = '+'.join(f'between(t,{f0 / FPS - .05:.2f},{f0 / FPS + d + .15:.2f})' for f0, d, _ in VOZ[0:5])
    hueco = f'between(t,{HUECO_P3[0] / FPS:.2f},{HUECO_P3[1] / FPS:.2f})'
    return (f"[0:v]split=2[v1_b][a];" + esmerilado('a', 410, 170, 26, 'v1', ventanas) +
            f";[v1]split=2[v2_b][b];" + esmerilado('b', 546, 70, 20, 'v2', hueco))

# ---------- V1 · vertical 27 s palabra a palabra (YouTube Shorts largo, web, TikTok) ----------
ass_karaoke(f'{OUT}/v1_karaoke.ass', W, H, 470, 46)
srt_frases(f'{OUT}/cuatro-humos_27s.srt')
run('-i', M, '-filter_complex', esmerilar_filtro() + f";[v2]ass={OUT}/v1_karaoke.ass[v]", '-map', '[v]', '-map', '0:a',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-b:a', '160k',
    '-movflags', '+faststart', f'{OUT}/V1_vertical_27s.mp4')

# ---------- V2 · corte de 12 s (TikTok, Reels, Shorts): 18 tiempos exactos ----------
# 2 tiempos de gancho + 4 casos × 3 tiempos + 4 de cierre = 18 × 16 = 288 fotogramas = 12,00 s
CORTES = [(0, 32), (112, 160), (256, 304), (338, 386), (450, 498), (592, 656)]
assert sum(b - a for a, b in CORTES) == 18 * T
fil, n = [], len(CORTES)
for i, (a, b) in enumerate(CORTES):
    ta, tb = a / FPS, b / FPS
    fil.append(f'[0:v]trim=start={ta:.4f}:end={tb:.4f},setpts=PTS-STARTPTS[v{i}]')
    fil.append(f'[0:a]atrim=start={ta:.4f}:end={tb:.4f},asetpts=PTS-STARTPTS,aresample=48000,'
               f'afade=t=in:d=0.008,afade=t=out:st={tb - ta - 0.012:.4f}:d=0.012[a{i}]')
fil.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[cv][ca]')
# en el corte corto no hay frase: una sola idea por plano (título + semáforo). Se esmerila la banda de la frase.
# El hueco «Aquí va tu clip real» (plano 2 del corte) también se tapa: un marcador no se publica.
CLAVES = ['Es agua', 'Refrigerante', 'Quema aceite', 'Sobra gasolina']
cab = open(f'{OUT}/v1_karaoke.ass').read().split('[Events]')[0].replace(',46,', ',58,')
ev = [f'Dialogue: 0,{ts(4/3 + 2*k + .2)},{ts(4/3 + 2*k + 1.97)},K,,0,0,0,,{{\\pos({W//2},{462})\\fad(60,80)\\c{ORO}\\fscx70\\fscy70\\t(0,140,\\fscx104\\fscy104)\\t(140,220,\\fscx100\\fscy100)}}{c}'
      for k, c in enumerate(CLAVES)]
open(f'{OUT}/v2_claves.ass', 'w').write(cab + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(ev) + '\n')
fil.append("[cv]split=2[w1_b][x];" + esmerilado('x', 410, 170, 26, 'w1', 'between(t,1.30,9.36)') +
           ";[w1]split=2[w2_b][y];" + esmerilado('y', 546, 70, 20, 'w2', 'between(t,1.30,3.36)') + f";[w2]ass={OUT}/v2_claves.ass[v]")
run('-i', M, '-filter_complex', ';'.join(fil), '-map', '[v]', '-map', '[ca]', '-c:v', 'libx264', '-preset', 'veryfast',
    '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', f'{OUT}/V2_vertical_12s.mp4')

# ---------- V3 · 16:9 para YouTube, la web y Fire TV ----------
def panel_169(path):
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(FONT + 'InterDisplay-Bold.otf', 66); fm = ImageFont.truetype(FONT + 'Inter-SemiBold.otf', 34)
    fs = ImageFont.truetype(FONT + 'Inter-Medium.otf', 28)
    d.text((110, 120), 'AVERÍAS COMUNES', font=fs, fill=(255, 200, 61, 255))
    d.multiline_text((110, 170), '¿De qué\ncolor sale\ntu humo?', font=fb, fill=(246, 242, 232, 255), spacing=10)
    d.multiline_text((110, 470), 'Cuatro colores,\nel mismo tubo,\nun veredicto.', font=fm, fill=(200, 204, 212, 255), spacing=12)
    d.text((110, 940), 'Recreación en 3D', font=fs, fill=(150, 154, 162, 255))
    datos = [((236, 239, 244), 'Blanco fino', 'Normal', (70, 200, 120)), ((235, 235, 235), 'Blanco espeso', 'Al taller ya', (235, 70, 55)),
             ((118, 148, 214), 'Azul', 'Revísalo pronto', (255, 200, 61)), ((20, 20, 20), 'Negro', 'Filtro de aire', (255, 200, 61))]
    for k, (c, nm, ver, vc) in enumerate(datos):
        y = 200 + k * 175; x = 1390
        d.ellipse((x, y, x + 96, y + 96), fill=(*c, 255), outline=(*vc, 255), width=8)
        d.text((x + 124, y + 6), nm, font=fm, fill=(246, 242, 232, 255))
        d.text((x + 124, y + 52), ver, font=fs, fill=(*vc, 255))
    im.save(path)
panel_169(f'{OUT}/panel_169.png')
fg_w = round(1080 * W / H / 2) * 2   # 608
run('-i', f'{OUT}/V1_vertical_27s.mp4', '-i', f'{OUT}/panel_169.png', '-filter_complex',
    f"[0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080,gblur=sigma=40,eq=brightness=-0.32:saturation=0.8[bg];"
    f"[b]scale={fg_w}:1080[fg];[bg][fg]overlay=(W-w)/2:0[c];[c][1:v]overlay=0:0[v]",
    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
    '-c:a', 'copy', '-movflags', '+faststart', f'{OUT}/V3_horizontal_27s.mp4')

# ---------- V4 · 4:5 para el feed de Instagram y Facebook ----------
run('-i', f'{OUT}/V1_vertical_27s.mp4', '-vf', 'crop=720:900:0:180,scale=1080:1350:flags=lanczos', '-c:v', 'libx264',
    '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', f'{OUT}/V4_feed_4x5_27s.mp4')
# ---------- Sonoridad por destino: las redes normalizan a unos −14 LUFS ----------
# Si el vídeo llega más bajo, la red no lo sube: suena flojo al lado del siguiente. Se ajusta en dos pasadas.
import json
def loud(src, dst, I):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', f'loudnorm=I={I}:TP=-1:LRA=9:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    af = (f"loudnorm=I={I}:TP=-1:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    run('-i', src, '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', dst); os.remove(src)
for f, I in [('V1_vertical_27s', -14), ('V2_vertical_12s', -14), ('V3_horizontal_27s', -14), ('V4_feed_4x5_27s', -14)]:
    os.rename(f'{OUT}/{f}.mp4', f'{OUT}/{f}_pre.mp4'); loud(f'{OUT}/{f}_pre.mp4', f'{OUT}/{f}.mp4', I)
print('ok')
