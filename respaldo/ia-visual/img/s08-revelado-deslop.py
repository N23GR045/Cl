# Revelado de-slop (sesión 8): balance neutro parcial, menos saturación en naranjas,
# menos claridad (contraste local), negros algo levantados y grano fino. Uso: python3 s08-revelado-deslop.py entrada.jpg salida.jpg
import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
im = cv2.imread(src).astype(np.float32) / 255
# 1) balance de blancos: 35 % hacia mundo gris
m = im.reshape(-1, 3).mean(0); g = m.mean()
im = np.clip(im * (1 + 0.35 * (g / m - 1)), 0, 1)
# 2) bajar saturación (más en naranjas/rojos, tono 0-25 en OpenCV)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
hue = hsv[..., 0]  # 0-360
naranja = ((hue < 45) | (hue > 340)).astype(np.float32)
naranja = cv2.GaussianBlur(naranja, (0, 0), 3)
hsv[..., 1] *= (0.90 - 0.14 * naranja)
im = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
# 3) quitar «claridad»: mezclar con versión suavizada solo en detalle medio
blur = cv2.GaussianBlur(im, (0, 0), 6)
im = im - 0.35 * (im - blur) * 0.6
# 4) curva plana: negros levantados, luces contenidas
im = 0.02 + im * 0.95
# 5) grano de luminancia fino
rng = np.random.default_rng(8)
n = rng.normal(0, 0.018, im.shape[:2]).astype(np.float32)
n = cv2.GaussianBlur(n, (0, 0), 0.6)[..., None]
im = np.clip(im + n, 0, 1)
cv2.imwrite(dst, (im * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
