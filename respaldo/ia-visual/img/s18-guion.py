# IA Visual · Sesión 18 — Diálogo, audio y labios.
# Guion fonético de la frase de Vera y voz sintética de laboratorio (sin voces reales ni clonadas).
# Uso: python3 s18-guion.py OUTDIR MODO   (MODO: bien | rapido)
#  - escribe OUTDIR/s18-guion-MODO.json (fonemas con tiempos y apertura de boca)
#  - escribe OUTDIR/s18-voz-MODO.wav    (voz de formantes, 48 kHz, mono)
import json, sys, os, numpy as np
from scipy.signal import lfilter

OUT, MODO = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SR = 48000
FRASE = "No me mires así. Ya te lo dije."
# Sílabas que suenan (con sinalefa donde la hay): 6 + 5 = 11
SILABAS = [["n", "o"], ["m", "e"], ["m", "i"], ["r", "e", "s"], ["a"], ["s", "i"], "|",
           ["y", "a"], ["t", "e"], ["l", "o"], ["d", "i"], ["x", "e"]]
SIL_S = {"bien": 4.5, "rapido": 7.0}[MODO]          # sílabas por segundo
INICIO = 0.70                                      # primero el gesto (parpadeo), luego la frase
PAUSA = {"bien": 0.45, "rapido": 0.20}[MODO]

# Apertura de boca (0 cerrada .. 1 abierta) y anchura (1 normal, <1 redondeada)
VOC = {"a": (1.0, 1.0), "e": (.62, 1.08), "i": (.34, 1.15), "o": (.72, .72), "u": (.32, .62)}
CON = {"m": (0.0, .95), "b": (0.0, .95), "p": (0.0, .95), "n": (.18, 1.0), "r": (.28, 1.0),
       "s": (.16, 1.08), "y": (.26, 1.06), "t": (.14, 1.0), "l": (.24, 1.0), "d": (.16, 1.0),
       "x": (.30, 1.0)}
FORM = {"a": (750, 1250, 2600), "e": (470, 1900, 2600), "i": (300, 2250, 3000),
        "o": (480, 880, 2500), "u": (320, 760, 2400)}

fon, t = [], INICIO
dur = 1.0 / SIL_S
for s in SILABAS:
    if s == "|":
        t += PAUSA; continue
    ncon = len([p for p in s if p not in VOC])
    # la consonante ocupa el 30 % de la sílaba; la vocal, el resto
    tc = dur * 0.30 / max(ncon, 1) if ncon else 0
    tv = dur - tc * ncon
    for p in s:
        d = tv if p in VOC else tc
        ap, an = VOC.get(p) or CON[p]
        fon.append({"f": p, "t0": round(t, 4), "t1": round(t + d, 4), "abre": ap, "ancho": an})
        t += d
FIN = t
json.dump({"frase": FRASE, "silabas": 11, "sil_s": SIL_S, "inicio": INICIO, "fin": round(FIN, 3),
           "fonemas": fon}, open(f"{OUT}/s18-guion-{MODO}.json", "w"), indent=1, ensure_ascii=False)

# ---- Voz de formantes ----
TOT = 4.5
n = int(TOT * SR); tt = np.arange(n) / SR
# Entonación: declarativa, cae al final de cada frase
f0 = np.full(n, 205.0)
for p in fon:
    pass
s1_end = [p for p in fon if p["f"] == "i"][1]["t1"]  # "así"
f0 = 215 - 25 * np.clip((tt - INICIO) / (s1_end - INICIO), 0, 1)
seg2 = tt > s1_end
f0[seg2] = 210 - 40 * np.clip((tt[seg2] - s1_end - PAUSA) / (FIN - s1_end - PAUSA), 0, 1)
f0 *= 1 + 0.01 * np.sin(2 * np.pi * 5.5 * tt)
ph = np.cumsum(f0 / SR)
glot = (ph % 1.0) * 2 - 1
glot = lfilter([1], [1, -0.97], np.diff(glot, prepend=0))   # pulso glotal suavizado
glot /= np.max(np.abs(glot)) + 1e-9
rng = np.random.default_rng(18)
ruido = rng.standard_normal(n)

def reson(x, f, bw):
    r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * f / SR
    return lfilter([1 - r], [1, -2 * r * np.cos(th), r * r], x)

def ventana(t0, t1, sube=0.012):
    w = np.clip((tt - t0) / sube, 0, 1) * np.clip((t1 - tt) / sube, 0, 1)
    return w

voz = np.zeros(n)
for p in fon:
    f, t0, t1 = p["f"], p["t0"], p["t1"]
    w = ventana(t0, t1 + 0.015)
    i0, i1 = max(int(t0 * SR) - 2000, 0), min(int(t1 * SR) + 2000, n)
    sl = slice(i0, i1)
    if f in VOC:
        F1, F2, F3 = FORM[f]
        g = glot[sl]
        y = reson(g, F1, 90) * 1.0 + reson(g, F2, 120) * .55 + reson(g, F3, 180) * .25
        voz[sl] += y * w[sl] * 1.0
    elif f in "mnb":
        voz[sl] += reson(glot[sl], 260, 80) * w[sl] * .45          # murmullo nasal, labios cerrados
    elif f in "lyr":
        y = reson(glot[sl], 380, 90) + reson(glot[sl], 1700 if f != "y" else 2100, 160) * .4
        voz[sl] += y * w[sl] * (.35 if f == "r" else .5)
    elif f == "s":
        voz[sl] += reson(ruido[sl], 6000, 2500) * w[sl] * .22
    elif f == "x":
        voz[sl] += reson(ruido[sl], 1500, 900) * w[sl] * .25
    elif f in "td":
        b = ventana(t1 - 0.018, t1 + 0.004, 0.003)
        voz[sl] += reson(ruido[sl], 3800, 2000) * b[sl] * (.45 if f == "t" else .25)
voz /= np.max(np.abs(voz)) + 1e-9
voz *= 10 ** (-3 / 20)
# Cama de sala muy baja (una sola para toda la escena)
cama = lfilter([1], [1, -0.995], rng.standard_normal(n)); cama /= np.max(np.abs(cama))
voz = voz + cama * 10 ** (-38 / 20)
import wave
pcm = (np.clip(voz, -1, 1) * 32767).astype(np.int16)
with wave.open(f"{OUT}/s18-voz-{MODO}.wav", "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
print("OK", MODO, "fin", round(FIN, 2), "s;", len(fon), "fonemas")
