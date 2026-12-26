# IA Visual · Sesión 18 — Medidor de labios (sin internet ni claves).
# Compara cuánto se abre la boca en el vídeo con la energía de la voz y dice:
#   - desfase en ms (positivo = el sonido llega TARDE respecto a la boca)
#   - cierres de labios mientras se habla (m, b, p): una boca de muñeco no cierra nunca
#   - sílabas por segundo (picos de voz) contra el tope de 6,5 de una discusión
# Uso:
#   python3 s18-labios.py medir VIDEO.mp4 [AUDIO.wav]     (sin AUDIO, usa la pista del vídeo)
#   python3 s18-labios.py medir VIDEO.mp4 --roi x,y,w,h   (zona de la boca a mano)
# Requisitos: opencv-python, numpy, scipy, ffmpeg.
import sys, json, subprocess, tempfile, os, wave
import numpy as np, cv2
from scipy.signal import find_peaks

# Ventanas de la recomendación ITU-R BT.1359 (detectable / aceptable)
SONIDO_ANTES_DETECTABLE, SONIDO_ANTES_ACEPTABLE = 45, 90     # ms
SONIDO_TARDE_DETECTABLE, SONIDO_TARDE_ACEPTABLE = 125, 185   # ms

def leer_video(p):
    cap = cv2.VideoCapture(p); fps = cap.get(cv2.CAP_PROP_FPS) or 24; fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32))
    return np.array(fr), fps

def leer_audio(video, wav=None, sr=16000):
    tmp = tempfile.mktemp(suffix='.wav')
    src = wav or video
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-ac', '1', '-ar', str(sr), tmp], check=True)
    w = wave.open(tmp); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    os.remove(tmp); return x, sr

def zona_boca(fr):
    # La boca es lo que más cambia en un primer plano de alguien hablando:
    # tomamos la varianza temporal, la suavizamos y nos quedamos con su mancha mayor.
    # percentil 75 de los cambios entre fotogramas: un parpadeo (2-3 fotogramas) no pesa, la boca sí
    v = np.percentile(np.abs(np.diff(fr, axis=0)), 75, axis=0); v = cv2.GaussianBlur(v, (0, 0), 3)
    m = (v > np.percentile(v, 99.3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: raise SystemExit('No encuentro una zona que se mueva: pasa --roi x,y,w,h')
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); x, y, w, h = st[i, :4]
    pad = max(w, h) // 3
    return max(x - pad, 0), max(y - pad, 0), w + 2 * pad, h + 2 * pad

def apertura(fr, roi):
    x, y, w, h = roi; z = fr[:, y:y + h, x:x + w]
    umbral = np.percentile(z, 6)                  # lo más oscuro: el interior de la boca
    a = (z < umbral + 6).reshape(len(z), -1).mean(1)
    a = a - np.percentile(a, 5); return np.clip(a / (np.percentile(a, 98) + 1e-9), 0, 1.2)

def envolvente(x, sr, fps_out=100):
    hop = sr // fps_out
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    e = e / (e.max() + 1e-9); return e

def medir(video, wav=None, roi=None):
    fr, fps = leer_video(video); x, sr = leer_audio(video, wav)
    roi = roi or zona_boca(fr)
    ab = apertura(fr, roi)
    env = envolvente(x, sr)                                     # 100 muestras/s
    t_v = np.arange(len(ab)) / fps
    t_a = np.arange(len(env)) / 100
    ab100 = np.interp(t_a, t_v, ab, right=0)
    # Desfase: correlación de niveles (boca abierta contra voz sonando). Los cambios sílaba a sílaba
    # se repiten cada ~0,2 s y engañan; los niveles llevan además la pausa entre frases, que es única.
    def z(v): return (v - v.mean()) / (v.std() + 1e-9)
    za, ze = z(ab100), z(np.sqrt(env))
    lags = np.arange(-40, 41)                                   # ±400 ms
    c = [np.mean(za[max(0, -l):len(za) - max(0, l)] * ze[max(0, l):len(ze) - max(0, -l)]) for l in lags]
    best = lags[int(np.argmax(c))]; desfase = int(best * 10)    # >0: la voz va detrás de la boca
    # Habla activa y cierres de labios dentro de ella (desplazando la voz al tiempo de la boca)
    env_al = np.roll(env, -best)
    habla = env_al > 0.12
    if habla.any():
        i0, i1 = np.argmax(habla), len(habla) - np.argmax(habla[::-1])
    else:
        i0 = i1 = 0
    tramo = ab100[i0:i1]
    cerrada = tramo < 0.12
    cierres = int(np.sum(np.diff(cerrada.astype(int)) == 1))
    # quitamos la pausa entre frases (silencio largo) para no contarla como cierre de m
    sil = env_al[i0:i1] < 0.05
    pausas = int(np.sum(np.diff((np.convolve(sil, np.ones(25), 'same') >= 25).astype(int)) == 1))
    cierres_habla = max(cierres - pausas, 0)
    picos, _ = find_peaks(np.convolve(env, np.ones(3) / 3, 'same'), height=0.10, distance=6, prominence=0.03)
    # duración hablada: el tramo con voz menos los silencios de más de 0,25 s
    silencio_largo = 0; run = 0
    for v in sil:
        run = run + 1 if v else 0
        if run == 25: silencio_largo += 25
        elif run > 25: silencio_largo += 1
    dur_habla = max((i1 - i0 - silencio_largo) / 100, 0.1)
    sil_s = round(len(picos) / dur_habla, 2)
    avisos = []
    if desfase > SONIDO_TARDE_ACEPTABLE: avisos.append('sonido tarde: inaceptable')
    elif desfase > SONIDO_TARDE_DETECTABLE: avisos.append('sonido tarde: se nota')
    if -desfase > SONIDO_ANTES_ACEPTABLE: avisos.append('sonido antes que la boca: inaceptable')
    elif -desfase > SONIDO_ANTES_DETECTABLE: avisos.append('sonido antes que la boca: se nota')
    if cierres_habla == 0: avisos.append('la boca no cierra en ninguna m, b o p')
    if sil_s > 6.5: avisos.append('demasiado rápido para el castellano (más de 6,5 sílabas/s)')
    return {'video': os.path.basename(video), 'roi': [int(v) for v in roi], 'desfase_ms': desfase,
            'cierres_en_habla': cierres_habla, 'silabas_s': sil_s, 'picos_voz': int(len(picos)),
            'veredicto': 'limpio' if not avisos else 'revisar', 'avisos': avisos}

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] != 'medir': print(__doc__ or 'uso: medir VIDEO [AUDIO] [--roi x,y,w,h]'); sys.exit(1)
    roi = None
    if '--roi' in a:
        i = a.index('--roi'); roi = tuple(int(v) for v in a[i + 1].split(',')); a = a[:i] + a[i + 2:]
    print(json.dumps(medir(a[1], a[2] if len(a) > 2 else None, roi), ensure_ascii=False, indent=1))
