# Maratón IA Visual 2026-12-11 · Bloque 1 — maquetador de portadas: HTML -> PNG (Playwright) + medidas
# Para cada variante: captura con y sin texto, miniaturas a 120 px, contraste WCAG de cada bloque de texto
# contra el peor 10 % del fondo que tapa, y altura de mayúscula del titular en la miniatura.
# Uso: python3 m6-maquetar.py FUENTES_DIR FOTO.png MASCARA.png|- variantes.json SALIDA_DIR
import sys, json, base64, os, numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
FD, FOTO, MASK, VAR, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
FUENTES = {'Archivo':('archivo',[400,700,900]),'Bebas Neue':('bebas-neue',[400]),'Fraunces':('fraunces',[400,700,900]),
           'IBM Plex Mono':('ibm-plex-mono',[400,700]),'Anton':('anton',[400])}
css = ''.join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(data:font/woff2;base64,{b64(f'{FD}/{d}/files/{d}-latin-{w}-normal.woff2')})}}"
              for f,(d,ws) in FUENTES.items() for w in ws)
foto = 'data:image/png;base64,'+b64(FOTO)
masc = '' if MASK=='-' else 'data:image/png;base64,'+b64(MASK)
def lum(c):
    c = c/255.0; c = np.where(c<=0.03928, c/12.92, ((c+0.055)/1.055)**2.4); return c@[0.2126,0.7152,0.0722]
def ratio(a,b): a,b=max(a,b),min(a,b); return (a+0.05)/(b+0.05)
res = {}
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width':1080,'height':1350})
    for v in json.load(open(VAR)):
        capa = f"<img src='{masc}' style='position:absolute;inset:0;width:100%;z-index:3'>" if (masc and v.get('detras')) else ''
        html = f"""<html><head><style>{css} *{{margin:0;box-sizing:border-box}} body{{width:1080px;height:1350px;position:relative;overflow:hidden;background:#000}}
        .t{{position:absolute;z-index:2}} .sobre{{z-index:4}} {v['css']}</style></head><body>
        <img src='{foto}' style='position:absolute;inset:0;width:100%;z-index:1'>{capa}{v['html']}</body></html>"""
        pg.set_content(html); pg.wait_for_timeout(300)
        cajas = pg.evaluate("""()=>[...document.querySelectorAll('.t')].map(e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);
            return {id:e.dataset.id,x:r.x,y:r.y,w:r.width,h:r.height,color:s.color,fs:parseFloat(s.fontSize),ff:s.fontFamily}})""")
        pg.screenshot(path=f"{OUT}/{v['id']}.png")
        pg.add_style_tag(content='.t{visibility:hidden!important}'); pg.screenshot(path=f"{OUT}/{v['id']}-fondo.png")
        fondo = np.asarray(Image.open(f"{OUT}/{v['id']}-fondo.png").convert('RGB'),dtype=np.float32)
        Lf = lum(fondo); med = []
        for c in cajas:
            x0,y0=max(0,int(c['x'])),max(0,int(c['y'])); x1,y1=min(1080,int(c['x']+c['w'])),min(1350,int(c['y']+c['h']))
            col = np.array([float(t) for t in c['color'][c['color'].find('(')+1:-1].split(',')[:3]])
            Lt = float(lum(col)); zona = Lf[y0:y1,x0:x1].ravel()
            peor = float(np.percentile(zona,90)) if Lt<0.5 else float(np.percentile(zona,90))
            # peor caso: el fondo más parecido al texto (claro para texto claro = percentil alto)
            peor = float(np.percentile(zona,90 if Lt>0.18 else 10))
            cap = c['fs']*0.72*120/1080
            med.append({'id':c['id'],'contraste':round(ratio(Lt,peor),2),'cap_px_120':round(cap,1),'fs':c['fs']})
        im = Image.open(f"{OUT}/{v['id']}.png").convert('RGB')
        im.resize((120,150),Image.LANCZOS).save(f"{OUT}/{v['id']}-120.png")
        im.resize((360,450),Image.LANCZOS).save(f"{OUT}/{v['id']}-360.jpg",quality=86)
        im.save(f"{OUT}/{v['id']}.jpg",quality=88)
        res[v['id']] = {'nombre':v['nombre'],'bloques':med}
        pg.goto('about:blank')
    br.close()
json.dump(res, open(f"{OUT}/medidas.json",'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
