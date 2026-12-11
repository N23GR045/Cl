# Maratón IA Visual 2026-12-11 · Bloque 3 — genera las dos piezas HTML (retoque por zonas y pila anti-plástico)
import json, base64, io, os, html
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, 'm8'); OUT = os.path.join(H, '..')
src = open(os.path.join(H, 'm7-generar.py')).read()
exec(src[src.index('CSS = """'):src.index('FUENTES = [')])        # CSS y HEAD comunes de la maratón
e = html.escape
def b64(p, w=520, q=84, caja=None):
    im = Image.open(os.path.join(M, p)).convert('RGB')
    if caja: im = im.crop(caja)
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    bio = io.BytesIO(); im.save(bio, 'JPEG', quality=q); return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()
med = json.load(open(os.path.join(M, 'medidas.json')))
FUENTES = [
 ('Adobe — Apply Masking for local adjustments (Lightroom)', 'https://helpx.adobe.com/lightroom/desktop/edit-photos/masking.html', 'actualizado 10-11-2026', '«A graduated filter temperature effect can improve images captured in mixed-lighting conditions.»'),
 ('Skylum — How To Edit an AI-Generated Photo For The Most Natural Result', 'https://blog.skylum.com/how-to-edit-an-ai-generated-photo-for-the-most-natural-result/', 'modificado 5-11-2026, fabricante', '«To eliminate the “extreme airbrushing” and oily effect on faces, introduce fine photographic Grain.»'),
 ('Adobe Learn — Precision-edit a photo with Generative Fill in Photoshop', 'https://www.adobe.com/learn/photoshop/web/firefly-designers-generative-fill', '11-9-2026, más de 30 días', '«Flip the light source and add a rim light so the subject matches the background\'s lighting direction.»'),
 ('Fstoppers — Manual vs. AI Retouching: What Happens When You Zoom In', 'https://fstoppers.com/education/manual-vs-ai-retouching-what-happens-when-zoom-902483', '20-5-2026, antigua', '«the skin texture looks synthetic, the pores disappear»'),
 ('Retouch4me — Why Retouched Skin Looks Fake And How To Avoid It', 'https://retouch4.me/blog/why-retouched-skin-looks-fake-and-how-to-avoid-it', 'sin fecha, fabricante', '«Run tools at 60–70%, not 100%. Less is almost always more.»'),
]
def fuentes():
    return '<ul class="limpia">' + ''.join(f'<li><a href="{u}">{t}</a> ({f}): {q}</li>' for t, u, f, q in FUENTES) + '</ul>'
def prompts(lista):
    return '<div class="tres" style="margin-top:18px">' + ''.join(
        f"<div class='card'><span class='modelo'>{e(m)}</span><h3 style='margin-top:10px'>{e(t)}</h3><p class='peq'>{e(d)}</p><pre>{e(p)}</pre></div>" for m, t, d, p in lista) + '</div>'
def cls(v): return 'ok' if v < 5 else ('reg' if v < 10 else 'mal')
def n(v): return str(v).replace('.', ',')
EXTRA = """
.mapas{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:12px}.mapas figure{margin:0}.mapas img{width:100%;border-radius:8px;display:block}
.mapas figcaption{font-size:13px;color:var(--mute);margin-top:4px}
.zoom{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}@media(min-width:820px){.zoom{grid-template-columns:repeat(4,minmax(0,1fr))}}
.zoom figure{margin:0}.zoom img{width:100%;border-radius:8px;display:block;image-rendering:pixelated}.zoom figcaption{font-size:13px;color:var(--mute);margin-top:4px}
.aviso{border-left:3px solid var(--acc);padding:10px 14px;background:#1f1c14;border-radius:0 10px 10px 0;margin-top:14px}
"""
CSS2 = CSS + EXTRA
TIT1 = 'IA Visual · Maratón 2026-12-11 · Bloque 3 — Retoque por zonas con luz mezclada'
TIT2 = 'IA Visual · Maratón 2026-12-11 · Bloque 3 — Pila anti-plástico al 65 %'

# ---------------- PIEZA A: retoque por zonas ----------------
MET = [('bruto', 'escena.png', 'Bruto'), ('A · global, 1 carta', 'A-global.png', 'A · Global'), ('B · 2 cartas + degradado', 'B-degradado.png', 'B · Degradado'),
       ('C · 2 cartas + rango de color', 'C-rango.png', 'C · Rango de color'), ('D · degradado + radial en la cabeza', 'D-degradado-radial.png', 'D · + Radial')]
img = {k: b64(f, 560) for k, f, _ in MET}; neutra = b64('neutra.png', 560)
mapas = [(b64('w-degradado.png', 300), 'B · degradado lineal'), (b64('w-rango.png', 300), 'C · rango de color'), (b64('w-radial.png', 300), 'D · degradado + radial')]
filas = ''.join(f"<tr><td>{e(k)}</td><td class='n {cls(v['mono']['de'])}'>{n(v['mono']['de'])}</td><td class='n'>{n(v['mono']['dtono'])}°</td>"
                f"<td class='n {cls(v['mono_izq_der'])}'>{n(v['mono_izq_der'])}</td><td class='n {cls(v['panuelo']['de'])}'>{n(v['panuelo']['de'])}</td></tr>" for k, v in med['metodos'].items())
ca = med['cartas']
NOTAS = {'bruto': 'Tal cual sale: lado de la farola naranja, lado del escaparate azul. Mono ΔE 10,1 frente a la luz neutra.',
         'A · global, 1 carta': 'Una sola carta (la de la farola) aplicada a toda la imagen: arregla la izquierda y hunde la derecha en azul. Peor que no tocar: ΔE 11,8.',
         'B · 2 cartas + degradado': 'Dos cartas y un degradado lineal entre ellas, como el filtro graduado de Lightroom: mono ΔE 1,8 y tono a 1°. Aprobado.',
         'C · 2 cartas + rango de color': 'La máscara sale del color de cada píxel: confunde «ropa cálida» con «luz cálida» y deja el mono en ΔE 7,3.',
         'D · degradado + radial en la cabeza': 'Un radial cálido sobre la cabeza no salva el pañuelo (15,8): el rojo está quemado en el 61 % de sus píxeles. Lo quemado no se corrige.'}
PA = [
 ('GPT Image (generación)', 'Generar con la corrección en mente', 'Pide la carta gris y las luces altas protegidas desde el principio: luego todo es medible.',
  "Night street, editorial photo, 4:5. A tow-truck mechanic in olive-green overalls and a mustard-yellow headband stands between two light sources: "
  "a sodium street lamp on the left (warm orange) and a shop window on the right (cool blue). Two small matte 18% grey cards lean on crates, one on each side, "
  "facing camera. Protect highlights: nothing clips, the headband keeps visible fabric texture. Wet asphalt, light mist, 50 mm, f/2, ISO 1600, fine grain. "
  "No text, no logos, no brand names."),
 ('Nano Banana Pro (edición)', 'Igualar la luz sin re-generar', 'Change / Preserve / Constraints: solo cambia la luz, no la ropa ni la cara.',
  "Change: neutralise the colour cast on the person only, so the overalls read as the same olive green (#4A5226 under neutral light) on both sides of the body.\n"
  "Preserve: the scene lighting on the street, the person's face, pose, outfit shapes, the headband, every background element and the framing.\n"
  "Constraints: do not repaint the background; do not change saturation of the headband; keep the existing grain; no text."),
 ('Photoshop · Relleno generativo (Firefly)', 'Rehacer solo lo quemado', 'Selecciona el pañuelo quemado y pide textura nueva; el resto queda intacto.',
  "Selection: the headband only.\nPrompt: mustard-yellow cotton headband with a soft woven texture and subtle folds, lit warm from the upper left, "
  "no blown highlights, matching the surrounding grain.\n(Ajusta a 2–3 variantes y elige la que conserve el nudo de la nuca.)"),
]
A_HTML = HEAD.format(t=TIT1, css=CSS2) + f"""
<header class="band"><div class="wrap fade">
<div class="kicker">Maratón IA Visual · 11 dic 2026 · Bloque 3 de 4 · Retoque con Adobe (método Lightroom)</div>
<h1>Dos luces, dos cartas, un degradado</h1>
<p class="lead">El bloque 2 dejó una deuda: en la calle de noche la carta gris no bastaba (ΔE 11,4). Hoy Rita lleva dos cartas, una en la zona de la farola y otra en la del escaparate. Probamos cuatro formas de corregir y medimos el mono y el pañuelo contra la misma escena con luz blanca.</p>
<div class="sel" role="group" aria-label="Método">{''.join(f'<button type="button" aria-pressed="{str(i==2).lower()}" data-m="{e(k)}">{e(t)}</button>' for i, (k, _, t) in enumerate(MET))}</div>
<div class="comp" id="comp"><img id="ib" alt="Escena con luz neutra (referencia)"><img id="ic" class="top" alt="Escena corregida con el método elegido"><span class="raya"></span><span class="et i">Luz neutra</span><span class="et d" id="etd"></span></div>
<input type="range" id="rg" min="0" max="100" value="50" aria-label="Comparar con la luz neutra">
<p class="peq" id="nota" style="text-align:center;margin-top:8px" aria-live="polite"></p>
</div></header>
<section class="band"><div class="wrap dos">
<div><h2>Las medidas</h2><p>ΔE2000 frente a la escena con luz neutra (menos de 5: «la misma prenda»). «Izq./dcha.» es la diferencia entre las dos mitades del mono: si es alta, la prenda parece de dos colores.</p>
<div class="scroll"><table><thead><tr><th>Método</th><th>Mono ΔE</th><th>Desvío de tono</th><th>Izq./dcha.</th><th>Pañuelo ΔE</th></tr></thead><tbody>{filas}</tbody></table></div>
<p class="peq" style="margin-top:10px">Cartas en bruto: cálida RGB {ca['calida']}, fría {ca['fria']}; objetivo {ca['objetivo']}.</p></div>
<div><h2>Las máscaras</h2><p>Amarillo = «aquí manda la farola», azul = «aquí manda el escaparate». Es lo que pintarías en Lightroom con el degradado, la máscara de rango o el pincel.</p>
<div class="mapas">{''.join(f'<figure><img src="{s}" alt="Máscara {e(t)}"><figcaption>{e(t)}</figcaption></figure>' for s, t in mapas)}</div>
<div class="aviso"><strong>El hallazgo:</strong> el degradado arregla el mono (10,1 → 1,8) pero <strong>ningún método salva el pañuelo</strong>. En bruto, el 61 % de sus píxeles tiene el rojo quemado a 255: esa información no existe y el balance de blancos la convierte en verde. Lo quemado se protege al generar o se rehace con relleno generativo.</div></div>
</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Idea clave</h2><p>Con luz mezclada no hay «un» balance de blancos: hay uno por zona. Mide cada luz con su propia referencia gris y mezcla las correcciones con una máscara <strong>geométrica</strong> (degradado, radial). La máscara por color parece más lista, pero confunde el color de la ropa con el de la luz.</p></div>
<div><h2>Técnica en Lightroom / Adobe, paso a paso</h2><ol class="pasos"><li>Cuentagotas de balance en la carta de la farola: anota temperatura y matiz.</li><li>Lo mismo en la carta del escaparate.</li><li>Ajuste global con la primera; máscara de degradado lineal desde el lado del escaparate con la diferencia de temperatura y matiz.</li><li>Mira el desvío de tono de la prenda principal: menos de 10°.</li><li>Lo quemado (pañuelo) no se toca con sliders: Photoshop, selección + Relleno generativo.</li></ol></div>
</div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2>{prompts(PA)}</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Revisión de las imágenes</h2><ul class="limpia"><li><strong>Manos y ojos:</strong> maqueta 3D; manos simplificadas, ojos de punto. Sin dedos que contar.</li><li><strong>Texto, marcas y logos:</strong> ninguno.</li><li><strong>Aspecto plástico:</strong> sí, render limpio; la pieza hermana lo trata.</li><li><strong>Primera tanda:</strong> salió sobreexpuesta (cartas a 255) y la luz azul no llegaba a la carta derecha; se bajó la exposición 1,6 pasos y se movió la luz.</li><li><strong>Halo en C:</strong> la máscara de rango deja un borde azulado alrededor de la figura; se ve en el comparador.</li></ul></div>
<div><h2>Ejercicio (15 min)</h2><ol class="pasos"><li>Busca una foto tuya con dos luces (cocina con fluorescente + ventana).</li><li>En Lightroom móvil: balance global con algo blanco de un lado; degradado con el balance del otro.</li><li>Compara una prenda en las dos mitades con el cuentagotas: ¿mismo tono?</li></ol>
<h2 style="margin-top:22px">Aprendizajes</h2><ul class="limpia"><li>Una carta para toda la imagen con luz mezclada es peor que no corregir (11,8 frente a 10,1).</li><li>Dos cartas + degradado: ΔE 1,8. La máscara geométrica gana a la de color.</li><li>Los colores saturados se queman antes y el retoque no los recupera.</li></ul>
<h2 style="margin-top:22px">Qué mejorar</h2><ul class="limpia"><li>Repetir con la subida a Adobe cuando la red lo permita (hoy bloqueada) y con imagen de IA real (Canva sigue sin devolver jobId).</li><li>Rehacer el pañuelo con una exposición protegida y medir si baja de 5.</li><li>Probar la máscara de sujeto + degradado combinadas.</li></ul></div>
</div></section>
<section class="band"><div class="wrap"><h2>Fuentes (búsqueda de hoy)</h2>{fuentes()}<p class="peq" style="margin-top:12px">Pieza hermana: «Pila anti-plástico al 65 %». Scripts y medidas en el respaldo (<code>img/m8-*</code>).</p></div></section>
<script>
const I={json.dumps(img)}, N={json.dumps(neutra)}, T={json.dumps({k: t for k, _, t in MET})}, NO={json.dumps(NOTAS, ensure_ascii=False)};
const c=document.getElementById('comp'), ib=document.getElementById('ib'), ic=document.getElementById('ic'), rg=document.getElementById('rg');
ib.src=N;
function ver(k){{ic.src=I[k];document.getElementById('etd').textContent=T[k];document.getElementById('nota').textContent=NO[k];
 document.querySelectorAll('.sel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===k));}}
document.querySelectorAll('.sel button').forEach(b=>b.addEventListener('click',()=>ver(b.dataset.m)));
rg.addEventListener('input',()=>c.style.setProperty('--x',rg.value+'%'));
function arr(ev){{const r=c.getBoundingClientRect();const v=Math.max(0,Math.min(100,(ev.clientX-r.left)/r.width*100));rg.value=v;c.style.setProperty('--x',v+'%');}}
c.addEventListener('pointerdown',ev=>{{c.setPointerCapture(ev.pointerId);arr(ev);c.onpointermove=arr}});c.addEventListener('pointerup',()=>c.onpointermove=null);
ver('B · 2 cartas + degradado');
</script></body></html>"""
open(os.path.join(OUT, '2026-12-11_bloque-3_retoque-por-zonas.html'), 'w').write(A_HTML)

# ---------------- PIEZA B: pila anti-plástico ----------------
P = list(med['pila'].items())
caja = (250, 230, 470, 450)   # recorte del torso y el suelo para ver el grano
full = {i: b64(f'pila-{i}.jpg', 560) for i in range(4)}
zoom = [(b64(f'pila-{i}.jpg', 300, 90, caja), k) for i, (k, _) in enumerate(P)]
fil = ''.join(f"<tr><td>{e(k)}</td><td class='n'>{n(v['sombras'])}</td><td class='n'>{n(v['luces'])}</td><td class='n'>{n(v['mono'])}</td></tr>" for k, v in P)
NOT2 = ['Render limpio con eliminación de ruido: sombras lisas como plástico (detalle 3,1).', 'El error típico: suavizar al 100 %. El detalle cae a 0,8 en sombras: cera.',
        'Grano que crece en las sombras, como un sensor a ISO alto: las sombras pasan de 3,1 a 4,4 sin tocar las luces.', 'Textura local + luces y sombras pintadas, todo al 65 %, y el grano encima. Es la versión final.']
PB = [
 ('Nano Banana Pro (edición)', 'Quitar el brillo de cera sin re-generar', 'Pide textura, no «mejor calidad»: lo segundo suaviza más.',
  "Change: add fine photographic film grain (ISO 1600 look), stronger in the shadows than in the highlights, and restore fabric weave texture on the overalls.\n"
  "Preserve: composition, colours, lighting, the person's face and outfit, every object.\n"
  "Constraints: no smoothing, no sharpening halos, no added objects, no text."),
 ('FLUX.1 Kontext', 'Igualar el grano entre zonas', 'Las imágenes de IA suelen tener sombras sin ruido y luces con ruido: al revés que una cámara.',
  "Make the noise pattern physically consistent: shadows slightly noisier than midtones, highlights clean. Keep everything else identical: "
  "same framing, same colours, same subject, same background."),
 ('Midjourney v7 (generación)', 'Pedir el acabado desde el principio', 'El acabado de cámara se describe con datos técnicos, no con adjetivos.',
  "night street portrait of a tow-truck mechanic in olive overalls and a mustard headband, sodium lamp left, blue shop window right, "
  "shot on a full-frame camera, 50mm f/2, ISO 1600, visible luminance grain, fabric weave texture, unretouched, no logos, no text --ar 4:5 --style raw"),
]
B_HTML = HEAD.format(t=TIT2, css=CSS2) + f"""
<header class="band"><div class="wrap fade">
<div class="kicker">Maratón IA Visual · 11 dic 2026 · Bloque 3 de 4 · De-slop en el retoque</div>
<h1>Menos es más: la pila al 65 %</h1>
<p class="lead">Partimos de la escena de noche ya corregida por zonas (método D). Es un render limpio: sin grano, sombras de cera. Cuatro pasos de retoque y una medida simple, la cantidad de detalle fino (desviación del paso alto), en sombras, luces y el mono.</p>
<div class="sel" role="group" aria-label="Paso de la pila">{''.join(f'<button type="button" aria-pressed="{str(i==3).lower()}" data-p="{i}">{e(t)}</button>' for i, t in enumerate(['0 · Limpio', '1 · Suavizado 100 %', '2 · Grano', '3 · Pila al 65 %']))}</div>
<div class="comp" id="comp"><img id="ib" alt="Render limpio"><img id="ic" class="top" alt="Paso de retoque elegido"><span class="raya"></span><span class="et i">Render limpio</span><span class="et d" id="etd"></span></div>
<input type="range" id="rg" min="0" max="100" value="50" aria-label="Comparar con el render limpio">
<p class="peq" id="nota" style="text-align:center;margin-top:8px" aria-live="polite"></p>
</div></header>
<section class="band"><div class="wrap"><h2>A 100 % de zoom</h2><p>Recorte del torso y el suelo. Aquí es donde se decide si algo parece foto o plástico.</p>
<div class="zoom">{''.join(f'<figure><img src="{s}" alt="Detalle: {e(k)}"><figcaption>{e(k)}</figcaption></figure>' for s, k in zoom)}</div></div></section>
<section class="band"><div class="wrap dos">
<div><h2>Las medidas</h2><p>Detalle fino (desviación del paso alto, en niveles de 0 a 255). En una cámara real, las sombras tienen <em>más</em> ruido que los tonos medios.</p>
<div class="scroll"><table><thead><tr><th>Paso</th><th>Sombras</th><th>Luces</th><th>Mono</th></tr></thead><tbody>{fil}</tbody></table></div></div>
<div><h2>Lo que dicen los números</h2><ul class="limpia"><li><strong>Suavizar al 100 % mata el detalle:</strong> sombras 3,1 → 0,8 y mono 8,6 → 2,0. Es la «piel de cera» de las fuentes.</li><li><strong>El grano por tono solo toca las sombras:</strong> 3,1 → 4,4 y las luces se quedan casi igual (16,9 → 16,9). Así lo haría un sensor.</li><li><strong>La pila al 65 %</strong> sube el mono a 11,4 sin halos visibles: textura de tela sin parecer «afilado».</li></ul></div>
</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Idea clave</h2><p>El aspecto plástico no es falta de nitidez: es <strong>falta de ruido coherente</strong>. Las imágenes de IA y los renders salen limpios donde una cámara sería ruidosa. Se arregla añadiendo grano que dependa del tono y textura local, siempre por debajo del 100 %.</p></div>
<div><h2>Técnica en Lightroom / Photoshop</h2><ol class="pasos"><li>Nada de «Suavizar piel» global. Si hace falta, pincel y al 60–70 %.</li><li>Textura +15 a +25 en la prenda (máscara de sujeto), no en el cielo.</li><li>Luces y sombras (dodge &amp; burn) en capa aparte, opacidad 65 %.</li><li>Grano al final: cantidad 15–25, tamaño 20–30, aspereza 50. Mira a 100 %.</li><li>Prueba de fuego: ¿las sombras tienen más grano que las luces?</li></ol></div>
</div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2>{prompts(PB)}</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Revisión de las imágenes</h2><ul class="limpia"><li><strong>Manos y ojos:</strong> maqueta; nada que contar.</li><li><strong>Texto, marcas y logos:</strong> ninguno.</li><li><strong>Aspecto plástico:</strong> es el tema: el paso 3 lo reduce, pero la geometría sigue siendo de maqueta.</li><li><strong>Halo:</strong> la textura local (paso alto a 6 px) deja un borde fino en la silueta; al 65 % no se nota a tamaño normal.</li></ul></div>
<div><h2>Ejercicio (10 min)</h2><ol class="pasos"><li>Coge una imagen de IA tuya y amplía al 100 % una sombra y una luz.</li><li>Si la sombra está más limpia que la luz, añade grano (Lightroom, panel Efectos).</li><li>Exporta dos versiones, 100 % y 65 %, y enséñaselas a alguien sin decir cuál es cuál.</li></ol>
<h2 style="margin-top:22px">Aprendizajes</h2><ul class="limpia"><li>El suavizado global es lo que más «huele a IA».</li><li>El grano debe crecer en las sombras.</li><li>65 % es mejor punto de partida que 100 %.</li></ul>
<h2 style="margin-top:22px">Qué mejorar</h2><ul class="limpia"><li>Medir la pila sobre una imagen de IA real con piel.</li><li>Hacer el grano con estructura de cristal (no solo gaussiano).</li><li>Comparar con el grano de Lightroom cuando la subida a Adobe funcione.</li></ul></div>
</div></section>
<section class="band"><div class="wrap"><h2>Fuentes (búsqueda de hoy)</h2>{fuentes()}<p class="peq" style="margin-top:12px">Pieza hermana: «Retoque por zonas con luz mezclada». Scripts y medidas en el respaldo (<code>img/m8-*</code>).</p></div></section>
<script>
const F={json.dumps(full)}, NT={json.dumps(NOT2, ensure_ascii=False)}, TT={json.dumps([k for k, _ in P], ensure_ascii=False)};
const c=document.getElementById('comp'), ib=document.getElementById('ib'), ic=document.getElementById('ic'), rg=document.getElementById('rg');
ib.src=F[0];
function ver(i){{ic.src=F[i];document.getElementById('etd').textContent=TT[i].split(' · ')[0]==='0'?'Render limpio':'Paso '+TT[i].split(' · ')[0];document.getElementById('nota').textContent=NT[i];
 document.querySelectorAll('.sel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.p==i));}}
document.querySelectorAll('.sel button').forEach(b=>b.addEventListener('click',()=>ver(+b.dataset.p)));
rg.addEventListener('input',()=>c.style.setProperty('--x',rg.value+'%'));
function arr(ev){{const r=c.getBoundingClientRect();const v=Math.max(0,Math.min(100,(ev.clientX-r.left)/r.width*100));rg.value=v;c.style.setProperty('--x',v+'%');}}
c.addEventListener('pointerdown',ev=>{{c.setPointerCapture(ev.pointerId);arr(ev);c.onpointermove=arr}});c.addEventListener('pointerup',()=>c.onpointermove=null);
ver(3);
</script></body></html>"""
open(os.path.join(OUT, '2026-12-11_bloque-3_pila-anti-plastico.html'), 'w').write(B_HTML)
print('ok')
