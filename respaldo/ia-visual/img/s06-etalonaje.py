import numpy as np, json
from PIL import Image
rng=np.random.default_rng(7)
def lum(a): return (a*[0.2126,0.7152,0.0722]).sum(-1,keepdims=True)
def scurve(x,k): return np.clip(0.5+(x-0.5)*k - (x-0.5)**3*(k-1)*1.6,0,1)
def teal(a):
    L=lum(a); a=scurve(a,1.25)
    sh=(1-L)**2; hi=L**1.5
    a=a+sh*np.array([-0.05,0.03,0.07])+hi*np.array([0.08,0.02,-0.06])
    L2=lum(a); a=L2+(a-L2)*1.25
    return a
def portra(a):
    a=0.06+a*0.9                       # negros levantados
    a=a*np.array([1.06,1.0,0.9])
    L=lum(a); a=L+(a-L)*0.85
    a=scurve(a,0.92)
    a=a+rng.normal(0,0.022,a.shape[:2])[...,None]
    return a
def noir(a):
    L=lum(a); a=L+(a-L)*0.25
    a=scurve(a,1.55)
    a=a*np.array([0.93,0.98,1.06])
    a=np.where(a<0.08,a*0.5,a)
    a=a+rng.normal(0,0.012,a.shape[:2])[...,None]
    return a
G={'neutro':lambda a:a,'teal':teal,'portra':portra,'noir':noir}
pal={}
for cam in 'gran24 normal50 tele135 contrapicado picado hombro holandes'.split():
    base=np.asarray(Image.open(cam+'.png').convert('RGB').resize((400,500),Image.LANCZOS)).astype(float)/255
    for g,f in G.items():
        out=np.clip(f(base.copy()),0,1)
        im=Image.fromarray((out*255).astype('uint8')); im.save(f'out/{cam}_{g}.jpg',quality=78)
        if cam=='normal50':
            q=im.quantize(5,method=Image.Quantize.MEDIANCUT).convert('RGB')
            cols=sorted(q.getcolors(), reverse=True)[:5]
            pal[g]=['#%02X%02X%02X'%c for n,c in sorted(cols,key=lambda t:sum(t[1]))]
json.dump(pal,open('pal.json','w')); print(pal)
