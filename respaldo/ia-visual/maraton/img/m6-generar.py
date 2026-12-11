# Maratón IA Visual 2026-12-11 · Bloque 1 — genera las dos piezas HTML (artifacts) a partir de los renders y medidas
import json, base64, html, io, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..')
def b64img(p, w=720, q=84):
    im = Image.open(p).convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    bio = io.BytesIO(); im.save(bio, 'JPEG', quality=q); return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()
e = html.escape

CSS = """
/* VOICE everyday: mesa de maquetación de un estudio editorial
   IDEA la prueba del feed: la misma portada a tamaño de pantalla, de móvil y de miniatura, con regla y medidas
   PICTURE la portada elegida en grande y, al lado, la misma a 180 y 120 px con su veredicto
   COLOUR fondo #111214, tinta #ECEAE4, acento #FFC83D, rojo #ff8f7a para lo que falla, verde #6fd49a
   TYPE Archivo 800 + Inter
   LAYOUT portátil: portada 1/2 + prueba del feed y medidas 1/2; móvil: título, portada, feed, medidas */
:root{color-scheme:dark;--bg:#111214;--panel:#1a1b1f;--line:#2c2d33;--ink:#ECEAE4;--mute:#a7a59e;--acc:#FFC83D;--rojo:#ff8f7a;--verde:#6fd49a}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
h1,h2,h3{font-family:Archivo,Inter,sans-serif;letter-spacing:-.02em;line-height:1.08;margin:0}
h1{font-size:clamp(32px,5vw,50px);font-weight:800}
h2{font-size:clamp(24px,3vw,32px);font-weight:800;margin-bottom:14px}
h3{font-size:19px;font-weight:700;margin-bottom:6px}
p{margin:0 0 12px}
a{color:var(--acc)}
.band{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.band+.band{border-top:1px solid var(--line)}
.wrap{max-width:1240px;margin:0 auto}
.kicker{color:var(--acc);font-weight:600;margin-bottom:10px}
.lead{font-size:18px;max-width:66ch;margin-top:12px}
.mesa{display:grid;grid-template-columns:minmax(0,1fr);gap:24px;margin-top:26px}
@media(min-width:900px){.mesa{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.grande{border-radius:12px;overflow:hidden;background:#000;aspect-ratio:4/5;max-height:760px;margin-inline:auto;width:100%;max-width:608px}
.grande img{width:100%;height:100%;object-fit:cover;display:block}
.sel{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
.sel button{font:600 15px Inter,sans-serif;background:var(--panel);color:var(--ink);border:1px solid #3a3b42;border-radius:10px;min-height:46px;padding:0 16px;cursor:pointer;text-align:left}
.sel button:hover{border-color:var(--acc)}
.sel button[aria-pressed=true]{background:var(--acc);color:#111214;border-color:var(--acc)}
.feed{display:flex;gap:18px;align-items:flex-end;flex-wrap:wrap;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
.feed figure{margin:0}
.feed img{display:block;border-radius:6px}
.feed figcaption{font-size:13px;color:var(--mute);margin-top:6px}
.veredicto{font-size:18px;margin:16px 0 6px;font-weight:600}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px;margin-top:8px}
th,td{text-align:left;padding:8px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600}
td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
.ok{color:var(--verde)}.mal{color:var(--rojo)}.reg{color:var(--acc)}
.dos{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
@media(min-width:820px){.dos{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.tres{display:grid;grid-template-columns:minmax(0,1fr);gap:18px}
@media(min-width:900px){.tres{grid-template-columns:repeat(3,minmax(0,1fr))}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
.pasos{margin:0;padding-left:22px}.pasos li{margin-bottom:10px}
pre{background:#0b0b0d;border:1px solid var(--line);border-radius:10px;padding:14px;font:14px/1.55 'IBM Plex Mono',ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0}
.modelo{display:inline-block;background:#2a2416;color:var(--acc);border-radius:8px;padding:2px 10px;font-weight:600;font-size:14px}
.par{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;margin-top:10px}
.par img{border-radius:8px;display:block;width:100%}
.par figure{margin:0}.par figcaption{font-size:13px;color:var(--mute);margin-top:4px}
ul.limpia{padding-left:20px;margin:0}ul.limpia li{margin-bottom:8px}
.peq{font-size:14px;color:var(--mute)}
"""

JS = """
{
const V=DATA, g=document.getElementById('g'), f180=document.getElementById('f180'), f120=document.getElementById('f120'), f360=document.getElementById('f360');
const tb=document.getElementById('tb'), ver=document.getElementById('ver'), sel=document.getElementById('sel');
const nota=(c,tit)=>{const lim=tit?3:4.5;return c>=lim?`<span class="ok">${c.toFixed(1)} : 1</span>`:`<span class="mal">${c.toFixed(1)} : 1</span>`};
const cap=(p,tit)=>!tit?`<span class="peq">${p.toFixed(1)} px</span>`:p>=8?`<span class="ok">${p.toFixed(1)} px</span>`:p>=5?`<span class="reg">${p.toFixed(1)} px</span>`:`<span class="mal">${p.toFixed(1)} px</span>`;
function show(i){
  const v=V[i]; g.src=v.img; g.alt=v.nombre; f360.src=f180.src=f120.src=v.img;
  [...sel.children].forEach((b,k)=>b.setAttribute('aria-pressed',k===i));
  ver.innerHTML=v.veredicto;
  tb.innerHTML=v.bloques.map(b=>{const t=b.id.startsWith('titular');return `<tr><td>${b.id.replace('-',' ')}</td><td class="n">${b.fs} px</td><td class="n">${nota(b.contraste,t)}</td><td class="n">${cap(b.cap_px_120,t)}</td></tr>`}).join('');
}
sel.innerHTML=V.map((v,i)=>`<button type="button" aria-pressed="false">${v.nombre}</button>`).join('');
[...sel.children].forEach((b,i)=>b.addEventListener('click',()=>show(i)));
document.addEventListener('keydown',ev=>{const k=[...sel.children].findIndex(b=>b.getAttribute('aria-pressed')==='true');if(ev.key==='ArrowRight')show((k+1)%V.length);if(ev.key==='ArrowLeft')show((k+V.length-1)%V.length)});
show(DATA.inicio||0);
}
"""

def pagina(p):
    datos = [{'nombre': v['nombre'], 'img': b64img(v['ruta']), 'veredicto': v['veredicto'], 'bloques': v['bloques']} for v in p['variantes']]
    datos_js = json.dumps(datos, ensure_ascii=False); datos_js = datos_js[:-1] + ']' ; datos_js = f"const DATA=Object.assign({datos_js},{{inicio:{p.get('inicio',0)}}});"
    prompts = ''.join(f"<div class='card'><span class='modelo'>{e(m)}</span><h3 style='margin-top:10px'>{e(t)}</h3><p class='peq'>{e(por)}</p><pre>{e(txt)}</pre></div>" for m, t, por, txt in p['prompts'])
    lista = lambda xs: '<ul class="limpia">' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
    pares = ''.join(f"<figure><img src='{b64img(a,480)}' alt='{e(c)}' loading='lazy'><figcaption>{e(c)}</figcaption></figure>" for a, c in p['par'])
    return f"""<title>{e(p['titulo'])}</title>
<meta name="claude:search" content="{e(p['busqueda'])}">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<style>{CSS}</style>
<header class="band"><div class="wrap">
<div class="kicker">{e(p['kicker'])}</div>
<h1>{e(p['h1'])}</h1>
<p class="lead">{p['lead']}</p>
<div class="mesa">
 <div class="grande"><img id="g" alt=""></div>
 <div>
  <div class="sel" id="sel" role="group" aria-label="Variantes"></div>
  <div class="feed" aria-label="La misma portada a tamaño de feed">
   <figure><img id="f360" width="216" height="270" alt=""><figcaption>Móvil, en la cuadrícula</figcaption></figure>
   <figure><img id="f180" width="144" height="180" alt=""><figcaption>Lista</figcaption></figure>
   <figure><img id="f120" width="96" height="120" alt=""><figcaption>Miniatura</figcaption></figure>
  </div>
  <p class="veredicto" id="ver"></p>
  <div class="scroll"><table><thead><tr><th>Bloque</th><th>Cuerpo</th><th>Contraste</th><th>Mayúscula a 120 px</th></tr></thead><tbody id="tb"></tbody></table></div>
  <p class="peq" style="margin-top:10px">Contraste WCAG medido contra el 10 % de fondo que peor le va a cada bloque (mínimo 4,5 : 1; 3 : 1 para el titular grande). La altura de mayúscula a 120 px (estimada como 0,72 × cuerpo) de ancho dice si el titular sobrevive en miniatura: 8 px o más se lee, de 5 a 8 justo, menos de 5 no. Los bloques secundarios no tienen que leerse en miniatura.</p>
 </div>
</div></div></header>
<section class="band"><div class="wrap dos">
 <div><h2>Idea clave</h2>{p['idea']}</div>
 <div><h2>Técnica, paso a paso</h2><ol class="pasos">{''.join(f'<li>{x}</li>' for x in p['tecnica'])}</ol></div>
</div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2><p class="lead" style="margin-top:0">{p['prompts_intro']}</p><div class="tres" style="margin-top:18px">{prompts}</div></div></section>
<section class="band"><div class="wrap dos">
 <div><h2>Revisión de las imágenes</h2>{p['revision']}<div class="par">{pares}</div></div>
 <div><h2>Ejercicio</h2>{p['ejercicio']}</div>
</div></section>
<section class="band"><div class="wrap dos">
 <div><h2>Aprendizajes</h2>{lista(p['aprendizajes'])}</div>
 <div><h2>Qué mejorar</h2>{lista(p['mejorar'])}</div>
</div></section>
<footer class="band"><div class="wrap"><h2>Fuentes</h2>{lista(p['fuentes'])}<p class="peq" style="margin-top:14px">{p['pie']}</p></div></footer>
<script>{datos_js}{JS}</script>
"""

M = lambda d: {k: v for k, v in json.load(open(os.path.join(H, d, 'medidas.json'))).items()}
ma, mb = M('m6'), M('m6b')
BLD = os.path.join(H, '..', 'build', 'm6')

FUENTES = [
 '<a href="https://www.capcut.com/features/how-to-make-a-youtube-thumbnail-capcut-workflow-comparison">CapCut — How to Make a YouTube Thumbnail That Stays Readable at Small Sizes</a> (19-10-2026, blog de un fabricante): «Check the design at a small size before treating it as finished.»',
 '<a href="https://kompozy.io/guides/ai-generated-posters">Kompozy — AI-generated posters (2026)</a> (actualizado 23-10-2026, blog de un fabricante): «Generate artwork without text, then set real, editable type on top.»',
 '<a href="https://novarixstudio.substack.com/p/ai-poster-design-gpt-image-2">Novarix Studio — How to Turn Generic AI Prompts Into Directed Posters</a> (modificado 11-11-2026, en parte de pago): tipografía «as an integral part of the composition, not as an afterthought».',
 '<a href="https://www.promptzone.com/paulina_saleh/prompting-magazine-cover-layouts-with-readable-typography-pj9.md">PromptZone — Prompting Magazine Cover Layouts with Readable Typography</a> (13-9-2026): «Quote every literal string; describe every position in plain words.»',
 '<a href="https://freegptimg.com/blog/ai-poster-generator-readable-text-prompts-2026">FreeGptImg — Readable Event Posters in 2026</a> (4-8-2026, blog de un fabricante): titular de menos de 20 caracteres y «Leave clean empty space at the bottom for details».',
 '<a href="https://pctechmag.com/2026/07/nano-banana-pro-still-needs-a-poster-text-test/">PC Tech Magazine — Nano Banana Pro Still Needs a Poster Text Test</a> (23-7-2026, con promoción de otra herramienta): más resolución «can also make a wrong word look more convincingly finished».',
 '<a href="https://blog.google/products/gemini/prompting-tips-nano-banana-pro/">Google — 7 tips to get the most out of Nano Banana Pro</a> (sin fecha visible): «Clearly state what text should appear and how it should look.»',
]
PIE = 'Escenas y piezas modeladas desde cero en Blender 5.3 (Cycles, CPU); tipografías libres (OFL): Archivo, Anton, Bebas Neue, Fraunces, IBM Plex Mono. Sin personas reales, marcas, logos ni personajes ajenos. Canva generate-image volvió a fallar hoy (respuesta sin jobId), así que las fotos son renders propios. Scripts en el repositorio: respaldo/ia-visual/maraton/img/m6-*.'

def var(dirn, med, vid, ver): return {'ruta': os.path.join(H, dirn, vid + '.jpg'), 'nombre': med[vid]['nombre'], 'bloques': med[vid]['bloques'], 'veredicto': ver}

A = dict(
 titulo='IA Visual · Maratón 2026-12-11 · Bloque 1 — Portada con espacio negativo',
 busqueda='Sesión práctica de composición de portadas con IA: una foto de un disco de freno con el tercio superior vacío y tres maquetas (titular en el hueco, titular detrás de la pieza y un antiejemplo). Cada maqueta se ve a tamaño grande, de móvil y de miniatura, con su contraste y su altura de letra medidos. Incluye prompts, ejercicio y fuentes.',
 kicker='Maratón IA Visual · 11 dic 2026 · Bloque 1 de 4 · Composición y tipografía de portadas',
 h1='Portada con espacio negativo: una foto, tres maquetas',
 lead='La foto se piensa ya con el hueco del titular: disco en el tercio inferior y 45 % de pared limpia arriba. Encima, tres maquetas para una guía de Averías Comunes, medidas en la prueba del feed. Elige una con los botones (o las flechas del teclado).',
 variantes=[var('m6', ma, 'a2-detras', 'Detrás de la pieza: el titular aguanta hasta en miniatura (26 px de mayúscula) y el disco tapando las letras da profundidad sin otra capa.'),
            var('m6', ma, 'a1-vacio', 'En el hueco: limpia y segura, contraste 16,7 : 1 y titular a 10,6 px en miniatura. Es la que más rápido se hace bien.'),
            var('m6', ma, 'a3-anti', 'Antiejemplo: el texto encima del metal brillante baja a 4,2 : 1, el antetítulo a 1,3 : 1, y en miniatura el titular queda en 5,3 px. Se pierde.')],
 idea="""<p>Una portada no es una foto con letras encima: es una foto <strong>hecha para</strong> llevar letras. La decisión de dónde va el titular se toma antes de generar o renderizar, no después.</p>
<p>Hoy se ve con números: la misma foto aguanta dos maquetas buenas y una mala. Lo que cambia no es la fuente, es <strong>dónde</strong> cae el texto. Sobre el hueco oscuro, 16,7 : 1 de contraste; sobre el reflejo del disco, 4,2 : 1 y un antetítulo que desaparece (1,3 : 1).</p>
<p>La tercera vía, el titular <strong>detrás</strong> del objeto, solo es posible si guardas la máscara de la pieza: con ella, el disco tapa la parte baja de «CHILLAN» y la portada gana profundidad sin añadir nada.</p>""",
 tecnica=['<strong>Encuadra con desplazamiento, no inclinando.</strong> En Blender, <code>shift_y = 0,17</code> baja el disco al tercio inferior sin deformar la perspectiva. En una IA: «the object sits in the lower third; the upper 45 % is empty wall».',
          '<strong>Da luz al vacío.</strong> Un barrido suave en la pared evita el negro muerto: el hueco tiene textura, pero no detalle que compita con las letras.',
          '<strong>Renderiza una segunda pasada solo con la pieza</strong> y fondo transparente: es la máscara para poner tipografía detrás.',
          '<strong>Maqueta con tipografía de verdad</strong> (HTML, Canva o Express), nunca dentro de la IA si hay fechas, cifras o tildes: Archivo 900 para el titular, IBM Plex Mono para el antetítulo.',
          '<strong>Haz la prueba del feed</strong>: mira la portada a 120 px de ancho. Si el titular tiene menos de 8 px de mayúscula, quita palabras o súbelo; no encojas todo.',
          '<strong>Mide el contraste contra lo peor del fondo</strong>, no contra la media: el 10 % de píxeles que más se parecen a la letra.'],
 prompts_intro='Los tres siguen lo que repiten las guías de este otoño: generar la placa sin texto, citar literalmente cada palabra cuando sí hay texto, y nombrar las zonas de la imagen.',
 prompts=[
  ('Nano Banana Pro', 'Placa sin texto con el hueco reservado', 'La imagen solo pone el sitio: el titular se compone después.',
   'Vertical 4:5 product photograph for a magazine cover. One used car brake disc standing on its edge on a dark oil-stained concrete floor, three-quarter view, 85 mm lens, f/5.6. The disc sits in the lower third of the frame. The upper 45 % of the frame is an empty charcoal wall with a soft warm light sweep from the right: keep it completely clear, nothing in it. Hard strip light from the left, cool rim light from behind. Fine brake dust, lathe marks, one fingerprint on the hub. No text, no letters, no logos, no people.'),
  ('GPT Image', 'Portada completa con texto citado y zonas nombradas', 'Si el modelo pone el texto, cada palabra va entre comillas y cada bloque en una zona con nombre.',
   'Vertical 4:5 magazine cover. Photograph: a used brake disc on a dark concrete floor, lower third of the frame. Typography, exactly and only these words:\n- Top-left region, small, wide-spaced monospace, yellow #FFC83D: "AVERÍAS COMUNES · GUÍA 07"\n- Below it, top-left, very heavy sans-serif, off-white, two lines, left aligned: "FRENOS QUE" / "CHILLAN"\n- Under the headline, regular weight, light grey: "5 causas y cuándo es urgente"\nKeep 7 % margins on every side. Nothing else written anywhere. Accents must be correct.'),
  ('Nano Banana Pro (edición)', 'Titular detrás del objeto sin re-generar', 'Contrato Change / Preserve / Constraints sobre la placa que ya te gusta.',
   'Change: add the single word "CHILLAN" in huge condensed bold sans-serif capitals, yellow #FFC83D, across the full width behind the brake disc, so the top of the disc overlaps the bottom quarter of the letters.\nPreserve: the disc, its position, the lighting, the floor and the camera angle exactly.\nConstraints: the disc stays in front of the letters; no other text; letters flat, no 3D effect, no glow.')],
 revision="""<p>Las fotos son renders propios (Canva no generó hoy), así que la revisión mira lo que delataría a una foto de IA en una pieza sin personas:</p>
<ul class="limpia"><li><strong>Manos y ojos:</strong> no hay personas.</li><li><strong>Texto:</strong> compuesto con fuentes reales, sin letras inventadas; tildes de «AVERÍAS» y «GUÍA» comprobadas.</li><li><strong>Aspecto plástico:</strong> el disco lleva marcas de torno y rugosidad variable; el suelo, ruido. Falla un poco: el canto está demasiado limpio para un disco usado.</li><li><strong>Hueco:</strong> la pared no es negro puro gracias al barrido; el titular no flota en un agujero.</li></ul>""",
 par=[(os.path.join(BLD, 'm6-foto.png'), 'Pasada 1: la placa con el hueco'), (os.path.join(BLD, 'm6-mascara.png'), 'Pasada 2: la máscara del disco para el titular detrás')],
 ejercicio="""<p><strong>La prueba de los 120 px, con una portada tuya.</strong></p><ol class="pasos"><li>Coge la última miniatura o portada que hayas hecho para Averías Comunes o un vídeo.</li><li>Redúcela a 120 px de ancho (en el móvil basta con alejarte hasta que ocupe un dedo).</li><li>Si no lees el titular, quítale palabras hasta dejarlo en 2–3 y súbelo de tamaño. No toques nada más.</li><li>Si el texto pisa una zona clara de la foto, muévelo al hueco o genera otra placa con la zona nombrada en el prompt.</li><li>Compara antes y después en la misma cuadrícula.</li></ol><p class="peq">Meta: titular con 8 px o más de mayúscula a 120 px y contraste de 4,5 : 1 o mejor en todo el texto.</p>""",
 aprendizajes=['El hueco se decide en el prompt o en la cámara, no en la maqueta.',
               'La misma foto pasa de 16,7 : 1 a 4,2 : 1 solo cambiando dónde cae el texto.',
               'Guardar la máscara de la pieza abre una maqueta más (titular detrás) gratis.',
               'En miniatura solo sobrevive una cosa: el titular. Antetítulo, pie y subtítulo son para la vista grande.',
               'Centrar todo encima del producto es el camino rápido a una portada que no se lee.'],
 mejorar=['Canto del disco con más polvo y un poco de óxido: ahora parece nuevo para una guía de averías.',
          'Probar los tres prompts con un generador real en cuanto Canva responda (van cinco fallos seguidos).',
          'Hacer la versión 16:9 de la misma portada para la miniatura de YouTube y medir si «CHILLAN» detrás aguanta.',
          'Añadir una sombra suave de contacto bajo el disco: ahora se separa poco del suelo en la miniatura.'],
 fuentes=FUENTES, pie=PIE)

B = dict(
 titulo='IA Visual · Maratón 2026-12-11 · Bloque 1 — Sistema tipográfico de cartel',
 busqueda='Sesión práctica de tipografía para un cartel de evento de un servidor de rol: la misma foto de una calle mojada de noche con tres sistemas tipográficos (cartel urbano, noir editorial y señalética). Cada uno se ve a tamaño grande y de miniatura con contraste y altura de letra medidos. Incluye escala modular, prompts, ejercicio y fuentes.',
 kicker='Maratón IA Visual · 11 dic 2026 · Bloque 1 de 4 · Composición y tipografía de portadas',
 h1='Tres sistemas tipográficos para un mismo cartel',
 lead='La calle mojada del Style DNA de Natural Life RP, ahora en vertical y con el cielo como espacio para el titular. Encima, el mismo evento de ejemplo con tres parejas de fuentes y una escala modular de 1,333. Elige un sistema con los botones.',
 variantes=[var('m6b', mb, 'b1-urbano', 'Cartel urbano: el titular más fuerte en miniatura (19 px de mayúscula). La fecha, movida al agua oscura, pasó de 4,2 : 1 a 11,1 : 1.'),
            var('m6b', mb, 'b2-noir', 'Noir editorial: la más elegante, pero Fraunces en caja baja pierde fuerza en miniatura (14,2 px). Buena para un evento serio.'),
            var('m6b', mb, 'b3-senal', 'Señalética: la información en tres columnas abajo se lee a 11–16 : 1; el titular queda justo en miniatura (10,6 px).')],
 idea="""<p>Un sistema tipográfico son <strong>dos familias, una escala y unas reglas de dónde va cada cosa</strong>. Con eso, cualquier cartel del servidor sale con la misma voz aunque cambie la foto.</p>
<p>Escala usada (×1,333): <strong>24 · 32 · 42 · 56 · 75 · 100 · 133 · 178 · 237 px</strong>. Cada bloque toma un peldaño: nada de 47 px «a ojo». Por eso los tres carteles parecen ordenados aunque sean muy distintos.</p>
<p>La lección de hoy fue otra: en el primer intento, fecha y lugar caían sobre las fachadas iluminadas y bajaban a 4,2 y 5,1 : 1. Movidas al agua oscura de abajo, subieron a 11,1 y 14,3 : 1. <strong>El cielo es para el titular; el suelo oscuro, para los datos.</strong></p>""",
 tecnica=['<strong>Reserva el cielo en la cámara:</strong> horizonte bajo con <code>shift_y = 0,12</code> y objetivo de 30 mm; el cielo ocupa más de media imagen.',
          '<strong>Aplica el mismo Style DNA</strong> (grade «Asfalto mojado» del bloque del día 10) para que el cartel case con el resto de imágenes del servidor.',
          '<strong>Elige pareja por contraste de función:</strong> una display con carácter (Bebas Neue, Fraunces 900 o Archivo 900) y una de texto o mono para datos.',
          '<strong>Asigna cada bloque a un peldaño de la escala</strong> y a una zona: titular arriba en el cielo, datos abajo en el agua.',
          '<strong>Usa el acento #FFC83D con cuidado:</strong> sobre el cielo azul solo da 4,8 : 1 (aprueba justo); sobre el agua oscura, más de 11.',
          '<strong>Mide en miniatura</strong> antes de dar el cartel por bueno.'],
 prompts_intro='La placa sale de la IA sin texto y el sistema se aplica después; si el modelo pone las letras, el texto se cita entero y se limita a menos de 20 caracteres por línea.',
 prompts=[
  ('Midjourney V8', 'Placa vertical con el cielo libre', 'Fija el encuadre del cartel: el cielo es el hueco del titular.',
   'night city street after rain, vertical poster plate, low horizon, the deep blue evening sky fills the top 55 % of the frame and stays completely empty, warm sodium streetlights reflecting in wet asphalt, low-rise brick facades with lit windows on both sides, symmetrical one-point perspective, 30 mm lens, subtle film grain --ar 4:5 --no text, letters, signs, logos, people, cars'),
  ('Nano Banana Pro', 'Cartel completo, estilo cartel urbano', 'Texto literal, regiones con nombre y márgenes explícitos.',
   'A 4:5 vertical event poster. Background: a wet night street with the sky as clean empty space at the top. Text, exactly and only:\n- Top-left, small, wide-spaced bold sans-serif, yellow #FFC83D: "NATURAL LIFE RP PRESENTA"\n- Top-left, huge tall condensed capitals, off-white, two lines: "NOCHE DE" / "CARRERAS"\n- Bottom-left over the dark wet road, bold, yellow: "SÁB 19 DIC · 23:00"\n- Below it, regular, off-white: "Salida en el Muelle Viejo"\n7 % margins, large readable letters, no other text.'),
  ('GPT Image (edición con referencia)', 'Cambiar de sistema sin tocar la foto', 'Usa el cartel aprobado como referencia y cambia solo la tipografía.',
   'Change: restyle only the typography as a classic editorial noir poster: a very heavy high-contrast serif for "Noche de carreras" in sentence case, centred, and a small monospace line at the bottom: "SÁB 19 DIC — 23:00 — MUELLE VIEJO".\nPreserve: the photograph, its crop, colours and grain exactly.\nConstraints: only these words; no text over the lit facades; keep 7 % margins.')],
 revision="""<p>Revisión del fondo (render propio, sin personas):</p><ul class="limpia"><li><strong>Manos, ojos, caras:</strong> no hay.</li><li><strong>Texto en la imagen:</strong> ninguno en la placa; las letras se componen con fuentes reales. Tilde de «SÁB» comprobada en las tres.</li><li><strong>Aspecto plástico:</strong> el agua sigue demasiado espejo y las fachadas son cajas lisas; de lejos funciona, de cerca delata el 3D.</li><li><strong>Marcas:</strong> cartel del bar sin texto, coche sin emblemas.</li></ul>""",
 par=[(os.path.join(BLD, 'm6-calle-vertical.png'), 'Render en bruto'), (os.path.join(BLD, 'm6-calle-grade.png'), 'Con el Style DNA «Asfalto mojado»')],
 ejercicio="""<p><strong>Tu sistema para Natural Life RP en tres carteles.</strong></p><ol class="pasos"><li>Elige uno de los tres sistemas (o mezcla: display de uno, datos de otro).</li><li>Apunta en una ficha: las dos fuentes, la escala (24 a 237 px) y la regla de zonas (titular en el cielo, datos abajo).</li><li>Haz tres carteles con la ficha: un evento, un anuncio de normas y una bienvenida a nuevos jugadores.</li><li>Ponlos juntos a 120 px. Si no parecen del mismo servidor, la culpa es de una regla que te saltaste.</li></ol><p class="peq">Meta: los tres reconocibles como una serie en miniatura, todo el texto a 4,5 : 1 o más.</p>""",
 aprendizajes=['Un sistema son dos fuentes, una escala y reglas de zona; con eso la serie es coherente sola.',
               'Los datos (fecha, hora, lugar) nunca sobre fachadas iluminadas: en el agua oscura pasan de 4,2 a 11,1 : 1.',
               'Las condensadas en mayúsculas (Bebas) caben más grandes: en miniatura el titular urbano mide 19 px de mayúscula y el noir 14,2.',
               'El amarillo #FFC83D sobre cielo azul aprueba muy justo: úsalo grande o sobre oscuro.',
               'La placa sin texto + tipografía real es más rápida y fiable que pedir las letras a la IA.'],
 mejorar=['Romper más el espejo del agua (charcos y textura) y dar relieve a las fachadas: lo pedía ya el bloque anterior y sigue a medias.',
          'Probar una cuarta pareja con una tipografía de rótulo de carreras (itálica ancha) para eventos de coches.',
          'Hacer la versión 9:16 para historias y comprobar que el titular no choca con los botones de la app.',
          'Generar la placa con IA real (Canva falló) y comparar su cielo con el del render.'],
 fuentes=FUENTES, pie=PIE)

for nombre, p in (('2026-12-11_bloque-1_portada-espacio-negativo.html', A), ('2026-12-11_bloque-1_sistema-tipografico-cartel.html', B)):
    open(os.path.join(OUT, nombre), 'w').write(pagina(p)); print(nombre, os.path.getsize(os.path.join(OUT, nombre)) // 1024, 'KB')
