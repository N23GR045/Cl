# Aplica el Style DNA «Asfalto mojado» (m4-etalonaje.py, pasadas 1-3) al fondo vertical del cartel.
import sys, os, numpy as np
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'m4-etalonaje.py')).read()
ini=src.index('def lum'); fin=src.index('# PASADA 3')
from skimage import color
exec(src[ini:fin])
a=np.asarray(Image.open(sys.argv[1]).convert('RGB'),dtype=np.float32)/255
x=grade(neutral(a),ADN['asfalto'])
h,w=x.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2))
x=x*(1-0.22*np.clip(r-0.5,0,1)[...,None])                      # viñeta suave
x=x+np.random.default_rng(3).normal(0,0.012,x.shape)             # grano
Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)).save(sys.argv[2])
