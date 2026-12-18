# Sesión 15 · sonido en bucle de 7 s, sintetizado · todo se escribe en un búfer circular: las colas del final entran en el principio
import numpy as np, wave, sys
SR = 48000; N = SR * 7; t = np.arange(N) / SR; rng = np.random.default_rng(15); L = np.zeros(N); R = np.zeros(N)
def put(s, at, g=1., pan=0.):
    i = (int(round(at * SR)) + np.arange(len(s))) % N; a = (pan + 1) * np.pi / 4
    np.add.at(L, i, g * s * np.cos(a) * 1.414); np.add.at(R, i, g * s * np.sin(a) * 1.414)
def ping(fs, d, a=.0015, n=0.):
    x = np.arange(int(SR * d)) / SR; s = sum(g * np.sin(2 * np.pi * f * x) * np.exp(-x * k) for f, g, k in fs)
    return (s + n * rng.normal(size=len(x)) * np.exp(-x * 400)) * np.minimum(x / a, 1)
tuerca = [(3120, .5, 22), (5210, .34, 30), (7480, .2, 44)]; roble = [(210, .9, 45), (430, .4, 60)]
for f, g in ((55, .018), (110, .009)):                       # zumbido: ciclos enteros en 7 s, sin salto en la costura
    L += g * np.sin(2 * np.pi * f * t); R += g * np.sin(2 * np.pi * f * t)
F = 1 / 24
for f, g, p in ((2, 1.0, .25), (12, .5, .15), (18, .28, .05), (22, .16, 0)):   # cuatro botes, el primero a 0,08 s
    put(ping(tuerca, .4, n=.5), f * F, .62 * g, p); put(ping(roble, .18), f * F, .7 * g, p)
x = np.arange(int(SR * .75)) / SR; rod = np.convolve(rng.normal(size=len(x)), np.ones(20) / 20, 'same') * (.6 + .4 * np.sign(np.sin(2 * np.pi * (17 * x - 8 * x ** 2)))) * np.exp(-x * 3)
for k in range(3): put(rod[k * len(x) // 3:(k + 1) * len(x) // 3], 23 * F + k * .25, .35, -.2 - .3 * k)     # rueda hacia la izquierda
clic = ping([(1700, .6, 120), (420, .7, 70)], .12, n=1.)
put(clic, 35 * F, .6); put(clic * .9, 148 * F, .5)            # encender (1 fotograma antes del corte) y apagar
def swell(a, b, f0, f1, g):
    x = np.arange(int(SR * (b - a))) / SR; u = x / x[-1]; ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u ** 2) / SR
    put((np.sin(ph) + .5 * np.sin(1.5 * ph) + .25 * np.sin(2 * ph)) * u ** 1.4 * np.minimum((1 - u) * 10, 1), a, g)
swell(37 * F, 66 * F, 110, 220, .17); swell(75 * F, 99 * F, 146.8, 293.7, .18)
put(ping(tuerca, .9, n=.2), 98 * F, .2, -.4)                  # la luz toca la tuerca, a la izquierda
def nota(at, fs, g):
    x = np.arange(int(SR * 1.3)) / SR; put(sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x) for f in fs) / len(fs) * np.minimum(x / .015, 1) * np.exp(-x * 3), at, g)
nota(108 * F + .04, (293.7, 220), .3); nota(132 * F + .04, (440, 293.7), .26)
m = np.tanh(np.stack([L, R], 1) * 3.2); m *= .66 / np.abs(m).max()
print('salto en la costura:', round(float(np.abs(m[0] - m[-1]).max()), 4), '· salto medio entre muestras:', round(float(np.abs(np.diff(m, axis=0)).mean()), 4))
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes())
