# ¿Está cada golpe donde dice la partitura? Compara los ataques detectados en el audio con los tiempos escritos.
import librosa, numpy as np, json, sys
from s16_partitura import *
y, sr = librosa.load(sys.argv[1], sr=48000, mono=True); hop = 256
on = librosa.onset.onset_detect(y=y, sr=sr, hop_length=hop, backtrack=False, units='time', delta=.03, wait=4)
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop); t = librosa.times_like(env, sr=sr, hop_length=hop)
ev = dict(lluvia=LLUVIA, gordo=GORDO[:2], fino=FINO[:1], dedo=DEDO, clic=[CLIC_ON, CLIC_OFF], fila=FILA, hallazgo=[HALLAZGO], entra=[ENTRA], tope=[TOPE], melodia=[c(a, b) for a, b, _ in MELO])
res = {}; allv = []
for n, L in ev.items():
    d = []
    for f in L:
        x = f/FPS; m = (t > x-.045) & (t < x+.045); d.append((t[m][np.argmax(env[m])]-x)*1000)
    res[n] = [round(float(np.mean(d)),1), round(float(np.max(np.abs(d))),1)]; allv += d
tb, _ = librosa.beat.beat_track(y=y, sr=sr, start_bpm=90)
rms = lambda a, b: round(float(20*np.log10(np.sqrt(np.mean(y[int(a/FPS*sr):int(b/FPS*sr)]**2)))),1)
print(json.dumps(dict(grupos=res, n=len(allv), media_ms=round(float(np.mean(allv)),1), peor_ms=round(float(np.max(np.abs(allv))),1), bpm=float(np.atleast_1d(tb)[0]), db=dict(intro=rms(c(1),c(3)), conteo=rms(c(3),c(4)), estrofa=rms(c(5),c(7)), silencio=rms(c(7),c(8)), estribillo=rms(c(8),c(12)))), ensure_ascii=False))
