# Mide el «apoyo»: suelo en el contacto, lado de sombra y lado de luz, frente al suelo lejano
import json, numpy as np, sys
from PIL import Image
D = sys.argv[1]; res = {}
def L(a, p): x, y = int(p[0]), int(p[1]); return a[y-2:y+3, x-2:x+3].mean()
for m in ['apoyada', 'hueco', 'flota', 'falsa']:
    a = np.asarray(Image.open(f'{D}/m14-{m}.png').convert('L'), float)
    j = json.load(open(f'{D}/m14-{m}.json')); cx = j['centro'][0]
    fy = j['frente'][1]; bx = j['borde_d'][0]; cy = j['centro'][1]
    lej = np.mean([L(a, p) for p in [(60, 975), (400, 985), (740, 975)]])          # suelo lejano, abajo
    con = np.mean([L(a, (cx + dx, fy + 7)) for dx in range(-120, 121, 20)])          # 7 px bajo el borde frontal
    der = np.mean([L(a, (bx + 30 + 15*i, cy + 10)) for i in range(5)])               # a la derecha (lado de sombra)
    izq = np.mean([L(a, (2*cx - bx - 30 - 15*i, cy + 10)) for i in range(5)])        # simétrico a la izquierda
    res[m] = dict(contacto=round(con/lej, 2), lado_sombra=round(der/lej, 2), lado_luz=round(izq/lej, 2),
                  asimetria=round((izq - der)/lej, 2))
json.dump(res, open(f'{D}/m14-medidas-b.json', 'w'), indent=1); print(json.dumps(res))
