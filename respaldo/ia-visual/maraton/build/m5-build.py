import base64,json,io,sys,os
from PIL import Image
D='/home/claude/cl/respaldo/ia-visual/maraton/img/m5'; OUT='/home/claude/cl/respaldo/ia-visual/maraton'
M=json.load(open(f'{D}/medidas.json'))
def b64(f,crop=None,w=960,q=82):
    im=Image.open(f'{D}/{f}').convert('RGB')
    if crop: im=im.crop(crop)
    if im.width>w: im=im.resize((w,int(im.height*w/im.width)))
    bio=io.BytesIO(); im.save(bio,'JPEG',quality=q); return 'data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()
CSS=open(f'{OUT}/build/comun.css').read()
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def prompts(lst):
    return ''.join(f'<div class="prompt"><div class="meta"><span>Modelo: <b>{m}</b></span><span>{f}</span></div><pre>{esc(p)}</pre><button class="copy" type="button">Copiar prompt</button></div>' for m,f,p in lst)
JS='''<script>{
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(b.previousElementSibling.textContent);b.textContent='Copiado';}catch(e){b.textContent='Selecciónalo y copia a mano';}setTimeout(()=>b.textContent='Copiar prompt',1800);}));
document.querySelectorAll('.comp').forEach(c=>{const r=c.querySelector('input[type=range]');const set=()=>c.style.setProperty('--x',r.value+'%');r.addEventListener('input',set);set();});
document.querySelectorAll('[data-grupo]').forEach(g=>{const bs=g.querySelectorAll('button');bs.forEach(b=>b.addEventListener('click',()=>{bs.forEach(x=>x.setAttribute('aria-pressed',x===b));const t=document.getElementById(g.dataset.grupo);t.querySelectorAll('[data-v]').forEach(el=>el.hidden=el.dataset.v!==b.dataset.v);}));});
}</script>'''
P=json.load(open(f'{OUT}/build/m5-textos.json'))
for k in ('a','b'):
    t=P[k]; html=open(f'{OUT}/build/m5-{k}.html').read()
    html=html.replace('/*CSS*/',CSS).replace('<!--PROMPTS-->',prompts(t['prompts'])).replace('<!--JS-->',JS)
    for key,val in M.items():
        for kk,vv in val.items():
            html=html.replace('{{r:'+key+'.'+kk+'}}',str(vv)); html=html.replace('{{'+key+'.'+kk+'}}',str(vv).replace('.',','))
    import re
    for f in set(re.findall(r'IMG\(([^)]+)\)',html)):
        parts=f.split('|'); crop=tuple(map(int,parts[1].split(','))) if len(parts)>1 else None
        html=html.replace(f'IMG({f})',b64(parts[0],crop,w=640 if crop else 960))
    open(f'{OUT}/{t["archivo"]}','w').write(html); print(t['archivo'],len(html)//1024,'KB')
