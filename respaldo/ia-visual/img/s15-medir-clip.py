# IA Visual · Sesion 15 — mide dos cosas en un clip hecho con la carta de ajuste:
#   1) recorrido de la camara (desplazamiento del fondo, en % del ancho)  2) ritmo de la llave colgada.
# Uso: python3 s15-medir-clip.py clip.mp4 [mas.mp4 ...]     (pip install opencv-python-headless numpy)
# Funciona si el clip conserva el encuadre inicial de la carta (pared arriba, llave hacia el centro).
import sys, json, cv2, numpy as np

def leer(p):
    c = cv2.VideoCapture(p); fps = c.get(cv2.CAP_PROP_FPS); q = []
    while True:
        ok, f = c.read()
        if not ok: break
        q.append(cv2.cvtColor(cv2.resize(f, (640, 360)), cv2.COLOR_BGR2GRAY))
    return q, fps

def fondo(a, b, anterior):
    """desplazamiento horizontal y vertical de la pared entre dos fotogramas (mediana de puntos seguidos)"""
    m = np.zeros_like(a); m[20:235, 8:632] = 255
    p = cv2.goodFeaturesToTrack(a, 250, .004, 6, mask=m)
    if p is None: return anterior
    q, s, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(25, 25), maxLevel=3)
    d = (q-p)[s.ravel() == 1].reshape(-1, 2)
    return np.median(d, 0) if len(d) > 8 else anterior

def medir(p, paso=1/12):
    q, fps = leer(p); k = max(1, round(fps*paso)); q = q[::k]; dt = k/fps
    x, y, v = [0], [0], np.zeros(2)
    for a, b in zip(q, q[1:]):
        v = fondo(a, b, v); x.append(x[-1]+v[0]); y.append(y[-1]+v[1])
    x, y = np.array(x), np.array(y)
    # llave: centro de lo que cambia respecto a la mediana, con el fondo alineado
    M = [cv2.warpAffine(f, np.float32([[1, 0, -dx], [0, 1, -dy]]), (640, 360)).astype(np.float32) for f, dx, dy in zip(q, x, y)]
    Z = np.array([f[60:165, 285:400] for f in M]); med = np.median(Z, 0)
    dif = np.clip(med-Z-9, 0, None)                         # mas oscuro que la pared
    cx = (dif*np.arange(Z.shape[2])).sum((1, 2))/np.maximum(dif.sum((1, 2)), 1)
    s = cx-np.convolve(np.pad(cx, 6, 'edge'), np.ones(13)/13, 'valid')
    e = np.abs(np.fft.rfft(s*np.hanning(len(s)), 2048)); f = np.fft.rfftfreq(2048, dt); ok = (f > .2) & (f < 2.5)
    return dict(clip=p.split('/')[-1], camara_pct=[round(float(-v/6.4), 2) for v in x], vertical_px=round(float(np.ptp(y)), 2),
                total_pct=round(float(-x[-1]/6.4), 1), quieta_al_principio_pct=round(float(np.abs(x[:int(1.9/dt)]).max()/6.4), 2),
                quieta_al_final_pct=round(float(np.ptp(x[int(5.15/dt):])/6.4), 2), periodo_llave_s=round(float(1/f[ok][e[ok].argmax()]), 2))

if __name__ == '__main__':
    r = [medir(p) for p in sys.argv[1:]]
    for d in r: print({k: v for k, v in d.items() if k != 'camara_pct'})
    json.dump(r, open('s15-medidas.json', 'w'))
