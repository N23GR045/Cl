# Sesión 21 · Auditor de fallos típicos de vídeo IA (gratis: ffmpeg + numpy + OpenCV).
# Mira un vídeo imagen a imagen y apunta, con su número de fotograma, los fallos que un ojo
# cansado deja pasar a velocidad normal:
#   corte        cambio de plano (no es fallo: sirve para no confundir cortes con fallos)
#   parpadeo     pulso de brillo que sube y baja en 1-4 imágenes sin corte
#   congelado    3 o más imágenes idénticas seguidas dentro de un plano con movimiento
#   salto        la imagen de después de un congelado cae lejos: faltan fotogramas
#   inventado    imagen intermedia sobre un salto seco (fundido o «derretido» de interpolación)
#   negro        imagen casi negra suelta (render o códec que se cae)
#   color        escalón de color sin corte (la gradación o el modelo cambian a mitad de plano)
#   cadencia     imágenes distintas por segundo (un 24 que en realidad es 12 «a doses»)
#   audio        sonoridad integrada (LUFS), pico real y muestras recortadas
#   costura      en bucles: distancia entre la última y la primera imagen
# Uso: python3 s21_auditor.py VIDEO [--bucle] [--json salida.json]
import sys, json, subprocess, re
import numpy as np, cv2

W, H = 180, 320   # se analiza a tamaño pequeño: los fallos temporales no necesitan 4K

def leer(path):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24
    fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
    return np.array(fr, dtype=np.float32), fps

def audio(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vn', '-af',
                        'ebur128=peak=true,astats=measure_overall=Peak_level+Number_of_samples:measure_perchannel=none',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    if 'Audio' not in r: return None
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); tp = re.findall(r'Peak:\s+(-?[\d.inf]+) dBFS', r)
    # muestras recortadas: tramos en que la onda se queda pegada al techo
    # canal a canal (mezclar a mono con -ac 1 suma y da recortes falsos)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True).stdout
    s = np.abs(np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)).max(axis=1)
    techo = np.abs(s) > 0.995
    pegadas = int(np.sum(techo[1:] & techo[:-1]))
    tramos = []
    if pegadas:
        idx = np.where(techo)[0]; seg = np.split(idx, np.where(np.diff(idx) > 4800)[0] + 1)
        tramos = [(round(float(g[0]) / 48000, 2), round(float(g[-1]) / 48000, 2)) for g in seg if len(g) > 20]
    return {'lufs': float(lufs[-1]) if lufs else None, 'pico_real_dbtp': float(tp[-1]) if tp and tp[-1] != '-inf' else None,
            'muestras_recortadas': pegadas, 'tramos_recortados_s': tramos}

def auditar(path, bucle=False):
    F, fps = leer(path); n = len(F)
    gris = F.mean(axis=3)
    d = np.array([np.abs(gris[i] - gris[i - 1]).mean() for i in range(1, n)])         # d[i-1] = |i - (i-1)|
    luz = gris.mean(axis=(1, 2))
    lab = np.array([cv2.cvtColor((f / 255).astype(np.float32), cv2.COLOR_BGR2LAB).reshape(-1, 3).mean(0) for f in F])
    mov = np.median(d[d > 0.05]) if np.any(d > 0.05) else 0.0
    ev = []

    # cortes: diferencia de histograma muy alta y también diferencia de píxel alta
    def hist(f): return cv2.calcHist([f.astype(np.uint8)], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3).ravel() / (W * H)
    hs = [hist(f) for f in F]
    cortes = [i for i in range(1, n) if 0.5 * np.abs(hs[i] - hs[i - 1]).sum() > 0.30 and d[i - 1] > 18]
    cerca = lambda i, k=2: any(abs(i - c) <= k for c in cortes)
    for c in cortes: ev.append({'f': c, 'tipo': 'corte'})

    # negro: imagen casi negra entre dos que no lo son
    for i in range(1, n - 1):
        if luz[i] < 8 and luz[i - 1] > 25 and (luz[i + 1] > 25 or (i + 2 < n and luz[i + 2] > 25 and luz[i+1] < 8)):
            ev.append({'f': i, 'tipo': 'negro', 'valor': round(float(luz[i]), 1)})
    negros = {e['f'] for e in ev if e['tipo'] == 'negro'}

    # parpadeo: residuo del brillo frente a su mediana móvil de 9 imágenes
    med = np.array([np.median(luz[max(0, i - 4):i + 5]) for i in range(n)])
    res = luz - med
    for i in range(n):
        if abs(res[i]) > 3.0 and not cerca(i, 3) and i not in negros and not any(abs(i - k) <= 1 for k in negros):
            ev.append({'f': i, 'tipo': 'parpadeo', 'valor': round(float(res[i]), 1)})

    # congelados y saltos: 3+ iguales dentro de un plano que se estaba moviendo
    i = 1
    while i < n:
        if d[i - 1] < 0.35:
            j = i
            while j < n and d[j - 1] < 0.35: j += 1
            largo = j - i + 1
            antes = d[max(0, i - 8):i - 1]; antes = antes[antes > 0.35]
            if largo >= 3 and len(antes) and np.median(antes) > 0.8 and not cerca(i, 1):
                ev.append({'f': i - 1, 'tipo': 'congelado', 'valor': largo})
                if j < n and d[j - 1] > 3 * np.median(antes) and not cerca(j, 1):
                    ev.append({'f': j, 'tipo': 'salto', 'valor': round(float(d[j - 1]), 1)})
            i = j
        i += 1

    # inventado: la imagen i cae «entre» i-1 e i+1, que están muy lejos la una de la otra
    for i in range(1, n - 1):
        pn = np.abs(gris[i + 1] - gris[i - 1]).mean()
        cp, cn = d[i - 1], d[i]
        if pn > max(10, 6 * mov) and min(cp, cn) > 0.25 * pn and max(cp, cn) < 0.9 * pn and i not in negros \
           and not any(abs(i - k) <= 1 for k in negros):
            ev.append({'f': i, 'tipo': 'inventado', 'valor': round(float(min(cp, cn) / pn), 2)})

    # color: escalón en a*/b* sin corte (media de 6 imágenes antes frente a 6 después)
    ult = -99
    for i in range(6, n - 6):
        if cerca(i, 6) or i - ult < 12: continue
        a0, a1 = lab[i - 6:i, 1:].mean(0), lab[i:i + 6, 1:].mean(0)
        paso = np.linalg.norm(a1 - a0)
        vecino = max(np.linalg.norm(lab[k, 1:] - lab[k - 1, 1:]) for k in range(i - 5, i + 6))
        if paso > 3.0 and vecino > 0.6 * paso:
            ev.append({'f': i, 'tipo': 'color', 'valor': round(float(paso), 1)}); ult = i

    distintas = int(np.sum(d > 0.35)) + 1
    info = {'archivo': path.split('/')[-1], 'fotogramas': n, 'fps': round(fps, 3), 'segundos': round(n / fps, 2),
            'distintas_por_seg': round(distintas / (n / fps), 1), 'movimiento_tipico': round(float(mov), 2),
            'cortes': len(cortes), 'audio': audio(path)}
    c = info['distintas_por_seg']
    if c < 0.7 * fps: ev.append({'f': 0, 'tipo': 'cadencia', 'valor': c})
    if bucle:
        info['costura'] = round(float(np.abs(gris[-1] - gris[0]).mean() / max(mov, 0.01)), 2)   # 1 = como un paso normal
    a = info['audio']
    if a and a['muestras_recortadas'] > 50: ev.append({'f': 0, 'tipo': 'audio', 'valor': a['tramos_recortados_s']})
    info['fallos'] = sorted([e for e in ev if e['tipo'] != 'corte'], key=lambda e: e['f'])
    info['cortes_en'] = cortes
    info['serie'] = {'luz': [round(float(x), 2) for x in luz], 'dif': [round(float(x), 2) for x in d],
                     'ab': [[round(float(x), 2) for x in v[1:]] for v in lab]}
    return info

def resumen(info):
    from collections import Counter
    k = Counter(e['tipo'] for e in info['fallos'])
    return ', '.join(f'{t} ×{v}' for t, v in k.items()) or 'sin fallos'

if __name__ == '__main__':
    p = sys.argv[1]; info = auditar(p, '--bucle' in sys.argv)
    print(info['archivo'], '·', info['segundos'], 's ·', info['distintas_por_seg'], 'distintas/s ·', resumen(info))
    for e in info['fallos']: print('  ', e)
    if '--json' in sys.argv: json.dump(info, open(sys.argv[sys.argv.index('--json') + 1], 'w'), ensure_ascii=False)
