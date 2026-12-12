# Mide legibilidad del relieve: OCR (tesseract) + señal de borde + caída de luz a lo ancho de la etiqueta
import json, subprocess, difflib, sys, os
import numpy as np
from PIL import Image, ImageFilter
D = sys.argv[1]; OBJ = 'MIN TH 22 MM'
m = np.array(Image.open(os.path.join(D, 'mask-texto.png')).convert('L')) > 128
ys, xs = np.where(m); y0, y1, x0, x1 = ys.min()-30, ys.max()+30, xs.min()-40, xs.max()+40
mi = Image.fromarray(m.astype(np.uint8)*255)
dil = np.array(mi.filter(ImageFilter.MaxFilter(9))) > 0; ero = np.array(mi.filter(ImageFilter.MinFilter(5))) > 0
borde = dil & ~ero
fondo = np.zeros_like(m); fondo[y0:y1, x0:x1] = True; fondo &= ~np.array(mi.filter(ImageFilter.MaxFilter(21))).astype(bool)
R = {}
for v in ['cenital', '45', '20', '08', '20-relleno', '12-lejos', '12-lejos-frontal']:
    g = np.array(Image.open(os.path.join(D, f'disco-{v}.png')).convert('L')).astype(float)
    gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1])); gy = np.abs(np.diff(g, axis=0, prepend=g[:1]))
    gr = np.hypot(gx, gy)
    senal = gr[borde].mean() / max(gr[fondo].mean(), 1e-3)
    tercio = (x1 - x0) // 3
    izq = g[y0:y1, x0:x0+tercio][fondo[y0:y1, x0:x0+tercio]].mean(); der = g[y0:y1, x1-tercio:x1][fondo[y0:y1, x1-tercio:x1]].mean()
    crop = Image.fromarray(g[y0:y1, x0:x1].astype(np.uint8)); p = f'/tmp/claude-0/ocr-{v}.png'; crop.save(p)
    txt = subprocess.run(['tesseract', p, '-', '--psm', '7', '-c', 'tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 '],
                         capture_output=True, text=True).stdout.strip()
    acierto = difflib.SequenceMatcher(None, txt.replace(' ', ''), OBJ.replace(' ', '')).ratio()
    R[v] = dict(senal=round(senal, 2), ocr=txt, acierto=round(acierto * 100), caida=round(izq / max(der, 1), 2), izq=round(izq), der=round(der))
    print(v, R[v])
json.dump(R, open(os.path.join(D, 'medidas.json'), 'w'), ensure_ascii=False, indent=1)
