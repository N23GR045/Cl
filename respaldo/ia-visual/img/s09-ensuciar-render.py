# Revelado "anti-render": lo contrario del de-slop de la sesión 8. Un render es demasiado perfecto:
# le damos lo que tiene una cámara real (grano, viñeteo, aberración cromática leve, curva de película).
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(9)
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32)/255
h, w, _ = a.shape
# 1) aberración cromática lateral (1 px en los bordes)
from PIL import ImageChops
r,g,b = [Image.fromarray((a[...,i]*255).astype(np.uint8)) for i in range(3)]
r = r.resize((w+2,h+2)).crop((1,1,w+1,h+1)); b = b.resize((w-2,h-2)).crop((-1,-1,w-1,h-1))
a = np.stack([np.asarray(x).astype(np.float32)/255 for x in (r,g,b)],-1)
# 2) curva suave tipo película: negros levantados, altas comprimidas
a = 0.03 + 0.94*(a**1.04); a = a/(1+0.08*a)*1.06
# 3) viñeteo de objetivo
yy,xx = np.mgrid[0:h,0:w]; d = np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
a *= (1-0.12*np.clip(d-0.35,0,1)**1.6)[...,None]
# 4) grano de luminancia (más en sombras)
L = a.mean(-1,keepdims=True); n = rng.normal(0,1,(h,w,1)).astype(np.float32)
n = np.asarray(Image.fromarray(((n*40+128).clip(0,255)).astype(np.uint8)[...,0]).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)[...,None]/255-0.5
a += n*0.05*(1.2-L)
# 5) motas de polvo sobre la escena (pocas y desenfocadas)
dust = Image.new('L',(w,h),0); px = dust.load()
for _ in range(25):
    x,y = rng.integers(0,w), rng.integers(0,h); px[int(x),int(y)] = 255
dust = np.asarray(dust.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
a = a*(1-dust*0.5)
Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(dst, quality=90)
