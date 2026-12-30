# Sesión 20 · Reescalado, interpolación y acabado de «Cuatro humos».
# Parte de la placa limpia (sin rótulos) del animatic a doses: 270×480 a 12 imágenes/s.
# Saca tres placas a 720×1280 para comparar y una cuarta, la buena, que pasa al montaje:
#   doses  → cada imagen repetida dos veces (lo que tenía el máster de la sesión 18)
#   mezcla → interpolación por fundido (minterpolate blend): barato, deja fantasmas
#   mci    → interpolación por compensación de movimiento (minterpolate mci + aobmc + bidir)
#   acabado→ mci + limpieza de ruido + reescalado lanczos + nitidez CAS + deband + grano fino
#   final  → «acabado», pero donde la placa da un salto seco (pop, cambio de pose a propósito)
#            se deja la imagen repetida: inventar el paso intermedio de un golpe lo derrite
# Uso: python3 s20_acabado.py CARPETA_PLACA CARPETA_SALIDA
import sys, os, glob, shutil, subprocess
PLACA, OUT = sys.argv[1:3]
TOTAL = 656
def run(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)

# 1. Secuencia continua a 12 imágenes/s (los nombres van de dos en dos: a000, a002…)
seq = f'{OUT}/seq12'; os.makedirs(seq, exist_ok=True)
pares = sorted(glob.glob(f'{PLACA}/a*.jpg'))
for i, p in enumerate(pares): shutil.copy(p, f'{seq}/p{i:04d}.jpg')
print('placa', len(pares), 'imágenes a 12/s')

# 2. Cadenas de ffmpeg. scd=fdiff detecta el corte de plano y no inventa una imagen mezclando dos planos.
MCI = 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=fdiff:scd_threshold=6'
MEZCLA = 'minterpolate=fps=24:mi_mode=blend:scd=fdiff:scd_threshold=6'
SUBIR = 'scale=720:1280:flags=lanczos+accurate_rnd+full_chroma_int'
ACABADO = ','.join([
    MCI,
    'hqdn3d=2:1.5:4:3',            # 1º limpiar: el ruido de Cycles a 4 muestras no se reescala, se quita
    SUBIR,                          # 2º subir: ×2,67 con lanczos (sin IA, gratis y sin inventar detalle)
    'cas=strength=0.45',            # 3º nitidez adaptativa: realza bordes sin halos
    'deband=1thr=0.015:2thr=0.015:3thr=0.015:range=14:blur=1',   # 4º quitar escalones del cielo y el humo
    'noise=c0s=5:c0f=t+u:c1s=2:c1f=t+u',                      # 5º grano fino y vivo, debajo de los rótulos
])
CADENAS = {'doses': 'fps=24,' + SUBIR, 'mezcla': MEZCLA + ',' + SUBIR, 'mci': MCI + ',' + SUBIR, 'acabado': ACABADO,
           'acabado_doses': ACABADO.replace(MCI, 'fps=24')}

for nombre, vf in CADENAS.items():
    d = f'{OUT}/{nombre}'; os.makedirs(d, exist_ok=True)
    run('-framerate', '12', '-i', f'{seq}/p%04d.jpg', '-vf', vf, '-q:v', '2', '-start_number', '0', f'{d}/a%03d.jpg')
    hechas = sorted(glob.glob(f'{d}/a*.jpg'))
    for f in range(len(hechas), TOTAL): shutil.copy(hechas[-1], f'{d}/a{f:03d}.jpg')   # completa la última
    for f in hechas[TOTAL:]: os.remove(f)
    print(nombre, len(glob.glob(f'{d}/a*.jpg')), 'imágenes a 24/s')

# 3. Proteger los saltos: diferencia media entre dos imágenes seguidas de la placa a 12/s
import numpy as np
from PIL import Image
g = lambda f: np.asarray(Image.open(f).convert('L'), dtype=np.float32)
UMBRAL = 12          # por encima, la cámara o la pose «saltan»: no hay movimiento que interpolar
fin = f'{OUT}/final'; shutil.copytree(f'{OUT}/acabado', fin, dirs_exist_ok=True)
protegidos = []
for i in range(len(pares) - 1):
    if np.abs(g(pares[i]) - g(pares[i + 1])).mean() > UMBRAL:
        f = 2 * i + 1; protegidos.append(f)
        shutil.copy(f'{OUT}/acabado_doses/a{f:03d}.jpg', f'{fin}/a{f:03d}.jpg')
print('protegidos', protegidos)
