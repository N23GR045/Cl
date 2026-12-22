# IA Visual · Sesion 16 — De fotograma a video. Medidor en dos modos, sin internet ni claves.
#   python3 s16-medidor.py distancia INICIO.png FIN.png          -> ¿cabe este salto en un solo clip?
#   python3 s16-medidor.py clip VIDEO.mp4 [INICIO.png FIN.png]   -> ¿el modelo interpolo de verdad o hizo trampa?
# Trampas que detecta: fundido (mezcla de los dos fotogramas en vez de movimiento), prisa (se queda quieto y
# salta al final), y extremos que no coinciden con lo que subiste. Salida: texto + JSON en la ultima linea.
import sys, json, cv2, numpy as np

def lee(p, size=None):
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if im is None: sys.exit(f'No puedo abrir {p}')
    return cv2.resize(im, size, interpolation=cv2.INTER_AREA) if size else im

def frames(video, w=320):
    cap = cv2.VideoCapture(video); out = []; fps = cap.get(cv2.CAP_PROP_FPS) or 24
    while True:
        ok, f = cap.read()
        if not ok: break
        h = round(f.shape[0]*w/f.shape[1]); out.append(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA))
    return out, fps

def de_lab(a, b):  # diferencia de color media (aprox. Delta E 76 sobre Lab de OpenCV, reescalado a 0-100)
    la = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); lb = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32)
    for x in (la, lb): x[..., 0] *= 100/255; x[..., 1:] -= 128
    return float(np.sqrt(((la-lb)**2).sum(-1)).mean())

def ssim(a, b):
    a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float64); b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float64)
    C1, C2 = 6.5025, 58.5225; g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5)
    ma, mb = g(a), g(b); va, vb, cab = g(a*a)-ma**2, g(b*b)-mb**2, g(a*b)-ma*mb
    return float((((2*ma*mb+C1)*(2*cab+C2))/((ma**2+mb**2+C1)*(va+vb+C2))).mean())

def flujo(a, b):
    ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b))
    f = cv2.calcOpticalFlowFarneback(ga, gb, None, .5, 4, 21, 5, 7, 1.5, 0)
    back = cv2.calcOpticalFlowFarneback(gb, ga, None, .5, 4, 21, 5, 7, 1.5, 0)
    h, w = ga.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bx = cv2.remap(back[..., 0], xx+f[..., 0], yy+f[..., 1], cv2.INTER_LINEAR)
    by = cv2.remap(back[..., 1], xx+f[..., 0], yy+f[..., 1], cv2.INTER_LINEAR)
    incoh = np.hypot(f[..., 0]+bx, f[..., 1]+by) > 1.5   # ida y vuelta no cuadran: el pixel no tiene pareja clara
    gx, gy = cv2.Sobel(ga, cv2.CV_32F, 1, 0), cv2.Sobel(ga, cv2.CV_32F, 0, 1); tex = np.hypot(gx, gy) > 40   # solo zonas con detalle
    if tex.sum() < 50: tex = np.ones_like(tex)
    mag = np.hypot(f[..., 0], f[..., 1])/w*100
    return float(np.percentile(mag[tex], 75)), float(incoh[tex].mean()*100)

def encaje(a, b):
    """¿Es B un trozo ampliado de A (o al reves)? Mide si los dos fotogramas comparten eje de camara.
    Devuelve (parecido 0-1, zoom estimado). Un empuje o alejamiento limpio encaja; otro eje o otra escena no."""
    A, B = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); h, w = A.shape; best = (-1.0, 1.0)
    for s in np.linspace(1, 4, 25):
        for X, Y, z in ((A, B, s), (B, A, -s)):
            t = cv2.resize(Y, (int(w/s), int(h/s)), interpolation=cv2.INTER_AREA)
            r = float(cv2.matchTemplate(X, t, cv2.TM_CCOEFF_NORMED).max()); best = max(best, (r, z))
    return best

def distancia(pi, pf):
    a = lee(pi); b = lee(pf, (a.shape[1], a.shape[0])); a, b = (cv2.resize(x, (320, round(320*a.shape[0]/a.shape[1]))) for x in (a, b))
    e, z = encaje(a, b)
    d = dict(encaje=round(e, 2), zoom=f"{abs(z):.2f}x {'empuje' if z > 1.05 else 'alejamiento' if z < -1.05 else 'sin zoom'}",
             delta_e=round(de_lab(a, b), 1), ssim=round(ssim(a, b), 3))
    d['mov_p75_pct'], d['sin_pareja_pct'] = (round(v, 1) for v in flujo(a, b))
    d['veredicto'] = 'VERDE' if e >= .8 and d['delta_e'] < 15 else 'AMBAR' if e >= .65 else 'ROJO'
    d['consejo'] = {'VERDE': 'Cabe en un clip: el prompt solo describe el movimiento que los une.',
                    'AMBAR': 'Salto grande pero con camino: describe ese camino en el prompt (empuje, giro) y da tiempo (6-8 s).',
                    'ROJO': 'Demasiado lejos: el modelo inventará un fundido o una transformación. Parte en dos con un fotograma intermedio o usa un corte.'}[d['veredicto']]
    return d

def clip(video, pi=None, pf=None):
    fs, fps = frames(video); n = len(fs)
    if n < 6: sys.exit('Clip demasiado corto')
    S, E = (lee(pi, fs[0].shape[1::-1]) if pi else fs[0]), (lee(pf, fs[0].shape[1::-1]) if pf else fs[-1])
    s, e = S.astype(np.float32), E.astype(np.float32); d = e-s; dd = float((d*d).sum()) or 1
    # 1) Fundido: cada fotograma intermedio se explica como mezcla (1-a)*inicio + a*fin con residuo pequeno
    res = []
    for f in fs[1:-1]:
        x = f.astype(np.float32); a = float(((x-s)*d).sum()/dd)
        if .15 < a < .85: res.append(float(np.abs(x-(s+a*d)).mean()/(np.abs(d).mean()+1e-6)))   # solo fotogramas "a medio camino"
    fundido = float(np.median(res)) if len(res) >= 3 else 1.0
    # 1b) Fantasmas: una mezcla de dos imagenes pierde contraste local justo en medio; el movimiento real no
    nit = [float(cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.CV_32F).var()) for f in fs]
    ref = (np.mean(nit[:3])+np.mean(nit[-3:]))/2 or 1; caida = 1-min(nit[n//4: n-n//4])/ref
    # 2) Prisa: que parte del cambio total ocurre en el ultimo 20 % del clip
    en = [float(np.abs(fs[i+1].astype(np.float32)-fs[i].astype(np.float32)).mean()) for i in range(n-1)]
    tot = sum(en) or 1; cola = sum(en[int(.8*(n-1)):])/tot; cabeza = sum(en[:int(.2*(n-1))])/tot
    # 3) Extremos: ¿empieza y acaba donde le pediste?
    ext = (round(ssim(fs[0], S), 3), round(ssim(fs[-1], E), 3))
    r = dict(fotogramas=n, fps=round(fps, 2), fundido=round(fundido, 3), caida_nitidez_pct=round(caida*100, 1), cambio_ultimo_20pct=round(cola*100, 1),
             cambio_primer_20pct=round(cabeza*100, 1), ssim_inicio=ext[0], ssim_fin=ext[1])
    avisos = []
    if fundido < .35 or caida > .3: avisos.append('FUNDIDO: el medio es una mezcla de los dos extremos, no movimiento (fantasmas).')
    if cola > .5: avisos.append('PRISA: mas de la mitad del cambio ocurre al final; el clip "salta" a la ultima imagen.')
    if cabeza > .5: avisos.append('ARRANQUE BRUSCO: la mitad del cambio ocurre al principio.')
    if pi and ext[0] < .6: avisos.append('El primer fotograma no se parece al que subiste.')
    if pf and ext[1] < .6: avisos.append('El ultimo fotograma no se parece al que subiste.')
    r['veredicto'] = 'BIEN' if not avisos else 'REVISAR'; r['avisos'] = avisos
    return r

if __name__ == '__main__':
    modo = sys.argv[1]
    r = distancia(*sys.argv[2:4]) if modo == 'distancia' else clip(*sys.argv[2:5])
    for k, v in r.items(): print(f'{k:>22}: {v}')
    print(json.dumps(r, ensure_ascii=False))
