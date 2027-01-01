# Sesión 21 · ¿Cuánto se parece el arreglo al original? PSNR (dB) por tramo con fallo:
# el limpio contra el sucio y contra el arreglado. Más alto = más parecido; >35 dB no se distingue a simple vista.
# Uso: python3 s21_comparar.py CARPETA_BANCO ARREGLADO_frames
import sys, json, numpy as np, cv2
B, A = sys.argv[1:3]; V = json.load(open(f'{B}/verdad.json'))
rd = lambda d, i: cv2.imread(f'{d}/f{i:04d}.jpg').astype(np.float32)
def psnr(x, y): m = ((x - y) ** 2).mean(); return 99.0 if m == 0 else 10 * np.log10(255 ** 2 / m)
res = {}
for k, (a, b) in V.items():
    if k == 'audio_s': continue
    r = [i for i in range(a, b + 1) if np.abs(rd(f'{B}/limpio', i) - rd(f'{B}/sucio', i)).mean() > 0.5]   # solo las tocadas
    res[k] = {'tramo': [a, b], 'sucio_db': round(float(np.mean([psnr(rd(f'{B}/limpio', i), rd(f'{B}/sucio', i)) for i in r])), 1),
              'arreglado_db': round(float(np.mean([psnr(rd(f'{B}/limpio', i), rd(A, i)) for i in r])), 1)}
    print(k, res[k])
json.dump(res, open(f'{B}/psnr.json', 'w'))
