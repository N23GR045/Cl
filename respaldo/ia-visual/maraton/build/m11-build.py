# Construye las dos piezas del bloque 2 (2026-12-12) con imágenes incrustadas.
import base64, io, json, os, re
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(B); I = os.path.join(M, 'img', 'm11')
CSS = re.search(r'CSS = """(.*?)"""', open(os.path.join(B, 'm10-build.py')).read(), re.S).group(1)
CSS += """.vis{position:relative;border-radius:12px;overflow:hidden;background:#000}.vis img{width:100%;display:block}
.barra{height:10px;border-radius:5px;background:#2c2d33;overflow:hidden}.barra i{display:block;height:100%;background:var(--acc);transition:width .4s ease}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}"""
R = json.load(open(os.path.join(I, 'medidas.json'))); Q = json.load(open(os.path.join(I, 'medidas-rotulo.json')))
def uri(n, w=1000, q=84, crop=None):
    im = Image.open(os.path.join(I, n)).convert('RGB')
    if crop: im = im.crop(crop)
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True); return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
FUENTES = """<ul class="limpia">
<li><a href="https://img.ly/ai-benchmarks/findings/text-reliability/">IMG.LY · fiabilidad del texto</a> (sin fecha visible; consultado esta semana): 26 modelos y 8 pruebas con frases exactas; 11 modelos las escriben todas bien (5,00/5), entre ellos Nano Banana Pro, GPT Image 2, FLUX.2 [pro] y Qwen Image 3.0. Ideogram 3.0 se queda en 4,71. Por debajo de la élite los fallos son «palabras que faltan, caracteres sueltos y puntuación inventada», no faltas de ortografía. Es un vendedor y una sola pasada: tómalo con cautela.</li>
<li><a href="https://www.capcut.com/create/ai-image-text-rendering-works-in-2026">CapCut · qué funciona en 2026</a> (12-08-2026, fuera de los 30 días): de 1 a 15 palabras sale limpio «en casos favorables»; el texto pequeño se emborrona; precios, fechas, direcciones y textos legales, siempre en capas editables.</li>
<li><a href="https://wwws.loc.gov/preservation/resources/ImageDoc/Docs/6_Raking.pdf">Biblioteca del Congreso · luz rasante</a> (sin fecha): una sola luz, desde arriba o la izquierda de la imagen, y «nunca cambies el ángulo de las luces» en una serie. No da grados: de sus alturas salen unos 16° y 38°.</li>
<li>Búsquedas de hoy: «AI image text rendering benchmark» y «raking light embossed text». El conector de Canva volvió a fallar (sin jobId), así que las imágenes son renders de Blender 5.3 (Cycles, CPU).</li></ul>"""
def pagina(titulo, desc, cuerpo, js=''):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title><meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>{cuerpo}<script>{js}</script></body></html>"""

# ---------- Pieza 1: relieve ----------
NOMBRES = {'cenital': 'Cenital (90°)', '45': '45°', '20': '20°', '08': 'Rasante 8°', '20-relleno': '20° + relleno opuesto', '12-lejos': '12° lejana', '12-lejos-frontal': '12° lejana + tarjeta frontal'}
imgs = {k: uri('disco-%s.png' % k, crop=(150, 180, 1050, 780), w=900) for k in NOMBRES}
filas = ''.join(f"<tr><td>{NOMBRES[k]}</td><td class='n'><code>{R[k]['ocr'] or '—'}</code></td><td class='n {'ok' if R[k]['acierto']>=95 else 'mal' if R[k]['acierto']<70 else 'reg'}'>{R[k]['acierto']} %</td><td class='n {'ok' if R[k]['caida']<1.5 else 'mal'}'>×{str(R[k]['caida']).replace('.',',')}</td></tr>" for k in NOMBRES)
botones = ''.join(f'<button type="button" data-k="{k}" aria-pressed="{str(k=="cenital").lower()}">{NOMBRES[k]}</button>' for k in NOMBRES)
datos = json.dumps({k: dict(src=imgs[k], **R[k]) for k in NOMBRES}, ensure_ascii=False)
c1 = f"""<header class="band"><div class="wrap"><p class="kicker">IA Visual · Maratón 2026-12-12 · Bloque 2 · Texto dentro de la imagen</p>
<h1>Texto grabado: lo escribe la luz</h1>
<p class="lead">La marca <code>MIN TH 22 MM</code> de un disco de freno es del mismo hierro que el disco: no tiene color propio. Solo se lee si la luz le saca sombra. Siete luces sobre el mismo render, con el OCR de juez.</p></div></header>
<section class="band"><div class="wrap"><h2>Idea clave</h2>
<p class="lead">El texto en relieve no se «pide», se <strong>ilumina</strong>. Con luz cenital el OCR no lee nada (0 %). La rasante lo lee, pero oscurece media pieza. Lo que gana es <strong>rasante + tarjeta frontal</strong>: 100 % de acierto y la luz casi pareja a lo ancho (×{str(R['12-lejos-frontal']['caida']).replace('.',',')}).</p>
<div class="sel" role="group" aria-label="Elige la luz">{botones}</div>
<div class="dos"><div class="vis"><img id="v" src="{imgs['cenital']}" alt="Detalle del disco de freno con la marca en relieve bajo la luz elegida"></div>
<div class="card"><h3 id="vn">Cenital (90°)</h3><p class="peq">Lo que lee el OCR (tesseract)</p><p><code id="vo"></code></p>
<p class="peq">Acierto</p><div class="barra"><i id="vb"></i></div><p id="va" style="margin-top:6px"></p>
<p class="peq">Caída de luz a lo ancho de la etiqueta (izquierda / derecha)</p><p id="vc"></p></div></div>
<div class="scroll"><table><thead><tr><th>Luz</th><th>OCR</th><th>Acierto</th><th>Caída</th></tr></thead><tbody>{filas}</tbody></table></div>
<div class="aviso">Sorpresa: el <strong>relleno desde el lado opuesto</strong> empareja la luz (×{str(R['20-relleno']['caida']).replace('.',',')}) pero da a cada letra dos sombras y el OCR baja al {R['20-relleno']['acierto']} %. Alejar la luz no arregla la caída (×{str(R['12-lejos']['caida']).replace('.',',')}): la sombra la echa la propia campana del disco. La tarjeta desde la cámara rellena sin crear una segunda sombra.</div>
</div></section>
<section class="band"><div class="wrap"><h2>Técnica</h2><ol>
<li><strong>Una luz dura y baja</strong> (8–20° sobre la superficie), perpendicular a la línea de texto: las letras corren en horizontal, la luz entra por un lado.</li>
<li><strong>Relleno sin sombra propia</strong>: una tarjeta grande y suave desde el eje de la cámara al 25 %, nunca una segunda luz enfrente.</li>
<li><strong>Mismo ángulo en toda la serie</strong> (regla de la Biblioteca del Congreso): si cambias la luz entre fotos, el relieve «cambia» y el catálogo deja de ser coherente.</li>
<li><strong>Mide con OCR</strong> antes de publicar: si una máquina no lo lee a ese tamaño, una persona en el móvil tampoco.</li>
<li>En IA: pide la luz con grados y dirección, y comprueba el texto letra a letra; si falla, el texto va en edición, no en otra tirada.</li></ol></div></section>
<section class="band"><div class="wrap"><h2>3 prompts de director</h2><div class="tres">
<div class="card"><span class="modelo">Nano Banana Pro</span><pre>Macro product photo, used cast-iron brake disc on a dark workshop bench. Raised cast lettering on the friction ring reads exactly "MIN TH 22 MM" — same metal as the disc, no paint.
Key light: one hard small source at 12° above the surface, entering from frame left, perpendicular to the text line.
Fill: large soft card from camera axis at 25 %, no second shadow.
100 mm, f/8, focus on the lettering. Light rust bloom, machining marks. No logos, no brand names.</pre></div>
<div class="card"><span class="modelo">GPT Image 2 · edición</span><pre>Change: only the lighting on the lettering area — make the key light lower (about 12°) from the left so each raised letter casts a short shadow to the right.
Preserve: framing, disc shape, rust, bench, the exact text "MIN TH 22 MM" letter for letter.
Constraints: no second shadow on the letters, no added text, no logo.</pre></div>
<div class="card"><span class="modelo">FLUX.2 [pro]</span><pre>Technical close-up for a car-repair guide: brake disc minimum-thickness marking "MIN TH 22 MM" cast in relief, raking light from left at low angle, soft frontal fill, neutral grey, real cast-iron grain, shallow depth of field falling off behind the text, documentary not glossy CGI.</pre></div>
</div></div></section>
<section class="band"><div class="wrap"><div class="dos">
<div class="card"><h2>Ejercicio (15 min)</h2><ol>
<li>Coge cualquier pieza con letras en relieve (una llave, una moneda, el tapón del aceite).</li>
<li>Haz tres fotos con el móvil: linterna desde arriba, linterna casi tumbada desde un lado, y lo mismo con un folio blanco junto al móvil como tarjeta.</li>
<li>Pásalas por Google Lens (traducir texto) y apunta cuál lee entera.</li>
<li>Escribe el prompt de la ganadora con grados y dirección.</li></ol></div>
<div class="card"><h2>Aprendizajes</h2><ul class="limpia">
<li>Cenital = texto invisible (0 %). 45° = media frase (62 %).</li>
<li>Más baja no siempre es mejor: a 8° el OCR sube (82 %) pero la pieza se cae a negro (×{str(R['08']['caida']).replace('.',',')}).</li>
<li>Rellenar con una segunda luz enfrente estropea el texto; con una tarjeta frontal, no (100 %).</li>
<li>Los modelos de élite ya escriben frases exactas; el problema de la marca en relieve no es de ortografía, es de luz.</li></ul>
<h2 style="margin-top:20px">Qué mejorar</h2><ul class="limpia">
<li>El disco sale demasiado liso: falta un mapa de mecanizado y óxido real (aspecto algo plástico).</li>
<li>Probar con la marca en la campana (curva), que es donde suele ir.</li>
<li>Repetir con imágenes de IA reales cuando Canva vuelva a generar, midiendo el mismo OCR.</li></ul></div></div></div></section>
<section class="band"><div class="wrap"><h2>Fuentes</h2>{FUENTES}
<p class="peq">Escena, luces y medidas: <code>img/m11-relieve.py</code> y <code>img/m11-medir.py</code> en el respaldo.</p></div></section>"""
j1 = f"""const D={datos};const N={json.dumps(NOMBRES, ensure_ascii=False)};
function pon(k){{const d=D[k];document.getElementById('v').src=d.src;document.getElementById('vn').textContent=N[k];
document.getElementById('vo').textContent=d.ocr||'(nada)';document.getElementById('vb').style.width=d.acierto+'%';
document.getElementById('va').textContent=d.acierto+' % de acierto';document.getElementById('vc').textContent='×'+String(d.caida).replace('.',',')+(d.caida<1.5?' · pareja':' · se oscurece un lado');
document.querySelectorAll('.sel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===k))}}
document.querySelectorAll('.sel button').forEach(b=>b.addEventListener('click',()=>pon(b.dataset.k)));pon('cenital');"""
open(os.path.join(M, '2026-12-12_bloque-2_texto-grabado.html'), 'w').write(pagina('Texto grabado y luz', 'Marca en relieve de un disco de freno bajo siete luces, con OCR como juez.', c1, j1))

# ---------- Pieza 2: rótulo ----------
cr = (480, 60, 1400, 520)
A, Bi, F0 = uri('rotulo-ingenuo.png', crop=cr), uri('rotulo-integrado.png', crop=cr), uri('fachada.png', w=1200)
G = uri('rotulo-integrado.png', w=1200)
c2 = f"""<header class="band"><div class="wrap"><p class="kicker">IA Visual · Maratón 2026-12-12 · Bloque 2 · Texto dentro de la imagen</p>
<h1>El rótulo se pega, no se pide</h1>
<p class="lead">Cabecera 16:9 para la web de Natural Life RP: el taller de Rita con su letrero. El texto exacto no se le pide al modelo: se pega luego. Pero si lo pegas mal, se nota a la legua. Dos formas de pegarlo, medidas.</p></div></header>
<section class="band"><div class="wrap"><h2>Idea clave</h2>
<p class="lead">Las dos versiones se leen igual de bien (OCR {Q['ingenuo']['acierto']} % y {Q['integrado']['acierto']} %). La diferencia es otra: la pegada recta va a <strong>0°</strong> mientras el letrero cae a <strong>{str(Q['angulo_borde_sup']).replace('.',',')}°</strong>, y su color es plano (caída ×{str(Q['ingenuo']['caida']).replace('.',',')}) cuando la farola oscurece el letrero ×{str(Q['letrero_caida']).replace('.',',')}. La integrada sigue la perspectiva y la luz (×{str(Q['integrado']['caida']).replace('.',',')}).</p>
<div class="sel" role="group" aria-label="Elige versión"><button type="button" data-v="i" aria-pressed="true">Pegado recto</button><button type="button" data-v="b" aria-pressed="false">Integrado</button></div>
<div class="vis"><img id="r" src="{A}" alt="Detalle del letrero del taller con el texto pegado"></div>
<div class="scroll"><table><thead><tr><th></th><th>OCR</th><th>Inclinación</th><th>Caída de luz izq./der.</th></tr></thead><tbody>
<tr><td>Letrero vacío (referencia)</td><td>—</td><td class="n">{str(Q['angulo_borde_sup']).replace('.',',')}° / {str(Q['angulo_borde_inf']).replace('.',',')}°</td><td class="n">×{str(Q['letrero_caida']).replace('.',',')}</td></tr>
<tr><td>Pegado recto</td><td class="n"><code>{Q['ingenuo']['ocr']}</code></td><td class="n mal">0°</td><td class="n mal">×{str(Q['ingenuo']['caida']).replace('.',',')}</td></tr>
<tr><td>Integrado</td><td class="n"><code>{Q['integrado']['ocr']}</code></td><td class="n ok">sigue el borde</td><td class="n ok">×{str(Q['integrado']['caida']).replace('.',',')}</td></tr></tbody></table></div>
<p class="peq">El OCR confunde el punto medio «·» con «-» o «*» en las dos: es el punto más frágil del rótulo, no un fallo del pegado.</p></div></section>
<section class="band"><div class="wrap"><h2>La cabecera completa</h2><div class="dos">
<figure style="margin:0"><div class="vis"><img src="{F0}" alt="Fachada del taller con el letrero vacío"></div><figcaption class="peq">1 · Render con el letrero vacío (pide así la imagen a la IA: «blank sign»).</figcaption></figure>
<figure style="margin:0"><div class="vis"><img src="{G}" alt="Fachada del taller con el rótulo TALLER RITA · GRÚAS 24 H integrado"></div><figcaption class="peq">2 · Texto pegado con 4 esquinas, la luz del render y grano.</figcaption></figure></div></div></section>
<section class="band"><div class="wrap"><h2>Técnica (cuatro pasos)</h2><ol>
<li><strong>Pide el letrero en blanco.</strong> Los modelos buenos escriben bien, pero el nombre del servidor, horarios y precios deben poder cambiarse sin re-generar.</li>
<li><strong>Cuatro esquinas → homografía.</strong> Marca las esquinas del letrero y deforma el texto a ese cuadrilátero (en Photoshop: Edición › Transformar › Distorsionar; en Canva no hay perspectiva libre: usa Photopea gratis).</li>
<li><strong>Multiplica por la luz.</strong> El texto no tiene color propio en la foto: es su pintura × la luz que recibe ese trozo de letrero. En capas: modo Multiplicar sobre el letrero, no color plano.</li>
<li><strong>Iguala la cámara.</strong> Desenfoque de 0,5–1 px y el mismo grano que la escena. Un texto más nítido que su fondo delata el pegote.</li></ol></div></section>
<section class="band"><div class="wrap"><h2>3 prompts de director</h2><div class="tres">
<div class="card"><span class="modelo">Nano Banana Pro · placa</span><pre>16:9 street-level photo at blue hour, small tow-truck workshop facade in a Spanish town, closed grey roller shutter, long cream-painted sign above it that is completely BLANK — no letters, no logo.
Seen at a 35° angle from the right. Warm sodium streetlight from upper left, falloff across the sign.
Real plaster texture, slight grime, 28 mm, f/4, ISO 1600 grain.</pre></div>
<div class="card"><span class="modelo">GPT Image 2 · edición</span><pre>Change: paint the text "TALLER RITA · GRÚAS 24 H" on the blank sign, dark navy sign-writer paint, centred, filling 85 % of the width.
Preserve: everything else, including the streetlight falloff across the sign.
Constraints: the text follows the sign's perspective and gets darker towards the right exactly like the sign; no extra words.</pre></div>
<div class="card"><span class="modelo">Ideogram 3.0 · alternativa</span><pre>Hand-painted shop sign reading "TALLER RITA · GRÚAS 24 H", navy on cream, slightly weathered, photographed at an angle at night under a warm streetlight, realistic.</pre><p class="peq">Ideogram puntúa 4,71/5 en IMG.LY: úsalo para tantear estilos de rotulista, no para la versión final.</p></div>
</div></div></section>
<section class="band"><div class="wrap"><div class="dos">
<div class="card"><h2>Ejercicio (20 min)</h2><ol>
<li>Haz una foto con el móvil a cualquier cartel en ángulo (un buzón, una placa).</li>
<li>En Photopea, pon encima un texto tuyo y deforma sus 4 esquinas hasta encajarlo.</li>
<li>Pon la capa de texto en Multiplicar y añade Ruido al 2 %.</li>
<li>Enséñala sin decir nada: ¿alguien nota que está pegado?</li></ol></div>
<div class="card"><h2>Aprendizajes</h2><ul class="limpia">
<li>Legible no es creíble: el OCR dio igual a las dos versiones.</li>
<li>Lo que delata un texto pegado es el ángulo (0° frente a {str(Q['angulo_borde_sup']).replace('.',',')}°) y el color sin luz.</li>
<li>Pedir el letrero vacío deja el texto editable para siempre.</li>
<li>El punto medio «·» es el signo que peor se lee: valora un guion o dos líneas.</li></ul>
<h2 style="margin-top:20px">Qué mejorar</h2><ul class="limpia">
<li>La fachada es una maqueta lisa: necesita grietas, cables y suciedad para no parecer 3D.</li>
<li>Falta el reflejo especular de la farola encima de las letras (la pintura brilla un poco).</li>
<li>Repetir el flujo sobre una imagen de IA de verdad cuando Canva funcione.</li></ul></div></div></div></section>
<section class="band"><div class="wrap"><h2>Fuentes</h2>{FUENTES}
<p class="peq">Escena y pegado: <code>img/m11-rotulo.py</code> y <code>img/m11-pegar.py</code> en el respaldo.</p></div></section>"""
j2 = f"""const S={{i:{json.dumps(A)},b:{json.dumps(Bi)}}};document.querySelectorAll('.sel button').forEach(b=>b.addEventListener('click',()=>{{document.getElementById('r').src=S[b.dataset.v];document.querySelectorAll('.sel button').forEach(x=>x.setAttribute('aria-pressed',x===b))}}));"""
open(os.path.join(M, '2026-12-12_bloque-2_rotulo-pegado.html'), 'w').write(pagina('El rótulo se pega', 'Cabecera 16:9 de Natural Life RP: texto pegado en perspectiva y con la luz de la escena.', c2, j2))
print('ok')
