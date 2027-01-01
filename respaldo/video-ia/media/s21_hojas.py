# Sesión 21 · Hoja antes/después por fallo (limpio · sucio · arreglado) y vídeo de comparación en tres columnas.
# Uso: python3 s21_hojas.py CARPETA_BANCO ARREGLADO_frames SALIDA_DIR
import sys, os, subprocess, numpy as np, cv2
B, A, O = sys.argv[1:4]
CASOS = [('Parpadeo', 203), ('Congelado', 254), ('Color', 430), ('Negro', 480), ('Inventado', 544)]
def img(d, i, w=240):
    x = cv2.imread(f'{d}/f{i:04d}.jpg'); return cv2.resize(x, (w, int(w * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA)
def rot(x, t, c=(61, 200, 255)):
    x = x.copy(); cv2.rectangle(x, (0, 0), (x.shape[1], 30), (0, 0, 0), -1)
    cv2.putText(x, t, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, c, 1, cv2.LINE_AA); return x
filas = []
for nombre, f in CASOS:
    fila = [rot(img(f'{B}/limpio', f), f'{nombre} {f} - original', (230, 230, 230)),
            rot(img(f'{B}/sucio', f), 'con el fallo', (90, 90, 255)), rot(img(A, f), 'arreglado', (61, 200, 255))]
    filas.append(np.hstack([np.pad(c, ((4, 4), (4, 4), (0, 0))) for c in fila]))
hoja = np.vstack(filas); cv2.imwrite(f'{O}/s21_hoja_fallos.jpg', hoja, [cv2.IMWRITE_JPEG_QUALITY, 88])
# vídeo: 1 s alrededor de cada fallo, a 1/2 de velocidad, tres columnas
os.makedirs(f'{O}/_cmp', exist_ok=True); k = 0
for nombre, f in CASOS:
    for i in range(f - 12, f + 13):
        fila = [rot(img(f'{B}/limpio', i, 300), 'original', (230, 230, 230)), rot(img(f'{B}/sucio', i, 300), f'{nombre}: fallo', (90, 90, 255)),
                rot(img(A, i, 300), 'arreglado', (61, 200, 255))]
        fr = np.hstack([np.pad(c, ((6, 6), (3, 3), (0, 0))) for c in fila])
        cv2.putText(fr, f'fotograma {i}', (10, fr.shape[0] - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)
        cv2.imwrite(f'{O}/_cmp/c{k:04d}.jpg', fr); k += 1
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '12', '-i', f'{O}/_cmp/c%04d.jpg', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', f'{O}/s21_comparacion_fallos.mp4'], check=True)
subprocess.run(['rm', '-rf', f'{O}/_cmp'])
print(hoja.shape, k)
