# Pista guía de «Cuatro humos»: cama de motor al ralentí, soplos de escape, caída de Tuerca,
# campanitas de veredicto, silencio con nombre y golpe final. Todo sintetizado (sin licencias).
# La voz no entra aquí: está alojada en vidIQ y no se puede descargar desde este entorno.
# Uso: python3 s18_sonido.py SALIDA.wav
import sys, os, numpy as np, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s18_partitura import *
SR = 48000; N = int(TOTAL / FPS * SR); rng = np.random.default_rng(18)
mix = np.zeros((N, 2))
def t2s(f): return int(f / FPS * SR)
def pon(sig, f, pan=0., g=1.):
    i = t2s(f); j = min(N, i + len(sig)); s = sig[:j - i] * g
    mix[i:j, 0] += s * np.sqrt((1 - pan) / 2) * 1.41; mix[i:j, 1] += s * np.sqrt((1 + pan) / 2) * 1.41
def env(n, a=.005, d=.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def ruido_filtrado(n, corte):
    from scipy.signal import lfilter
    x = rng.standard_normal(n); k = np.exp(-2 * np.pi * corte / SR)
    y = lfilter([1 - k], [1, -k], lfilter([1 - k], [1, -k], x))
    return y / (np.abs(y).max() + 1e-9)

# 1) Cama: ralentí de 4 cilindros (~13 Hz de explosiones -> 26 Hz de pulso) con armónicos y ruido grave.
#    Entra en P2 y se corta en seco en P7 (silencio con nombre); vuelve suave en P8.
t = np.arange(N) / SR
puls = 26 + .6 * np.sin(2 * np.pi * .3 * t)
fase = 2 * np.pi * np.cumsum(puls) / SR
motor = .5 * np.sin(fase) + .3 * np.sin(2 * fase + .4) + .15 * np.sin(3 * fase + 1.)
motor *= .6 + .4 * (np.sin(fase) > .3)
grave = ruido_filtrado(N, 180) * .35
cama = (motor + grave) * .16
curva = np.zeros(N)
a, b, c, d = t2s(32), t2s(34 * T), t2s(36 * T), t2s(TOTAL)
curva[a:b] = 1; curva[a:a + 2400] = np.linspace(0, 1, 2400)
curva[c:d] = .45; curva[c:c + SR // 2] = np.linspace(0, .45, SR // 2)
curva[d - SR:d] *= np.linspace(1, 0, SR)
curva[:a] = .55          # el gancho ya suena a motor: el sonido empieza en el fotograma 0
mix[:, 0] += cama * curva; mix[:, 1] += cama * curva

# 2) Soplos de escape: ráfagas de ruido, más graves y largas en el espeso, ásperas en el negro.
carac = {'fino': (2600, .05, .25), 'espeso': (900, .16, .5), 'azul': (1600, .09, .4), 'negro': (700, .08, .6)}
soplo_base = {k: ruido_filtrado(int(.35 * SR), v[0]) for k, v in carac.items()}
for i0, i1, tipo in HUMO:
    _, _, _, _, cada = TIPOS[tipo]; fc, dec, g = carac[tipo]
    for f in range(i0, min(i1, 34 * T), cada * 2):
        s = soplo_base[tipo] * env(len(soplo_base[tipo]), .01, dec)
        pon(s, f + 1, pan=-.35, g=g * rng.uniform(.7, 1.))   # el escape está a la izquierda en todos los planos

# 3) Caída de Tuerca: golpe metálico corto al tocar suelo (f41) y rebote (f57), 1–2 fotogramas tras el contacto.
def tin(f0, dur, frs, g):
    n = int(dur * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * fr * tt) * np.exp(-tt * (6 + i * 4)) for i, fr in enumerate(frs)) * g
golpe = tin(0, .5, [420, 1130, 2210], .5) + ruido_filtrado(int(.5 * SR), 3000) * env(int(.5 * SR), .001, .02) * .6
pon(golpe, 42, pan=.15, g=.8); pon(golpe * .45, 58, pan=.15)

# 4) Campanitas de veredicto, al aparecer la pastilla: verde suave, ámbar doble, rojo grave y doble.
ding = {'verde': tin(0, .9, [988, 1976], .32), 'ambar': tin(0, .7, [784, 1568], .3), 'rojo': tin(0, .9, [330, 660, 990], .45)}
for f, k in [(104, 'verde'), (218, 'rojo'), (226, 'rojo'), (330, 'ambar'), (336, 'ambar'), (442, 'ambar'), (448, 'ambar')]:
    pon(ding[k], f, pan=.3)

# 5) Tos de Tuerca en el humo espeso (ojos cerrados): tres golpecitos de ruido medio.
for f in (236, 262, 290):
    pon(ruido_filtrado(int(.12 * SR), 1400) * env(int(.12 * SR), .004, .04), f, pan=.1, g=.35)

# 6) P7: silencio con nombre (todo fuera, 1,33 s). P8: golpe grave 2 fotogramas tras el corte + acorde cálido.
n = int(1.6 * SR); tt = np.arange(n) / SR
boom = np.sin(2 * np.pi * (52 * np.exp(-tt * 1.2)) * tt) * np.exp(-tt * 2.2) * .9
pon(boom, 36 * T + 2)
n = int(3.3 * SR); tt = np.arange(n) / SR
acorde = sum(np.sin(2 * np.pi * fr * tt) for fr in (220, 277.2, 329.6, 440)) * np.minimum(1, tt / .4) * np.exp(-tt * .5) * .08
pon(acorde, 36 * T + 4)

i, j = t2s(34 * T), t2s(36 * T); mix[i:j] = 0
mix /= np.abs(mix).max() / .9
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('ok', N / SR, 's')
