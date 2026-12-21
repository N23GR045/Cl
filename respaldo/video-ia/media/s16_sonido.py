# «Paso de rosca» · canción original, sintetizada desde cero con numpy. Sin muestras ni melodías ajenas.
import numpy as np, wave, sys
from s16_partitura import *
SR = 48000; N = int(SR * FIN / FPS); L = np.zeros(N + SR * 4); R = L.copy(); rng = np.random.default_rng(16)
pistas = {}
def bus(n): return pistas.setdefault(n, [np.zeros(N + SR * 4), np.zeros(N + SR * 4)])
def put(b, s, f, g=1., pan=0.):
    i = int(round(f / FPS * SR)); a = (pan + 1) * np.pi / 4; B = bus(b); B[0][i:i + len(s)] += g * s * np.cos(a) * 1.414; B[1][i:i + len(s)] += g * s * np.sin(a) * 1.414
def X(d): return np.arange(int(SR * d)) / SR
def modal(f, d=.8, n=.4, k=1.):       # tuerca de acero afinada: parciales de barra (1 · 2,76 · 5,40)
    x = X(d); s = np.sin(2*np.pi*f*x)*np.exp(-6*k*x) + .42*np.sin(2*np.pi*2.76*f*x)*np.exp(-13*k*x) + .18*np.sin(2*np.pi*5.4*f*x)*np.exp(-24*k*x)
    return (s + n * rng.normal(size=len(x)) * np.exp(-x * 420)) * np.minimum(x / .0008, 1)
def madera(f=210, d=.16, n=.6):
    x = X(d); return (np.sin(2*np.pi*f*x)*np.exp(-38*x) + .5*np.sin(2*np.pi*2.1*f*x)*np.exp(-60*x) + n*rng.normal(size=len(x))*np.exp(-x*300)) * np.minimum(x/.0006, 1)
def bombo():
    x = X(.4); return np.sin(2*np.pi*(52*x + 5.5*(1 - np.exp(-x*30)))) * np.exp(-x*8.5) + .25*madera(170, .4, .5)
def carraca():
    x = X(.045); w = rng.normal(size=len(x)); return (w - np.convolve(w, np.ones(6)/6, 'same')) * np.exp(-x*110)
m = lambda n: 440 * 2 ** ((n - 69) / 12)
ESC = [62, 65, 67, 69, 72, 74, 77]                        # re menor pentatónica: re fa sol la do re fa
AC = {1:(38,()),2:(38,()),3:(38,()),4:(38,(50,57,65)),5:(38,(50,57,65)),6:(34,(50,58,65)),8:(38,(57,62,65,69)),9:(34,(58,62,65,70)),10:(41,(57,60,65,69)),11:(36,(55,60,64,67))}
PASO = 60 / BPM * 4
def pad(notas, f, d, g, a=.25, r=.5, br=1.):
    x = X(d + r); e = np.minimum(x/a, 1) * np.clip((d + r - x)/r, 0, 1)
    for i, n in enumerate(notas):
        s = sum(np.sin(2*np.pi*m(n)*h*(1+dt)*x + h*i) * br**(h-1) / h**1.6 for h in range(1, 6) for dt in (-.0016, .0016)); put('pad', s*e, f, g/len(notas), (-.5 + i/ max(1,len(notas)-1)))
def bajo(n, f, d, g):
    x = X(d); s = np.sin(2*np.pi*m(n)*x) + .5*np.sin(2*np.pi*m(n)*2*x) + .22*np.sin(2*np.pi*m(n)*3*x); put('bajo', s*np.minimum(x/.008,1)*np.exp(-x*1.6)*np.clip((d-x)/.04,0,1), f, g)
# --- mundo: todo lo que se ve golpear, suena
for i, (f, n, p) in enumerate(zip(LLUVIA, (86, 69, 65, 62), (-.15, .3, -.5, .55))):
    for k, g in zip(BOTE, (1, .5, .28, .16)): put('mundo', modal(m(n), .7, .5), f + k, (.42 if i == 0 else .36)*g, p); put('mundo', madera(180), f + k, .5*g, p)
for f, g in zip(GORDO, (1, .7, .45, .25, .15)): put('mundo', modal(m(86), .7), f, .4*g); (f != GORDO[0]) and put('mundo', madera(190), f, .45*g, .15)
put('mundo', modal(m(50), 1.4, .2, .6), GORDO[0], .35)
for k in range(-3, 0): put('mundo', modal(m(98), .15, .2, 3), FINO[0] + k, .1)
for f, g in zip(FINO, (1, .5, .28, .16)): put('mundo', modal(m(86), .6), f, .38*g); put('mundo', madera(190), f, .5*g)
for i, f in enumerate(DEDO): put('mundo', madera(330 if i else 420, .14, .8), f, .85, -.1)
clic = madera(900, .06, 1.6)
put('mundo', clic, CLIC_ON, .8, -.05); put('mundo', clic, CLIC_OFF, .7, -.3)
for i, f in enumerate(FILA): put('mundo', modal(m(ESC[i]), 1.5, .5, .55), f, .42, -.6 + .2*i); put('mundo', madera(150), f, .3, -.6 + .2*i)
put('mundo', modal(m(86), .5, .1), c(6, 4), .16)
put('mundo', modal(m(74), 2.2, 0, .5), HALLAZGO, .26, .2)
put('mundo', modal(m(86), 1.6, .6, .5), ENTRA, .5); put('mundo', modal(m(38), 2, .3, .4), ENTRA, .35)
put('mundo', modal(m(86), 2.4, .5, .35), TOPE, .42); put('mundo', modal(m(62), 2.6, .3, .35), TOPE, .4); put('mundo', madera(110, .3), TOPE, .6)
# --- grupo
pad((38, 45), 0, c(3,1)/FPS, .10, .02, .8, .4)
def corona(f, d, g0, g1, f0, f1):                         # el candil sube: zumbido que crece
    x = X(d); u = x/d; ph = 2*np.pi*np.cumsum(f0 + (f1-f0)*u**1.5)/SR; put('pad', (np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*(g0+(g1-g0)*u)*np.minimum(np.minimum(x/.03,1),(1-u)*14), f, 1)
corona(CLIC_ON, 2.5, .01, .10, m(38), m(50))
for co, (b, ac) in AC.items():
    if ac: pad(ac, c(co), PASO, .19 if co < 8 else .42, .3 if co < 8 else .04, .35, .7 if co < 8 else .95)
    if co in (5, 6):
        for t in (1, 3): bajo(b, c(co, t), 1.2, .21); put('ritmo', bombo(), c(co, t), .36)
        for t in (2, 4): put('ritmo', madera(330, .14, .9), c(co, t), .32, .1)
    if co >= 8:
        for t in (1, 1.75, 2.5, 3, 3.75, 4.5): bajo(b + (12 if t in (1.75, 3.75) else 0), c(co, t), .42, .34)
        for t in (1, 2.5, 3): put('ritmo', bombo(), c(co, t), .75)
        for t in (2, 4): put('ritmo', madera(300, .2, 1.3), c(co, t), .7, .1); put('ritmo', modal(m(74), .25, .8, 3), c(co, t), .12)
        for s in range(16): put('ritmo', carraca(), c(co) + s*4, (.34, .16, .24, .16)[s % 4], .35 if s % 2 else -.35)      # la rosca al girar
for co, t, k in MELO: put('melo', modal(m(ESC[k] + 12), 1.1, .25, .6), c(co, t), .36, -.6 + .2*k); put('melo', modal(m(ESC[k]), 1.2, .1, .5), c(co, t), .26, -.6 + .2*k)
pad((50, 57, 62, 66), c(12), 1.6, .46, .01, 1., .9); bajo(38, c(12), 2.4, .42); put('ritmo', bombo(), c(12), .8)   # acaba en mayor: fa sostenido
# sala corta
def sala(s, g):
    x = X(.9); ir = rng.normal(size=len(x)) * np.exp(-x*6.5); ir[:int(.012*SR)] = 0; ir /= np.sqrt((ir**2).sum()); n = len(s) + len(ir); n = 1 << (n-1).bit_length()
    return np.fft.irfft(np.fft.rfft(s, n)*np.fft.rfft(ir, n), n)[:len(s)] * g
ENV = {'mundo': .22, 'melo': .28, 'pad': .12, 'ritmo': .10, 'bajo': 0}
# compresión lateral: el bombo abre hueco en bajo y colchón
duck = np.ones(N + SR*4)
for co in range(8, 12):
    for t in (1, 2.5, 3):
        i = int(c(co, t)/FPS*SR); x = X(.22); duck[i:i+len(x)] = np.minimum(duck[i:i+len(x)], .45 + .55*(x/.22)**1.2)
mix = np.zeros((N, 2))
for n, B in pistas.items():
    if n in ('pad', 'bajo'): B[0] *= duck; B[1] *= duck
    for j in (0, 1): mix[:, j] += (B[j] + (sala(B[j], ENV[n]) if ENV[n] else 0))[:N]
fade = np.ones(N); k = int(.12*SR); fade[-k:] = np.linspace(1, 0, k); mix = np.tanh(mix * 1.15) * fade[:, None]; mix *= .82 / np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes()); print('dur', N/SR)
