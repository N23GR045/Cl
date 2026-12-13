# Mide cómo lee el cromo cada luz: filas a través del pistón (zona negra de reflejo del estudio)
import json, numpy as np, sys
from PIL import Image
D = sys.argv[1]; res = {}
for m in ['caja', 'tiras', 'degradado']:
    a = np.asarray(Image.open(f'{D}/m14-{m}.png').convert('L'), float) / 255
    j = json.load(open(f'{D}/m14-{m}.json')); x0, x1 = int(j['fila_izq'][0]) + 6, int(j['fila_der'][0]) - 6
    r = {}
    for nombre, y in (('arriba', 330), ('abajo', 470)):
        f = a[y-2:y+3, x0:x1].mean(0)
        seg = np.diff((f > 0.6).astype(int)); r[nombre] = dict(
            quemado=round(100 * (f > 0.95).mean(), 1), brillo=round(100 * (f > 0.6).mean(), 1),
            lineas=int((seg == 1).sum()), contraste=round(float(np.percentile(f, 97) - np.percentile(f, 3)), 2),
            pico=round(float(f.max()), 2))
    r['caida'] = round(r['arriba']['pico'] / max(r['abajo']['pico'], 1e-3), 2)
    res[m] = r
json.dump(res, open(f'{D}/m14-medidas-a.json', 'w'), indent=1); print(json.dumps(res, indent=1))
