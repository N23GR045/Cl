# Bloque 3: composición con máscara (editar sin re-generar), medida de deriva ΔE y versiones slop / de-slop.
import numpy as np, json, sys, os
from PIL import Image, ImageFilter
D=sys.argv[1]
L=lambda f: np.asarray(Image.open(os.path.join(D,f)).convert('RGB')).astype(np.float32)/255
def lab(rgb):
    c=np.where(rgb>0.04045,((rgb+0.055)/1.055)**2.4,rgb/12.92)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=c@M.T/np.array([0.95047,1,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
dE=lambda a,b: np.linalg.norm(lab(a)-lab(b),axis=-1)
save=lambda a,f: Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(os.path.join(D,f),quality=88)
base=L('base.png'); hub=L('hub.png'); regen=L('regen.png'); des=L('desloped.png')
m=np.asarray(Image.open(os.path.join(D,'mask_hub.png')).convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
mb=m>0.5; dil=np.asarray(Image.fromarray((mb*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)))>0
local=base*(1-m[...,None])+hub*m[...,None]
out=~dil
r={}
for k,img in [('local',local),('regen',regen)]:
    e=dE(base,img)
    r[k]={'dE_fuera':round(float(e[out].mean()),2),'pct_fuera_cambiado':round(float((e[out]>2.3).mean()*100),1),'dE_dentro':round(float(e[mb].mean()),2)}
    heat=np.clip(e/12,0,1); hm=np.stack([heat,heat*0.78,heat*0.24],-1)*1.0+base*0.18
    save(hm,f'calor-{k}.jpg')
save(base,'base.jpg'); save(local,'edicion-local.jpg'); save(regen,'regenerada.jpg'); save(hub,'hub-completo.jpg')
# SLOP: lo que hacen los "mejoradores": saturación, claridad, brillo difuso, piel de plástico, viñeta perfecta
im=Image.fromarray((base*255).astype(np.uint8))
smooth=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)/255
clar=np.asarray(Image.fromarray((smooth*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=10,percent=120,threshold=3))).astype(np.float32)/255
glow=np.asarray(Image.fromarray((clar*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32)/255
s=np.clip(clar+0.55*np.clip(glow-0.35,0,1),0,1)
g=s.mean(-1,keepdims=True); s=g+(s-g)*1.9
s=s*np.array([1.05,0.98,1.12])  # dominante "cinemática" azulada
h,w=s.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; v=1-0.55*(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)/2
slop=np.clip(s*v[...,None],0,1); save(slop,'slop.jpg')
# DE-SLOP: render con óxido y polvo + captura honesta: grano, halación leve, aberración mínima, curva suave
rng=np.random.default_rng(3)
d=des.copy()
hal=np.asarray(Image.fromarray((np.clip(d-0.7,0,1)*255/0.3).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)/255
d=d+0.06*hal*np.array([1,0.45,0.25])
d[...,0]=np.roll(d[...,0],1,axis=1); d[...,2]=np.roll(d[...,2],-1,axis=1)
d=0.03+d*0.95
lum=d.mean(-1,keepdims=True); grain=rng.normal(0,1,d.shape[:2])[...,None]
grain=np.asarray(Image.fromarray(((grain[...,0]*0.5+0.5).clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)[...,None]/255-0.5
d=d+grain*0.07*(0.4+0.6*(1-lum))
deslop=np.clip(d,0,1); save(deslop,'deslop.jpg'); save(des,'desloped-crudo.jpg')
def met(a):
    hsv=np.asarray(Image.fromarray((a*255).astype(np.uint8)).convert('HSV')).astype(np.float32)/255
    gray=a.mean(-1); hf=np.abs(gray-np.asarray(Image.fromarray((gray*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255)
    return {'saturacion':round(float(hsv[...,1].mean()*100),1),'textura_fina':round(float(hf.mean()*1000),2),'quemado_pct':round(float((a.max(-1)>0.98).mean()*100),2)}
r['slop']=met(slop); r['base_m']=met(base); r['deslop']=met(deslop)
json.dump(r,open(os.path.join(D,'medidas.json'),'w'),indent=1,ensure_ascii=False); print(json.dumps(r,ensure_ascii=False))
