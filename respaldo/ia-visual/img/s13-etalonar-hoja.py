# IA Visual · Sesion 13 — etalona los 6 paneles de la S12 antes de cortar la hoja (pendiente: bajar de 7 dE).
# Acerca la media Lab de cada panel a la mediana de la hoja, sin igualarla del todo (un detalle debe seguir siendo un detalle).
import sys, json, numpy as np
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
src, out = sys.argv[1:3]
P = [np.asarray(Image.open(f'{src}/s12-p{i}.jpg').convert('RGB'))/255. for i in range(1, 7)]
L = [rgb2lab(p) for p in P]; m = np.array([l.reshape(-1, 3).mean(0) for l in L]); ref = np.median(m, 0)
disp = lambda m: float(np.sqrt(((m-m.mean(0))**2).sum(1)).mean())
K = np.array([.35, .5, .5]); G = []
for l, mi in zip(L, m):
    d = (ref-mi)*K; w = np.clip(l[..., :1]/25, 0, 1)*np.clip((100-l[..., :1])/20, 0, 1)   # protege negros y blancos
    G.append(np.clip(lab2rgb(l + d*w), 0, 1))
m2 = np.array([rgb2lab(g).reshape(-1, 3).mean(0) for g in G])
r = dict(dE_antes=round(disp(m), 2), dE_despues=round(disp(m2), 2)); print(r); json.dump(r, open(f'{out}/s13-etalonaje.json', 'w'))
h, w = P[0].shape[:2]; S = np.zeros((h*2, w*6, 3))
for i in range(6): S[:h, i*w:(i+1)*w] = P[i]; S[h:, i*w:(i+1)*w] = G[i]
im = Image.fromarray((S*255).astype('uint8')); im.resize((1800, round(1800*im.height/im.width))).save(f'{out}/s13-hoja-etalonada.jpg', quality=85)
