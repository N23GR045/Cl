# Sesión 21 · Arreglo dirigido: lee el informe del auditor y repara solo los fotogramas señalados,
# cada fallo con su herramienta (nada de pasar un filtro a todo el vídeo):
#   parpadeo   → ganancia por canal hasta la mediana móvil del brillo (deflicker local)
#   congelado  → imágenes intermedias por flujo óptico entre la última buena y la del salto
#   negro      → lo mismo, entre la anterior y la siguiente buenas
#   inventado  → se repite la imagen buena más cercana del mismo plano (protección de la sesión 20)
#   color      → se busca el escalón exacto y se igualan media y contraste en Lab al plano de antes
#   audio      → adeclip (reconstruye la onda recortada) + limitador + loudnorm a −14 LUFS
# Lo que el ojo ya revisó y aceptó (humo que respira, rótulo que se funde, cartela fija) va en
# --aceptar y no se toca.
# Uso: python3 s21_arreglar.py CARPETA_FRAMES AUDIO.wav INFORME.json SALIDA.mp4 [--aceptar 9,10,26,318,...]
import sys, os, json, shutil, subprocess, glob
import numpy as np, cv2
SRC, WAV, REP, OUT = sys.argv[1:5]
acept = set()
if '--aceptar' in sys.argv: acept = {int(x) for x in sys.argv[sys.argv.index('--aceptar') + 1].split(',')}
rep = json.load(open(REP)); luz = np.array(rep['serie']['luz']); cortes = rep['cortes_en']
fallos = [e for e in rep['fallos'] if e['f'] not in acept]
work = OUT.replace('.mp4', '_frames'); shutil.rmtree(work, ignore_errors=True); shutil.copytree(SRC, work)
N = len(glob.glob(f'{work}/f*.jpg'))
P = lambda i: f'{work}/f{i:04d}.jpg'
rd = lambda i: cv2.imread(P(i)).astype(np.float32)
wr = lambda i, x: cv2.imwrite(P(i), np.clip(x, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
log = []

def entre(a, b, pasos):
    """Imágenes intermedias entre a y b por flujo óptico en los dos sentidos (Farnebäck, gratis en OpenCV)."""
    A, B = rd(a), rd(b); ga, gb = [cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY) for x in (A, B)]
    fab = cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 5, 31, 5, 7, 1.5, 0)
    fba = cv2.calcOpticalFlowFarneback(gb, ga, None, 0.5, 5, 31, 5, 7, 1.5, 0)
    h, w = ga.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # lo que no se mueve entre a y b (rótulos quemados, logotipo de esquina) no se deforma: se mezcla sin flujo
    quieto = cv2.dilate((np.abs(A - B).max(axis=2) < 10).astype(np.uint8), np.ones((3, 3), np.uint8))
    quieto = cv2.GaussianBlur(cv2.morphologyEx(quieto, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32), (7, 7), 0)[..., None]
    out = []
    for k in range(1, pasos + 1):
        t = k / (pasos + 1)
        wa = cv2.remap(A, xx - t * fba[..., 0], yy - t * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        wb = cv2.remap(B, xx - (1 - t) * fab[..., 0], yy - (1 - t) * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out.append(quieto * ((1 - t) * A + t * B) + (1 - quieto) * ((1 - t) * wa + t * wb))
    return out

tipos = {}
for e in fallos: tipos.setdefault(e['tipo'], []).append(e)

# parpadeo: agrupa pulsos cercanos y lleva cada imagen a la ganancia de sus vecinas sanas
pulsos = sorted(e['f'] for e in tipos.get('parpadeo', []))
malos = set(pulsos)
for f in pulsos:
    sanos = [k for k in range(f - 6, f + 7) if 0 <= k < N and k not in malos]
    ref = np.median([rd(k).reshape(-1, 3).mean(0) for k in sanos], axis=0)
    x = rd(f); g = ref / x.reshape(-1, 3).mean(0); wr(f, x * g)
    log.append(f'parpadeo {f}: ganancia {np.round(g, 3).tolist()}')

# congelado + salto: la imagen congelada es buena; las repetidas se sustituyen por intermedias hasta el salto
saltos = sorted(e['f'] for e in tipos.get('salto', []))
for e in tipos.get('congelado', []):
    f0, largo = e['f'], e['valor']; fin = f0 + largo
    if fin in saltos:
        for k, x in enumerate(entre(f0, fin, largo - 1)): wr(f0 + 1 + k, x)
        log.append(f'congelado {f0}–{fin - 1}: {largo - 1} intermedias por flujo óptico hasta el salto {fin}')

# negro: intermedias entre las vecinas buenas
for e in tipos.get('negro', []):
    a = e['f'] - 1; b = e['f'] + 1
    while b < N and rd(b).mean() < 8: b += 1
    for k, x in enumerate(entre(a, b, b - a - 1)): wr(a + 1 + k, x)
    log.append(f'negro {a + 1}–{b - 1}: reconstruidas entre {a} y {b}')

# inventado: si está pegado a un corte, se copia la imagen del plano al que pertenece
for e in tipos.get('inventado', []):
    f = e['f']
    nuevo = f + 1 if any(abs(f - c) <= 1 for c in cortes) or rd(f - 1).mean() == 0 else f - 1
    d0 = np.abs(rd(f) - rd(f - 1)).mean(); d1 = np.abs(rd(f) - rd(f + 1)).mean()
    nuevo = f + 1 if d1 <= d0 else f - 1
    shutil.copy(P(nuevo), P(f)); log.append(f'inventado {f}: sustituido por {nuevo} (se quita el fundido fantasma)')

# color: escalón exacto = mayor salto de a*/b* entre dos imágenes seguidas cerca del aviso
ab = lambda i: cv2.cvtColor((rd(i) / 255).astype(np.float32), cv2.COLOR_BGR2LAB)
ev = sorted(e['f'] for e in tipos.get('color', []))
def escalon(f):
    cand = [k for k in range(max(1, f - 8), min(N, f + 9))]
    return max(cand, key=lambda k: np.linalg.norm(ab(k).reshape(-1, 3).mean(0)[1:] - ab(k - 1).reshape(-1, 3).mean(0)[1:]))
pares = [(escalon(ev[i]), escalon(ev[i + 1])) for i in range(0, len(ev) - 1, 2)]
for a, b in pares:
    # referencia = el plano sano de antes y el de después, mezclados según avanza el tramo (el plano evoluciona)
    st = lambda ks: (lambda r: (r.mean(0), r.std(0)))(np.stack([ab(k) for k in ks]).reshape(-1, 3))
    (m0, s0), (m1, s1) = st(range(a - 6, a)), st(range(b, min(N, b + 6)))
    for f in range(a, b):
        t = (f - a + 0.5) / (b - a); mu_r, sd_r = (1 - t) * m0 + t * m1, (1 - t) * s0 + t * s1
        L = ab(f); m, s = L.reshape(-1, 3).mean(0), L.reshape(-1, 3).std(0)
        L2 = (L - m) / np.maximum(s, 1e-3) * sd_r + mu_r; L2[..., 0] = L[..., 0]   # la luz no se toca, solo el color
        wr(f, cv2.cvtColor(L2.astype(np.float32), cv2.COLOR_LAB2BGR) * 255)
    log.append(f'color {a}–{b - 1}: igualado en Lab al plano sano de antes y de después')

# audio
def ff(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
af = 'adeclip=window=55:threshold=8,' if 'audio' in tipos else ''
ff('-i', WAV, '-af', af + 'loudnorm=I=-14:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.75:level=false:attack=1:release=60,aresample=48000', OUT.replace('.mp4', '.wav'))
if af: log.append('audio: adeclip + limitador + loudnorm −14 LUFS')
else: log.append('audio: limitador + loudnorm −14 LUFS')
ff('-framerate', '24', '-i', f'{work}/f%04d.jpg', '-i', OUT.replace('.mp4', '.wav'), '-c:v', 'libx264', '-preset', 'veryfast',
   '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT)
print('\n'.join(log))
json.dump(log, open(OUT.replace('.mp4', '_log.json'), 'w'), ensure_ascii=False)
