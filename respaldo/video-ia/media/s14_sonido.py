# Sesión 14 · cama de sonido sintetizada (sin material ajeno) · 15 s · 48 kHz estéreo
import numpy as np, wave, sys
SR = 48000; N = SR * 15; t = np.arange(N) / SR; rng = np.random.default_rng(14); m = np.zeros(N)
def put(s, at, g=1.):
    i = int(at * SR); e = min(N, i + len(s)); m[i:e] += g * s[:e - i]
def ping(fs, d, a=.002, n=0.):
    x = np.arange(int(SR * d)) / SR; s = sum(g * np.sin(2 * np.pi * f * x) * np.exp(-x * k) for f, g, k in fs)
    return (s + n * rng.normal(size=len(x)) * np.exp(-x * 400)) * np.minimum(x / a, 1)
tuerca = [(3120, .5, 26), (5210, .34, 34), (7480, .2, 48), (880, .25, 60)]
m += .020 * np.sin(2 * np.pi * 55 * t) + .010 * np.sin(2 * np.pi * 110 * t)               # zumbido del taller
for f, g in ((8, .55), (20, .34), (28, .2)): put(ping(tuerca, .35, n=.5), f / 24, g)           # tres botes
x = np.arange(int(SR * .95)) / SR                                                               # rueda y se para
m_r = rng.normal(size=len(x)); m_r = np.convolve(m_r, np.ones(24) / 24, 'same') * (.6 + .4 * np.sign(np.sin(2 * np.pi * (15 * x - 5 * x ** 2)))) * np.exp(-x * 2.2)
put(m_r, 29 / 24, .32)
put(ping([(1700, .6, 120), (420, .7, 70)], .12, n=1.), 47 / 24, .55)                           # clic 0,04 s antes del corte (J-cut)
def swell(a, b, f0, f1, g):                                                                     # el frente de luz se oye subir
    x = np.arange(int(SR * (b - a))) / SR; u = x / x[-1]; ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u ** 2) / SR
    s = (np.sin(ph) + .5 * np.sin(1.5 * ph) + .25 * np.sin(2 * ph)) * u ** 1.6 * np.minimum((1 - u) * 12, 1); put(s, a, g)
swell(52 / 24, 112 / 24, 110, 220, .16); swell(5.2, 7.3, 146.8, 293.7, .17)
put(ping(tuerca, .9, n=.2), 7.15, .22)                                                          # la luz toca la tuerca
def acorde(at, fs, d, g):
    x = np.arange(int(SR * d)) / SR; s = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x) for f in fs) / len(fs)
    put(s * np.minimum(x / .02, 1) * np.exp(-x * 1.1), at, g)
acorde(8.5, (146.8, 220), 2.5, .22)
acorde(11.0, (293.7,), 1.2, .26); acorde(11.35, (440, 293.7, 146.8), 3.6, .34)                  # firma de 2 notas: re–la
m *= np.minimum(1, (15 - t) / .4); m = np.tanh(m * 1.25); m *= .84 / np.abs(m).max()
d = int(.011 * SR); r = np.concatenate([np.zeros(d), m[:-d]]) * .25 + m * .75
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.stack([m, r], 1) * 32767 * .95).astype('<i2').tobytes())
