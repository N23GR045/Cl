# Banda sonora de «Dieciocho llaves», escrita desde la misma partitura que la imagen.
import numpy as np, sys, os, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s17_partitura import *
SR = 48000; N = int(TOTAL / FPS * SR) + SR
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(17)
SIN = len(sys.argv) > 2 and sys.argv[2] == 'sin'   # versión de control: la música no se calla
def s(f): return int(f / FPS * SR)
def X(d): return np.arange(int(SR * d)) / SR
def put(sig, f, g=1., pan=0.):
    i = s(f) if isinstance(f, int) else int(f * SR); n = min(len(sig), N - i)
    L[i:i+n] += sig[:n] * g * (1 - max(pan, 0)); R[i:i+n] += sig[:n] * g * (1 + min(pan, 0))
def env(t, a, d): return np.minimum(t / a, 1) * np.exp(-t / d)
def metal(f0, d=.6):
    t = X(d * 3); return sum(np.sin(2*np.pi*f0*k*t) * np.exp(-t/(d/k**.5)) / k for k in (1, 2.76, 5.4, 8.93)) * env(t, .001, 9)
def ruido(d): return rng.standard_normal(int(SR * d))
def paso_bajo(x, a): y = np.zeros_like(x); acc = 0.
for _ in [0]: pass
def lp(x, a):
    y = np.empty_like(x); acc = 0.
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
NOTAS = {'La2': 110, 'Do3': 130.8, 'Mi3': 164.8, 'Sol3': 196, 'La3': 220, 'Do4': 261.6, 'Re4': 293.7, 'Mi4': 329.6, 'Sol4': 392, 'La4': 440, 'Do5': 523.3, 'Mi5': 659.3}
def pulsado(f0, d=.5):
    t = X(d); return (np.sin(2*np.pi*f0*t) + .4*np.sin(2*np.pi*2*f0*t) + .15*np.sin(2*np.pi*3*f0*t)) * env(t, .002, d/4)
def pad(fs, d, g):
    t = X(d); x = sum(np.sin(2*np.pi*f*t + .3*np.sin(2*np.pi*.2*t)) + .5*np.sin(2*np.pi*f*1.003*t) for f in fs)
    return x * np.minimum(t/1.2, 1) * np.minimum((d - t)/.4, 1) * g
def bombo():
    t = X(.45); f = 48 + 90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*7)

# Pulso: bombo en cada tiempo desde el contexto hasta el silencio, cada vez un poco más fuerte
for b in range(2, 20 if SIN else 17):
    put(bombo(), b*T, .5 + .03*b)
# Lecho armónico (La menor con séptima) que crece hasta el silencio
put(pad((NOTAS['La2'], NOTAS['Mi3'], NOTAS['Sol3'], NOTAS['Do4']), ((SILENCIO[1] if SIN else SILENCIO[0]) - 2*T)/FPS, .05), 2*T)
# Golpes de la partitura
arpegio = ['La3','Do4','Mi4','Sol4','La4','Do5','Mi4','Sol4', 'La4','Do5','Mi5','La4','Do5','Mi5','Sol4','La4']
k = 0
for f, tipo in GOLPES:
    if tipo == 'tintineo': put(metal(2310, .25), f, .25, .2); put(metal(3120, .2), f+1, .15, -.2)
    elif tipo == 'persiana':
        d = (7*T - 5*T - 6) / FPS; t = X(d); x = ruido(d) * (.5 + .5*np.sign(np.sin(2*np.pi*22*t))) * np.minimum(t/.05, 1) * np.minimum((d-t)/.1, 1)
        put(lp(x, .25), 5*T + 6, .25, .5); put(metal(180, .3), 7*T - 1, .4)
    elif tipo == 'cartel': put(lp(ruido(.03), .5), f, .5, -.3); t = X(1.2); put(np.sin(2*np.pi*120*t) * .5 * np.minimum((1.2-t), 1), f, .04, -.3)
    elif tipo == 'motor':
        t = X(1.3); fr = 38 + 18*np.minimum(t/.4, 1); x = np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR)) * np.minimum(t/.15, 1) * np.exp(-np.maximum(t-.6, 0)*3)
        put(lp(x, .05), f, .35, -.4)
    elif tipo == 'destellos':
        for j, ff in enumerate(range(f, 11*T, 4)): put(pulsado(NOTAS['Mi4'] if j % 2 else NOTAS['Re4'], .12), ff, .07, .5 if j % 2 else -.5)
    elif tipo == 'zumbido':
        t = X(1.0); x = (np.sin(2*np.pi*100*t) + .5*np.sin(2*np.pi*200*t) + .3*np.sin(2*np.pi*300*t)); x[int(.08*SR):int(.16*SR)] = 0; x[int(.2*SR):int(.24*SR)] = 0
        put(x * np.minimum(1.0 - t, 1), f, .05, .4)
    elif tipo == 'clic':
        put(lp(ruido(.012), .7), f, .4, rng.uniform(-.6, .6)); put(pulsado(NOTAS[arpegio[k % 16]], .6), f, .16, rng.uniform(-.4, .4)); k += 1
    elif tipo == 'roce':
        d = 1.0; t = X(d); x = lp(ruido(d), .15) * np.sin(np.pi*t/d) ; put(x, f, .12); put(metal(1840, .5), f + 8, .1)
    elif tipo == 'impacto':
        t = X(3.0); fr = 34 + 60*np.exp(-t*12); x = np.sin(2*np.pi*np.cumsum(fr)/SR) * np.exp(-t*1.3)
        put(x, f, .95); put(lp(ruido(2.5), .08) * np.exp(-X(2.5)*2), f, .5); put(metal(2310, .9), f, .12)
    elif tipo == 'acorde':
        d = (TOTAL - f) / FPS + .8
        put(pad((NOTAS['Do3'], NOTAS['Sol3'], NOTAS['Mi4'], NOTAS['La4']), d, .07), f)
        for j, n in enumerate(('La3', 'Do4', 'Mi4', 'La4')): put(pulsado(NOTAS[n], 1.2), f + j*8, .12, (-.3, .3)[j % 2])
# Silencio: solo el aire de la sala, muy bajo
SIN or put(lp(ruido((SILENCIO[1] - SILENCIO[0]) / FPS), .02), SILENCIO[0], .03)
# Reverberación sencilla (ecos cruzados) y salida
for y, o, dly, g in ((L, R, .043, .28), (R, L, .061, .26), (L, L, .113, .18), (R, R, .127, .17)):
    d = int(dly*SR); o[d:] += y[:-d] * g
m = max(np.abs(L).max(), np.abs(R).max()); L /= m/0.89; R /= m/0.89
out = np.stack([L, R], 1)[:s(TOTAL) + SR//2]
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', out.shape[0] / SR, 's')
