# Mide las piezas del bloque 1 (24-12). Uso: python3 m15-medir.py ../img/m15
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]
def img(n): return np.asarray(Image.open(os.path.join(D, f'm15-{n}.png')).convert('RGB')).astype(float) / 255
def lum(a): return 0.2126*a[..., 0] + 0.7152*a[..., 1] + 0.0722*a[..., 2]
J = json.load(open(os.path.join(D, 'm15-dof.json'))); W, H = J['W'], J['H']
f, N, s = 0.050, 1.8, 1.0
def coc_px(d): return f*f/(N*(s-f)) * abs(d-s)/d / 0.036 * W

FONDO = lum(img('dofsin'))
def diametros(a, pts, r=46):
    L = np.clip(lum(a) - FONDO, 0, None); res = []
    for p in pts:
        x, y = int(round(p['x'])), int(round(p['y']))
        if not (r < x < W-r and r < y < H-r): continue
        vec = min(math.hypot(p['x']-q['x'], p['y']-q['y']) for q in pts if q is not p)
        if vec < 1.5*(coc_px(p['z']) + 6): continue   # solo discos aislados
        w = L[y-r:y+r, x-r:x+r]; base = 0.0; pk = w.max()
        m = w > base + 0.5*(pk-base)
        # quedarse con la mancha conectada que contiene el centro (sin vecinas)
        from scipy import ndimage
        lab, _ = ndimage.label(m); c = lab[r, r]
        if c == 0: continue
        bw = (lab == c); ang = []
        yy, xx = np.nonzero(bw); cy, cx = yy.mean(), xx.mean()
        for k in range(72):
            th = k*math.pi/36; rr = 0
            while True:
                px_, py_ = int(round(cx + (rr+0.5)*math.cos(th))), int(round(cy + (rr+0.5)*math.sin(th)))
                if not (0 <= px_ < 2*r and 0 <= py_ < 2*r and bw[py_, px_]): break
                rr += 0.5
            ang.append(rr)
        res.append({'forma': round(max(ang)/max(min(ang), 0.5), 3),'z': round(p['z'], 2), 'teo': round(coc_px(p['z']) + 2*0.018*0.05/p['z']/0.036*W, 1),
                    'med': round(2*math.sqrt((lab == c).sum()/math.pi), 1)})
    return res

real = diametros(img('dof'), J['bombillas'])
# montaje «IA»: fondo desenfocado sin bombillas + discos perfectos, todos del mismo tamaño
base = Image.open(os.path.join(D, 'm15-dofsin.png')).convert('RGB')
dm = float(np.mean([r['med'] for r in real]))
capa = Image.new('RGB', base.size, (0, 0, 0)); dr = ImageDraw.Draw(capa)
for p in J['bombillas']:
    R = dm/2; dr.ellipse([p['x']-R, p['y']-R, p['x']+R, p['y']+R], fill=(255, 170, 90))
capa = capa.filter(ImageFilter.GaussianBlur(1.2))
fake = Image.fromarray(np.clip(np.asarray(base).astype(int) + np.asarray(capa).astype(int)*0.9, 0, 255).astype('uint8'))
fake.save(os.path.join(D, 'm15-ia.png'))
ia = diametros(np.asarray(fake).astype(float)/255, J['bombillas'])

def corr(r):
    a = np.array([x['teo'] for x in r]); b = np.array([x['med'] for x in r]); return float(np.corrcoef(a, b)[0, 1])
def por_z(r):
    g = {}
    for x in r: g.setdefault(x['z'], []).append(x['med'])
    return {k: round(float(np.mean(v)), 1) for k, v in sorted(g.items())}

# pieza B: luz que cae en el muro izquierdo, junto a cada guirnalda frente a entre guirnaldas
C = np.array([0, 0, 1.5]); fw = np.array([0, 6, 0.25]); fw = fw/np.linalg.norm(fw)
rt = np.cross(fw, [0, 0, 1]); rt = rt/np.linalg.norm(rt); up = np.cross(rt, fw)
def proy(v):
    d = np.array(v) - C; z = d @ fw; return (W/2 + (d @ rt)/z*0.050/0.036*W, H/2 - (d @ up)/z*0.050/0.036*W)
def parche(a, v):
    x, y = map(int, proy(v)); return a[y-5:y+6, x-5:x+6].reshape(-1, 3).mean(0)
def muro(n):
    a = img(n); junto = [parche(a, (-2.19, y, 2.05)) for y in (7.0, 10.0, 14.0)]
    entre = [parche(a, (-2.19, y, 2.05)) for y in (8.5, 12.0)]
    bajo = [parche(a, (-2.19, y, 0.6)) for y in (7.0, 10.0, 14.0)]
    J_, E_, B_ = np.array(junto), np.array(entre), np.array(bajo)
    return {'lum_junto': round(float(lum(J_).mean()), 3), 'lum_entre': round(float(lum(E_).mean()), 3),
            'contraste': round(float(lum(J_).mean()/lum(E_).mean()), 2), 'caida': round(float(lum(J_).mean()/lum(B_).mean()), 2),
            'rb_junto': round(float((J_[:, 0]/J_[:, 2]).mean()), 2), 'rb_bajo': round(float((B_[:, 0]/B_[:, 2]).mean()), 2)}
res = {'real': por_z(real), 'ia': por_z(ia), 'teo': {k['z']: k['teo'] for k in real},
       'corr_real': round(corr(real), 3), 'corr_ia': round(corr(ia), 3) if np.std([x['med'] for x in ia]) > 0 else 0.0,
       'cv_real': round(float(np.std([x['med'] for x in real])/np.mean([x['med'] for x in real])), 2),
       'cv_ia': round(float(np.std([x['med'] for x in ia])/np.mean([x['med'] for x in ia])), 2),
       'n': len(real), 'forma_real': round(float(np.median([x['forma'] for x in real])), 3), 'forma_ia': round(float(np.median([x['forma'] for x in ia])), 3), 'muro_real': muro('nitido'), 'muro_ia': muro('pegadas')}
json.dump(res, open(os.path.join(D, 'm15-medidas.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
