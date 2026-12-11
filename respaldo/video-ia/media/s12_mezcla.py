# Laboratorio de Vídeo IA · Sesión 12 — diseño de sonido sintetizado (todo original, sin muestras ni voces reales)
# Genera las pistas (stems) del animatic v2 y tres mezclas:
#   A · «clips pegados»: cada plano trae su propio audio nativo, 2 fotogramas de silencio en cada corte
#   B · cama continua + J-cut/L-cut: ambiente seguido, la frase entra 0,5 s antes de ver a B
#   C · B + música en la rejilla de 64 BPM, con ducking bajo las voces
# Uso: python3 s12_mezcla.py <carpeta_salida>   (lee s12_montaje.json de esa carpeta)
import json, os, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
M = json.load(open(os.path.join(OUT, 's12_montaje.json')))
SR = 48000; DUR = M['duracion_s']; T = M['tiempo_s']; N = int(DUR * SR)
CORTES = [(c[0], c[1], c[2]) for c in M['cortes']]; TOCA = M['toca_acero_s']; OFF = M['offset_frase']
rng = np.random.default_rng(12)
t_all = np.arange(N) / SR

def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def db(g): return 10 ** (g / 20)
def put(buf, t0, x, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i < N and j > i: buf[i:j] += x[:j - i] * g
def env(n, a=0.005, r=0.05):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

# ---------- ambiente: lluvia en el cristal + tono de sala (fluorescente a 100 Hz) ----------
def lluvia(n, brillo=3500, g=1.0):
    w = rng.standard_normal(n)
    cuerpo = bp(w, 300, brillo, 2) * 0.35
    mod = 1 + 0.25 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR + 1.3)
    gotas = np.zeros(n); idx = rng.integers(0, n, int(28 * n / SR))
    gotas[idx] = rng.uniform(0.2, 1, len(idx)) * rng.choice([-1, 1], len(idx))
    gotas = bp(gotas, 2500, 9000, 2) * 0.9
    return (cuerpo * mod + gotas) * g
def sala(n, hum=1.0):
    tt = np.arange(n) / SR
    marron = lp(np.cumsum(rng.standard_normal(n)) * 0.002, 180)
    marron -= lp(marron, 8)
    zumbido = sum(np.sin(2 * np.pi * 100 * k * tt) / k ** 1.5 for k in (1, 2, 3, 4)) * 0.012 * hum
    return marron * 0.6 + zumbido
amb_cont = lluvia(N, g=db(-20)) + sala(N) * db(-6)

amb_clips = np.zeros(N)
PERFIL = {'P1': (4200, -17, 0.6), 'P2': (1600, -27, 2.2), 'P3': (6000, -22, 0.2), 'P4': (2400, -33, 1.4)}
HUECO = 2 / 24
for pid, a, b in CORTES:
    i, j = int(a * SR), int(b * SR)
    br, g, hum = PERFIL[pid]
    seg = lluvia(j - i, br, db(g)) + sala(j - i, hum) * db(-6)
    seg *= env(j - i, 0.004, 0.004)
    if a > 0: seg[:int(HUECO * SR)] = 0             # el clip arranca con 2 fotogramas mudos
    amb_clips[i:j] = seg

# ---------- gotera: cae en cada tiempo (64 BPM); afinada en La 5 (quinta de Re) ----------
def plink(f_fin=880.0):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = f_fin + (1500 - f_fin) * np.exp(-tt / 0.012)
    tono = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.07)
    cubo = np.sin(2 * np.pi * 420 * tt) * np.exp(-tt / 0.18) * 0.25
    golpe = lp(rng.standard_normal(n), 900) * np.exp(-tt / 0.01) * 0.5
    return (tono + cubo + golpe) * env(n, 0.001, 0.05)
gotera_cont = np.zeros(N); gotera_clip = np.zeros(N)
for k in range(16):
    t0 = k * T
    put(gotera_cont, t0, plink(), db(-19))
    if t0 < CORTES[0][2] - 0.1: put(gotera_clip, t0, plink(), db(-15))   # solo el clip del general la traía

# ---------- foley ----------
def vidrio_acero():
    n = int(1.2 * SR); tt = np.arange(n) / SR
    parc = [(1870, 0.30, 1.0), (2950, 0.22, 0.7), (4410, 0.16, 0.5), (6230, 0.10, 0.35), (760, 0.9, 0.25)]
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, d, a in parc)
    x += hp(rng.standard_normal(n), 3000) * np.exp(-tt / 0.004) * 0.8
    return x * env(n, 0.0005, 0.2)
def roce(d=0.5, lo=1800, hi=4500):
    n = int(d * SR); return bp(rng.standard_normal(n), lo, hi) * np.hanning(n)
def paso():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    return lp(rng.standard_normal(n), 220) * np.exp(-tt / 0.05) * 3 + bp(rng.standard_normal(n), 900, 3000) * np.exp(-tt / 0.09) * 0.25
def rele():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 930 * tt) * np.exp(-tt / 0.025) + lp(rng.standard_normal(n), 2000) * np.exp(-tt / 0.008) * 0.6
foley = np.zeros(N)
put(foley, 4.4, roce(0.6), db(-26)); put(foley, 4.43, vidrio_acero()[:int(0.1 * SR)], db(-30))
put(foley, 9.2, paso(), db(-14)); put(foley, 10.1, paso(), db(-15))
put(foley, TOCA, vidrio_acero(), db(-13))
put(foley, 12.4, roce(0.9, 600, 2200), db(-28)); put(foley, 13.3, rele(), db(-16))

# ---------- voz guía sintética (no es una voz: un zumbido con formantes por vocal) ----------
FORM = {'a': (800, 1200), 'e': (450, 1900), 'i': (300, 2300), 'o': (500, 900), 'u': (350, 800)}
def silaba(vocal, d, f0, ton=False, cons=None):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (1.12 if ton else 1.0) * (1 - 0.08 * tt / max(d, 0.01))
    fase = np.cumsum(f) / SR
    glot = 2 * (fase % 1) - 1
    f1, f2 = FORM[vocal]
    x = bp(glot, f1 * 0.8, f1 * 1.25) * 1.0 + bp(glot, f2 * 0.85, f2 * 1.15) * 0.6
    x *= env(n, 0.02, 0.05) * (1.25 if ton else 1.0)
    if cons in ('s', 't', 'p', 'x'):
        k = int({'s': 0.07, 't': 0.02, 'p': 0.015, 'x': 0.08}[cons] * SR)
        x[:k] = hp(rng.standard_normal(k), 3500 if cons in 's x' else 1500) * 0.25
    return x
def frase(sils, f0):
    buf = np.zeros(N)
    for k, (t0, voc, ton, cons) in enumerate(sils):
        d = (sils[k + 1][0] - t0) if k + 1 < len(sils) and sils[k + 1][0] - t0 < 0.4 else 0.32
        put(buf, t0, silaba(voc, d, f0, ton, cons))
    return buf
SB = [(1.50, 'e', False, None), (1.72, 'a', True, 't'), (1.98, 'o', False, None), (2.18, 'e', False, None),
      (2.28, 'e', False, 'p'), (2.68, 'a', True, 't'), (2.95, 'o', False, 't')]     # El ta rro‿es pres ta do
voz_B = frase([(t + OFF, v, a, c) for t, v, a, c in SB], 112) * db(-9)
voz_B_cortada = voz_B.copy(); voz_B_cortada[:int((CORTES[2][1] + HUECO) * SR)] = 0  # en A solo existe dentro de P3
SA = [(12.35, 'e', False, 'p'), (12.55, 'a', False, None), (12.72, 'o', True, 'p'), (12.92, 'i', False, 'x'),
      (13.08, 'a', False, None), (13.42, 'e', False, None), (13.62, 'o', False, None)]  # Pues la pró xi ma · lle no
voz_A = lp(frase(SA, 138), 3800) * db(-11)          # en off: algo más apagada

# ---------- música (C): piano sintético a 64 BPM, entra en el corte a P3 y muere con el vidrio ----------
def nota(f, d, vel=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for h in range(1, 9):
        fh = h * f * np.sqrt(1 + 0.0004 * h * h)
        x += np.sin(2 * np.pi * fh * tt) / h ** 1.3 * np.exp(-tt * (0.9 + 0.55 * h))
    return x * env(n, 0.004, 0.25) * vel
def hz(m): return 440 * 2 ** ((m - 69) / 12)
musica = np.zeros(N)
b = lambda k: k * T
for k, notas, d, v in [(8, [50, 57], 2.2, 0.9), (10, [53], 1.6, 0.7), (11, [52], 1.2, 0.6),
                       (12, [50, 57, 62, 66], 2.6, 0.75)]:   # Re–La · Fa · Mi · Re mayor (alivio pequeño)
    for m in notas: put(musica, b(k), nota(hz(m), d, v), db(-19))
corte = int(TOCA * SR); fade = int(0.5 * SR)                 # el vidrio la apaga
musica[corte:corte + fade] *= np.linspace(1, 0, fade); musica[corte + fade:] = 0
duck = np.ones(N)
for a, z in [(OFF + 1.45, OFF + 3.35), (12.3, 14.0)]:
    i, j, r = int(a * SR), int(z * SR), int(0.08 * SR)
    duck[i:j] = db(-9); duck[i - r:i] = np.linspace(1, db(-9), r); duck[j:j + r] = np.linspace(db(-9), 1, r)
musica *= duck

STEMS = {'amb_cont': amb_cont, 'amb_clips': amb_clips, 'gotera_cont': gotera_cont, 'gotera_clip': gotera_clip,
         'foley': foley, 'voz_B': voz_B, 'voz_B_cortada': voz_B_cortada, 'voz_A': voz_A, 'musica': musica}
VERS = {'A': ['amb_clips', 'gotera_clip', 'foley', 'voz_B_cortada', 'voz_A'],
        'B': ['amb_cont', 'gotera_cont', 'foley', 'voz_B', 'voz_A'],
        'C': ['amb_cont', 'gotera_cont', 'foley', 'voz_B', 'voz_A', 'musica']}
mezC = sum(STEMS[s] for s in VERS['C']); G = db(-1) / np.max(np.abs(mezC))   # una ganancia común para todo
os.makedirs(os.path.join(OUT, 'audio'), exist_ok=True)
picos = {}
for nombre, x in STEMS.items():
    y = np.clip(x * G, -1, 1)
    wavfile.write(os.path.join(OUT, 'audio', nombre + '.wav'), SR, (y * 32767).astype(np.int16))
    p = np.abs(y[:len(y) // 300 * 300]).reshape(300, -1).max(1)
    picos[nombre] = [round(float(v), 3) for v in p]
for v, lista in VERS.items():
    y = np.clip(sum(STEMS[s] for s in lista) * G, -1, 1)
    wavfile.write(os.path.join(OUT, 'audio', f'mezcla_{v}.wav'), SR, (y * 32767).astype(np.int16))
json.dump({'picos': picos, 'versiones': VERS, 'sr': SR}, open(os.path.join(OUT, 's12_picos.json'), 'w'))
print('ok', {k: round(float(np.max(np.abs(v * G))), 3) for k, v in STEMS.items()})
