# IA Visual · Sesion 17 — Continuidad entre clips. Medidor de empalmes (corte entre el clip A y el clip B), sin internet.
#   python3 s17-empalme.py medir A.mp4 B.mp4            -> mide el corte: salto de color, de velocidad, espejo y fotograma repetido
#   python3 s17-empalme.py igualar A.mp4 B.mp4 OUT.mp4  -> iguala el color de B al final de A (transferencia Lab media/desviacion)
#   python3 s17-empalme.py juego CARPETA_FOTOGRAMAS OUT  -> (laboratorio) arma los seis empalmes de la sesion a partir de los renders
# Salida de medir: texto + JSON en la ultima linea.
import sys, os, json, glob, cv2, numpy as np

def frames(video, w=320):
    cap = cv2.VideoCapture(video); out = []; fps = cap.get(cv2.CAP_PROP_FPS) or 24
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(cv2.resize(f, (w, round(f.shape[0]*w/f.shape[1])), interpolation=cv2.INTER_AREA))
    return out, fps

def lab(f):
    x = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); x[..., 0] *= 100/255; x[..., 1:] -= 128; return x

def de_global(a, b):   # diferencia del color medio de la imagen (no se deja enganar por el movimiento)
    return float(np.linalg.norm(lab(a).reshape(-1, 3).mean(0)-lab(b).reshape(-1, 3).mean(0)))

def ssim(a, b):
    a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float64); b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float64)
    C1, C2 = 6.5025, 58.5225; g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5)
    ma, mb = g(a), g(b); va, vb, cab = g(a*a)-ma**2, g(b*b)-mb**2, g(a*b)-ma*mb
    return float((((2*ma*mb+C1)*(2*cab+C2))/((ma**2+mb**2+C1)*(va+vb+C2))).mean())

def paso(a, b):         # cuanto cambia la imagen de un fotograma al siguiente (0-100), solo luminancia
    ga, gb = (cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32) for x in (a, b))
    return float(np.abs(ga-gb).mean()/2.55)

def medir(va, vb):
    A, fps = frames(va); B, _ = frames(vb)
    if len(A) < 6 or len(B) < 6: sys.exit('Cada clip necesita al menos 6 fotogramas')
    a, b = A[-1], B[0]
    antes = [paso(A[i], A[i+1]) for i in range(len(A)-5, len(A)-1)]          # ritmo justo antes del corte
    despues = [paso(B[i], B[i+1]) for i in range(0, 4)]                       # ritmo justo despues
    ref = float(np.median(antes)) or .01
    r = dict(fps=round(fps, 2),
             salto_color_dE=round(de_global(a, b), 2),
             color_referencia_dE=round(float(np.median([de_global(A[i], A[i+1]) for i in range(len(A)-5, len(A)-1)])), 2),
             paso_en_corte=round(paso(a, b)/ref, 2),               # 1 = el corte avanza lo mismo que un fotograma normal
             ritmo_despues=round(float(np.median(despues))/ref, 2),  # 1 = B se mueve a la misma velocidad que A
             ssim_corte=round(ssim(a, b), 3), ssim_espejo=round(ssim(a, cv2.flip(b, 1)), 3))
    av = []
    if r['salto_color_dE'] > max(2.0, 4*r['color_referencia_dE']): av.append(f"COLOR: el clip B cambia el color medio {r['salto_color_dE']} dE de golpe. Usa 'igualar' o etalona los dos juntos.")
    espejo = r['ssim_espejo'] > r['ssim_corte']+.08
    if r['paso_en_corte'] < .25: av.append('REPETIDO: el primer fotograma de B es el ultimo de A. Quita un fotograma en el corte o se vera un tiron.')
    elif r['paso_en_corte'] > 3 and not espejo: av.append(f"SALTO: el corte avanza {r['paso_en_corte']} veces lo normal. Falta tiempo entre A y B (o B no arranca del ultimo fotograma de A).")
    if r['ritmo_despues'] > 1.4: av.append(f"VELOCIDAD: B va {r['ritmo_despues']}x mas rapido que A. Ajusta duracion del clip o el prompt de ritmo.")
    elif r['ritmo_despues'] < .5: av.append(f"VELOCIDAD: B va a {r['ritmo_despues']}x de A: frena en seco.")
    if espejo: av.append('ESPEJO: B encaja mejor dado la vuelta. Se ha cruzado el eje (izquierda y derecha cambiadas).')
    r['veredicto'] = 'EMPALME LIMPIO' if not av else 'REVISAR'; r['avisos'] = av
    return r

def transferir(f, ref_stats):
    x = lab(f); m, s = x.reshape(-1, 3).mean(0), x.reshape(-1, 3).std(0)+1e-6; M, S = ref_stats
    y = (x-m)/s*S+M; y[..., 0] *= 255/100; y[..., 1:] += 128
    return cv2.cvtColor(np.clip(y, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

def igualar(va, vb, out):
    A, fps = frames(va, 640); B, _ = frames(vb, 640)
    ref = np.concatenate([lab(f).reshape(-1, 3) for f in A[-3:]]); ref = (ref.mean(0), ref.std(0))
    # misma correccion para todo B (calculada en sus 3 primeros fotogramas), para no hacer parpadear el clip
    src = np.concatenate([lab(f).reshape(-1, 3) for f in B[:3]]); m, s = src.mean(0), src.std(0)+1e-6
    w = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), fps, B[0].shape[1::-1])
    for f in B:
        x = lab(f); y = (x-m)/s*ref[1]+ref[0]; y[..., 0] *= 255/100; y[..., 1:] += 128
        w.write(cv2.cvtColor(np.clip(y, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))
    w.release(); return out

def escribe(fs, out, fps=12):
    w = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), fps, fs[0].shape[1::-1])
    for f in fs: w.write(f)
    w.release()

def deriva(f):          # un clip B regenerado: algo mas claro y calido (lo tipico de pedirle a otro modelo o a otra semilla)
    x = f.astype(np.float32); x *= 1.10; x[..., 2] *= 1.08; x[..., 0] *= .90; return np.clip(x, 0, 255).astype(np.uint8)

def juego(carpeta, out):
    os.makedirs(out, exist_ok=True)
    F = {int(os.path.basename(p)[-7:-4]): cv2.imread(p) for p in sorted(glob.glob(f'{carpeta}/motivada-*.png'))}
    A = [F[i] for i in range(56, 78)]                                             # clip A: 4,67 s -> 6,42 s
    casos = {'limpio': [F[i] for i in range(78, 96)],
             'repetido': [F[i] for i in range(77, 96)],                          # B arranca en el ultimo de A (extend sin recortar)
             'color': [deriva(F[i]) for i in range(78, 96)],
             'salto': [F[i] for i in range(84, 96)],                             # faltan 0,5 s entre A y B
             'espejo': [cv2.flip(F[i], 1) for i in range(78, 96)],               # B rodado desde el otro lado del eje
             'velocidad': [F[i] for i in list(range(78, 96, 2))+[95]*9]}         # B va al doble (y se queda quieto al final)
    escribe(A, f'{out}/s17-clip-A.mp4'); R = {}
    for k, B in casos.items():
        escribe(B, f'{out}/s17-B-{k}.mp4'); escribe(A+B, f'{out}/s17-empalme-{k}.mp4')
        R[k] = medir(f'{out}/s17-clip-A.mp4', f'{out}/s17-B-{k}.mp4')
        tira = np.hstack([cv2.resize(x, (320, 180)) for x in A[-2:]+B[:2]]); cv2.line(tira, (640, 0), (640, 180), (61, 200, 255), 3)
        cv2.imwrite(f'{out}/s17-tira-{k}.jpg', tira, [cv2.IMWRITE_JPEG_QUALITY, 82])
    igualar(f'{out}/s17-clip-A.mp4', f'{out}/s17-B-color.mp4', f'{out}/s17-B-color-igualado.mp4')
    R['color_igualado'] = medir(f'{out}/s17-clip-A.mp4', f'{out}/s17-B-color-igualado.mp4')
    json.dump(R, open(f'{out}/s17-medidas.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in R.items(): print(f"{k:>15}: {v['veredicto']:<15} dE {v['salto_color_dE']:>5}  corte {v['paso_en_corte']:>5}  ritmo {v['ritmo_despues']:>5}  ssim {v['ssim_corte']} / espejo {v['ssim_espejo']}  {v['avisos']}")
    return R

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'juego': juego(sys.argv[2], sys.argv[3]); sys.exit()
    r = medir(*sys.argv[2:4]) if m == 'medir' else {'salida': igualar(*sys.argv[2:5])}
    for k, v in r.items(): print(f'{k:>18}: {v}')
    print(json.dumps(r, ensure_ascii=False))
