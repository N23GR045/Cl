# Cama y efectos del animatic S13 (sintetizados, sin material ajeno). Uso: python3 s13_sonido.py salida.wav
import numpy as np, wave, sys
SR = 48000; D = 8.0; t = np.arange(int(SR*D))/SR; rng = np.random.default_rng(13)
def env(t0, dec): e = np.where(t >= t0, np.exp(-(t-t0)/dec), 0); return e
cama = 0.02*np.convolve(rng.standard_normal(len(t)), np.ones(200)/200, 'same') + 0.012*np.sin(2*np.pi*55*t)   # zumbido del taller
tic = 0.5*env(2.42, 0.03)*np.sin(2*np.pi*1150*t) + 0.25*env(2.42, 0.008)*rng.standard_normal(len(t))           # gota en acero, antes del corte
impacto = 0.35*env(2.67, 0.05)*np.sin(2*np.pi*900*t)
crack = np.zeros_like(t)                                                                                    # el frente cruje: cada vez más denso
for k in range(70):
    u = (k/70)**0.5; t0 = 2.67 + u*2.25
    crack += 0.18*env(t0, 0.004)*rng.standard_normal(len(t))*(0.4+0.6*u)
ting = env(6.67, 0.9)*(0.32*np.sin(2*np.pi*2900*t)+0.18*np.sin(2*np.pi*4130*t)+0.08*np.sin(2*np.pi*6870*t))  # segunda gota: suena a vidrio
silencio = np.where((t > 4.92) & (t < 5.5), 0.35, 1.0)                                                      # 0,6 s de vacío antes del P3
mix = (cama*silencio + tic + impacto + crack + ting); mix /= np.max(np.abs(mix))*1.15
x = (mix*32767).astype(np.int16); w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
