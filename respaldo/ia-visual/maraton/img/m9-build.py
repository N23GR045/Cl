# Construye las dos páginas del bloque 4 (pieza final + resumen del día) con imágenes incrustadas
import base64, io, json, os, sys
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(B, 'm9'); OUT = os.path.dirname(B)
med = json.load(open(os.path.join(D, 'medidas.json')))
def b64(f, w=720, crop=None, q=84):
    im = Image.open(os.path.join(D, f)).convert('RGB')
    if crop: im = im.crop(crop)
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    bf = io.BytesIO(); im.save(bf, 'JPEG', quality=q); return 'data:image/jpeg;base64,' + base64.b64encode(bf.getvalue()).decode()
def b64z(f, crop, w=360):
    im = Image.open(os.path.join(D, f)).convert('RGB').crop(crop).resize((w, round(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))), Image.NEAREST)
    bf = io.BytesIO(); im.save(bf, 'JPEG', quality=88); return 'data:image/jpeg;base64,' + base64.b64encode(bf.getvalue()).decode()

CSS = """:root{color-scheme:dark;--bg:#111214;--panel:#1a1b1f;--line:#2c2d33;--ink:#ECEAE4;--mute:#a7a59e;--acc:#FFC83D;--rojo:#ff8f7a;--verde:#6fd49a}
*{box-sizing:border-box;min-width:0}body{background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
h1,h2,h3{font-family:Archivo,Inter,sans-serif;letter-spacing:-.02em;line-height:1.08;margin:0}
h1{font-size:clamp(32px,5vw,52px);font-weight:800}h2{font-size:clamp(24px,3vw,32px);font-weight:800;margin-bottom:14px}h3{font-size:19px;font-weight:700;margin-bottom:6px}
p{margin:0 0 12px}a{color:var(--acc)}code{font-family:'IBM Plex Mono',monospace;font-size:.92em;color:var(--acc)}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px)}.band+.band{border-top:1px solid var(--line)}
.wrap{max-width:1240px;margin:0 auto}.kicker{color:var(--acc);font-weight:600;margin-bottom:10px}.lead{font-size:18px;max-width:68ch;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
.dos{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}@media(min-width:820px){.dos{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.tres{display:grid;grid-template-columns:minmax(0,1fr);gap:18px}@media(min-width:900px){.tres{grid-template-columns:repeat(3,minmax(0,1fr))}}
.pasos5{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}@media(min-width:900px){.pasos5{grid-template-columns:repeat(5,minmax(0,1fr))}}
figure{margin:0}figure img{width:100%;display:block;border-radius:10px}figcaption{font-size:13px;color:var(--mute);margin-top:6px}
.zoom img{image-rendering:pixelated}
pre{background:#0b0b0d;border:1px solid var(--line);border-radius:10px;padding:14px;font:14px/1.55 'IBM Plex Mono',ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0}
.modelo{display:inline-block;background:#2a2416;color:var(--acc);border-radius:8px;padding:2px 10px;font-weight:600;font-size:14px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;margin-top:8px}
th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--mute);font-weight:600}td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
.ok{color:var(--verde)}.mal{color:var(--rojo)}.peq{font-size:14px;color:var(--mute)}
ul.limpia{padding-left:20px;margin:0}ul.limpia li{margin-bottom:8px}ol{padding-left:22px}ol li{margin-bottom:10px}
.aviso{border-left:3px solid var(--acc);padding:10px 14px;background:#1f1c14;border-radius:0 10px 10px 0;margin-top:14px}
.cartel{max-width:520px;margin-inline:auto;position:relative}
.cartel img{width:100%;display:block;border-radius:12px;box-shadow:0 30px 80px #000a}
.tog{display:flex;gap:8px;justify-content:center;margin:16px 0 0;flex-wrap:wrap}
.tog button{font:600 15px Inter,sans-serif;background:var(--panel);color:var(--ink);border:1px solid #3a3b42;border-radius:10px;min-height:46px;padding:0 16px;cursor:pointer}
.tog button[aria-pressed=true]{background:var(--acc);color:#111214;border-color:var(--acc)}.tog button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.fade{animation:entra .7s cubic-bezier(.2,.7,.2,1) both}@keyframes entra{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
#cimg{transition:opacity .3s ease}
.lista a{display:block;padding:14px 16px;background:var(--panel);border:1px solid var(--line);border-radius:12px;text-decoration:none;color:var(--ink);transition:border-color .2s}
.lista a:hover{border-color:var(--acc)}.lista b{color:var(--acc);display:block;font-size:13px;margin-bottom:2px}
.grid-l{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}@media(min-width:760px){.grid-l{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(prefers-reduced-motion:reduce){.fade{animation:none}#cimg{transition:none}}"""
HEAD = '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet"><style>' + CSS + '</style></head><body>'

def _es(v):
    if isinstance(v, float): return str(v).replace('.', ',')
    if isinstance(v, dict): return {k: _es(x) for k, x in v.items()}
    if isinstance(v, list): return [_es(x) for x in v]
    return v
M = _es(med)
def r(k): return M[k]
fila = lambda n, k: f"<tr><td>{n}</td><td class=n>{r(k)['mono_dE_ab']}</td><td class=n>{r(k)['panuelo_quemado_pct']} %</td><td class=n>{r(k)['detalle_sombras']}</td></tr>"
cart = b64('cartel.jpg', 900); anti = b64('cartel-anti.jpg', 900)
pasos = [('paso-0-bruta.jpg', '0 · Bruta'), ('paso-1-global.jpg', '1 · Una ganancia'), ('paso-2-cartas.jpg', '2 · Degradado + toma protegida'), ('paso-3-pila65.jpg', '3 · Pila al 65 % protegida'), ('paso-4-etalonaje.jpg', '4 · Etalonaje')]
Z = (220, 300, 420, 560)

final = HEAD.replace('{t}', 'IA Visual · Maratón 2026-12-11 · Bloque 4 — Cartel de Rita') + f"""
<header class="band"><div class="wrap fade">
<div class="kicker">Maratón IA Visual · 11 dic 2026 · Bloque 4 de 4 · Pieza final</div>
<h1>El cartel de Rita: todo el día en una imagen</h1>
<p class="lead">Junta los tres bloques: el personaje de la hoja (bloque 2), la noche con luz mezclada y cartas grises (bloque 3), la pila anti-plástico al 65 % (bloque 3) y el titular en el espacio negativo (bloque 1). Una maqueta de Blender hace de «foto de IA» para poder medir cada paso.</p>
</div></header>
<section class="band"><div class="wrap"><div class="cartel fade"><img id="cimg" src="{cart}" alt="Cartel vertical: titular RITA en el cielo oscuro, la mecánica de mono oliva y pañuelo mostaza abajo, luz de farola a la izquierda"></div>
<div class="tog" role="group" aria-label="Versión del cartel"><button type="button" aria-pressed="true" data-v="0">Cartel final</button><button type="button" aria-pressed="false" data-v="1">Antiejemplo</button></div>
<p class="peq" id="nota" style="text-align:center;margin-top:10px" aria-live="polite">Titular en el cielo vacío: contraste {r('contraste_titular_cartel')} : 1, sin tocar a la figura.</p>
</div></section>
<section class="band"><div class="wrap"><h2>Idea clave</h2>
<p class="lead" style="margin-top:0">Un cartel se decide en la toma, no en el retoque: se reserva el cielo para el titular, se expone para las luces y se mide el color con cartas. El retoque solo termina lo que la toma ya preparó.</p>
<div class="aviso">El dato que más enseña hoy: <b>el degradado entre dos cartas (lo que ganó en el bloque 3) aquí lo hizo peor</b> que una sola ganancia media: ΔE del mono {r('2_cartas')['mono_dE_ab']} frente a {r('1_global')['mono_dE_ab']}. Las cartas estaban a los lados y el mono, en el centro, recibe luz de las dos. Una carta mide la luz donde está ella, no donde está el personaje.</div>
</div></section>
<section class="band"><div class="wrap"><h2>Técnica, paso a paso</h2>
<div class="pasos5">{''.join(f'<figure><img src="{b64(f, 400)}" alt="{c}" loading="lazy"><figcaption>{c}</figcaption></figure>' for f, c in pasos)}</div>
<div class="scroll"><table><thead><tr><th>Paso</th><th>ΔE del mono (color, frente a luz blanca)</th><th>Pañuelo quemado</th><th>Detalle en sombras</th></tr></thead><tbody>
{fila('0 · Bruta (−1,6 EV)', '0_bruta')}{fila('1 · Una ganancia media', '1_global')}{fila('2 · Degradado entre cartas + toma a −2,4 EV', '2_cartas')}{fila('3b · Pila al 65 % sin proteger luces', '3b_pila_sin_proteger')}{fila('3 · Pila al 65 % con luces protegidas', '3_pila65')}{fila('4 · Etalonaje (sodio/cian, −8 % sat.)', '4_etalonaje')}
</tbody></table></div>
<p class="peq">ΔE medido solo en color (a*, b*), porque la luz de noche es distinta a propósito. «Detalle»: desviación del paso alto ×1000. Medidas en <code>img/m9/medidas.json</code>.</p>
<ol>
<li><b>Toma con cartas y toma limpia.</b> Igual que en un rodaje: una pasada con dos cartas grises (una a cada lado), otra sin ellas. Ganancias: carta de la farola R×{M['ganancias_W'][0]} B×{M['ganancias_W'][2]}; carta del escaparate R×{M['ganancias_C'][0]} B×{M['ganancias_C'][2]}.</li>
<li><b>Exponer para las luces.</b> Partir de la toma a −2,4 EV y subir +0,8 EV con un hombro suave baja el pañuelo quemado de {r('0_bruta')['panuelo_quemado_pct']} % a {r('2_cartas')['panuelo_quemado_pct']} %. El bloque 3 no lo salvaba (61 %): el arreglo estaba en la toma.</li>
<li><b>Pila al 65 % con grano de dos escalas</b> (respuesta al «Qué mejorar» del bloque 3: grano con estructura, no gaussiano plano), más fuerte en sombras. Sin proteger, la textura <span class="mal">vuelve a quemar el pañuelo ({r('3b_pila_sin_proteger')['panuelo_quemado_pct']} %)</span>; con una máscara de luces se queda en <span class="ok">{r('3_pila65')['panuelo_quemado_pct']} %</span>.</li>
<li><b>Etalonaje suave.</b> Sombras hacia cian y luces hacia sodio. Sube el ΔE a {r('4_etalonaje')['mono_dE_ab']} a propósito: es el «look», y se aplica después de neutralizar, nunca antes.</li>
<li><b>Tipografía en el vacío.</b> Titular Inter Display Black sobre el cielo (contraste {r('contraste_titular_cartel')} : 1), bajada en cursiva y dato en mostaza espaciado ({r('contraste_pie_cartel')} : 1). Nada sobre la cara ni el pañuelo.</li>
</ol></div></section>
<section class="band"><div class="wrap"><h2>A 100 % de zoom</h2><p>Recorte de la cabeza y la pared. Fíjate en el pañuelo de la tercera: la textura sin protección lo vuelve a blanquear.</p>
<div class="pasos5" style="grid-template-columns:repeat(2,minmax(0,1fr));max-width:760px">{''.join(f'<figure class="zoom"><img src="{b64z(f, Z)}" alt="{c}" loading="lazy"><figcaption>{c}</figcaption></figure>' for f, c in [('paso-0-bruta.jpg', 'Bruta'), ('paso-2-cartas.jpg', 'Cartas + toma protegida'), ('paso-3b-pila-sin-proteger.jpg', 'Pila sin proteger'), ('paso-3-pila65.jpg', 'Pila protegida')])}</div>
</div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2><div class="tres">
<div class="card"><span class="modelo">Midjourney v7</span><h3 style="margin-top:10px">La toma, con el cartel ya pensado</h3><p>El espacio para el titular se pide en la generación.</p><pre>vertical night street key art, a tow-truck mechanic woman in olive work overalls and a mustard headband stands in the lower third, sodium streetlamp from the left, cool blue shop window from the right, wet asphalt, the upper 40% of the frame is empty dark blue sky for a title, full-frame camera, 35mm f/2, ISO 1600, visible luminance grain, unretouched, no text, no logos --ar 2:3 --style raw</pre></div>
<div class="card"><span class="modelo">FLUX.1 Kontext</span><h3 style="margin-top:10px">Proteger las luces sin re-generar</h3><p>Change / Preserve / Constraints, como en el bloque 3 del día 10.</p><pre>Change: recover detail in the mustard headband highlight so the fabric weave is visible. Preserve: composition, the person's face, outfit colours, lamp and window light directions, the empty sky. Constraints: no new objects, no smoothing, no text, keep the existing grain.</pre></div>
<div class="card"><span class="modelo">GPT Image (edición)</span><h3 style="margin-top:10px">Grano físico, no filtro</h3><p>Se describe cómo se reparte el ruido, no «estilo película».</p><pre>Keep this image identical in framing, colours and subject. Add fine two-scale luminance grain: stronger in the shadows and the wet asphalt, almost none on the bright headband and skin highlights. Do not change the face, do not sharpen, do not add text.</pre></div>
</div></div></section>
<section class="band"><div class="wrap"><h2>Revisión de las imágenes</h2><ul class="limpia">
<li><b>Manos y ojos:</b> maqueta de Blender, sin dedos ni iris que revisar; la cara mira a cámara y no queda tapada.</li>
<li><b>Texto:</b> todo el texto es tipografía real puesta encima, no generada; ortografía revisada («grúa», «22:00»).</li>
<li><b>Marcas y logos:</b> ninguno. Natural Life RP es su propio servidor; Rita es un personaje propio (bloque 2).</li>
<li><b>Aspecto plástico:</b> la geometría sigue siendo de maqueta; el grano solo quita el brillo de cera. Lo del bloque 3 se confirma: la pila no arregla la forma.</li>
<li><b>Fallos encontrados y corregidos:</b> el primer cartel ponía la línea de la hora sobre las piernas; se subió al cielo. La farola corta la «N» del antetítulo: aceptado como profundidad, se vigila.</li>
<li><b>Canva generate-image:</b> se intentó con el prompt de Midjourney y volvió a fallar (sin jobId). No hay imagen de Canva hoy.</li>
</ul></div></section>
<section class="band"><div class="wrap"><h2>Ejercicio (15 min)</h2><ol>
<li>Genera una imagen vertical pidiendo el 40 % superior vacío (prompt 1).</li>
<li>Haz dos versiones: una con una sola corrección de balance y otra por zonas. Compara el color de la ropa con una foto con luz blanca: quédate con la que mida mejor, no con la que «debería» ganar.</li>
<li>Añade grano solo en sombras y comprueba a 100 % que lo más claro no se ha quemado.</li>
<li>Pon el titular donde no haya nada. Si tapa la cara, está mal colocado.</li></ol></div></section>
<section class="band"><div class="wrap dos"><div><h2>Aprendizajes</h2><ul class="limpia">
<li>Ninguna técnica gana siempre: el degradado entre cartas ganó ayer y hoy perdió. Mide cada vez.</li>
<li>Las luces se salvan en la toma (exponer para el pañuelo), no en el retoque.</li>
<li>Cualquier textura añadida necesita una máscara de luces o vuelve a quemar lo que salvaste.</li>
<li>El hueco del titular se reserva al generar; buscarlo después obliga a recortar.</li></ul></div>
<div><h2>Qué mejorar</h2><ul class="limpia">
<li>Poner la carta gris junto al personaje (en el pecho), no a los lados.</li>
<li>Probar el mismo flujo con una imagen de IA real con piel, cuando Canva vuelva a generar.</li>
<li>Medir el antiejemplo con una nota de legibilidad que no sea solo contraste (aquí la fecha tiene 9,8 : 1 y aun así está mal: tapa a la figura).</li></ul></div></div></section>
<section class="band"><div class="wrap"><h2>Fuentes (búsqueda de hoy)</h2><ul class="limpia peq">
<li><a href="https://nofilmschool.com/movie-poster-design-eye-tracking">No Film School — A Poster Designer Breaks Down How Movie Posters Steer Your Eye</a> (3-12-2026): «I love negative space. I love when emptiness says something.»</li>
<li><a href="https://thefilmstage.com/posterized-october-2026-you-can-see-everything-naza-digger-more/">The Film Stage — Posterized October 2026</a> (2-10-2026, más de 30 días): «The simple act of segregation is the point.»</li>
<li><a href="https://secta.ai/blog/p/add-grain-to-photo">Secta Labs — How to Add Grain to Photo for a Film Look in 2026</a> (29-5-2026, fabricante): «Put more texture into shadow regions and less into bright skin, catchlights…»</li>
<li><a href="https://docs.topazlabs.com/topaz-photo/enhancements/grain">Topaz Photo — Grain</a> (sin fecha, fabricante): control de «strength, intensity, and size»; modos «Gaussian, Grey, and Silver Rich».</li>
</ul><p class="peq">Scripts: <code>img/m9-cartel.py</code> (Blender, Cycles en CPU), <code>img/m9-proceso.py</code>, <code>img/m9-build.py</code>. Resumen del día: «IA Visual · Maratón 2026-12-11 · Resumen».</p></div></section>
<script>
const A=["{cart}","{anti}"],N=["Titular en el cielo vacío: contraste {r('contraste_titular_cartel')} : 1, sin tocar a la figura.","Antiejemplo: titular encima del personaje y fecha cruzando el mono. Contraste alto ({r('contraste_fecha_anti')} : 1) y aun así se lee mal: tapa lo que vendes."];
const im=document.getElementById('cimg'),no=document.getElementById('nota'),red=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('.tog button').forEach(b=>b.addEventListener('click',()=>{{const v=+b.dataset.v;document.querySelectorAll('.tog button').forEach(x=>x.setAttribute('aria-pressed',x===b));
const go=()=>{{im.src=A[v];no.textContent=N[v];im.style.opacity=1}};if(red)go();else{{im.style.opacity=0;setTimeout(go,220)}}}}));
</script></body></html>"""
open(os.path.join(OUT, '2026-12-11_bloque-4_cartel-de-rita.html'), 'w').write(final)

FINAL_URL = sys.argv[1] if len(sys.argv) > 1 else '#'
piezas = [
 ('Bloque 1 · Composición y tipografía de portadas', 'Portada con espacio negativo', 'https://claude.ai/artifact/TEU4dC6JGCi9iQDsJgMqto'),
 ('Bloque 1 · Composición y tipografía de portadas', 'Sistema tipográfico de cartel', 'https://claude.ai/artifact/36Rr9JMGSKvWmtGrVPJBzc'),
 ('Bloque 2 · Hoja de personaje', 'Hoja de personaje de Rita', 'https://claude.ai/artifact/2trW5zTfaQYExE4xngWfYa'),
 ('Bloque 2 · Hoja de personaje', 'El mismo personaje en tres escenas', 'https://claude.ai/artifact/CRNncL8UPgGkcah1xNRK8c'),
 ('Bloque 3 · Retoque y de-slop', 'Retoque por zonas con luz mezclada', 'https://claude.ai/artifact/E44tL3S1o7eiNExJZqpTfQ'),
 ('Bloque 3 · Retoque y de-slop', 'Pila anti-plástico al 65 %', 'https://claude.ai/artifact/4P4JsMF17v6C611e6eLoG1'),
 ('Bloque 4 · Pieza final', 'El cartel de Rita', FINAL_URL)]
res = HEAD.replace('{t}', 'IA Visual · Maratón 2026-12-11 · Resumen') + f"""
<header class="band"><div class="wrap fade"><div class="kicker">Maratón IA Visual · 11 dic 2026 · Resumen del día</div>
<h1>Del titular al grano: un día, un cartel</h1>
<p class="lead">Cuatro bloques, siete piezas. Se empezó por dónde va el texto, se construyó un personaje constante, se aprendió a corregir luz mezclada y a quitar el plástico, y todo acabó en un cartel medido paso a paso.</p></div></header>
<section class="band"><div class="wrap dos"><figure><img src="{b64('cartel.jpg', 700)}" alt="Cartel final de Rita"><figcaption>Pieza final del bloque 4.</figcaption></figure>
<div><h2>Las piezas</h2><div class="grid-l lista" style="grid-template-columns:minmax(0,1fr)">{''.join(f'<a href="{u}"><b>{b}</b>{t}</a>' for b, t, u in piezas)}</div></div></div></section>
<section class="band"><div class="wrap"><h2>Los números del día</h2><div class="scroll"><table><thead><tr><th>Bloque</th><th>Medida</th><th>Antes → después</th></tr></thead><tbody>
<tr><td>1</td><td>Contraste de la fecha del cartel al bajarla al agua oscura</td><td class=n>4,2 → 11,1 : 1</td></tr>
<tr><td>2</td><td>Deriva de color de Rita, taller → cafetería, con carta gris</td><td class=n>ΔE 9,0 → 3,7</td></tr>
<tr><td>3</td><td>Mono con luz mezclada, dos cartas + degradado</td><td class=n>ΔE 10,1 → 1,8</td></tr>
<tr><td>3</td><td>Suavizado al 100 %: detalle en sombras</td><td class=n>3,1 → 0,8</td></tr>
<tr><td>4</td><td>Pañuelo quemado al exponer para las luces</td><td class=n>{r('0_bruta')['panuelo_quemado_pct']} % → {r('3_pila65')['panuelo_quemado_pct']} %</td></tr>
<tr><td>4</td><td>Mono: una ganancia frente a degradado entre cartas</td><td class=n>ΔE {r('1_global')['mono_dE_ab']} frente a {r('2_cartas')['mono_dE_ab']}</td></tr>
</tbody></table></div></div></section>
<section class="band"><div class="wrap dos"><div><h2>Aprendizajes</h2><ul class="limpia">
<li>El texto se diseña antes que la imagen: se pide el hueco al generar.</li>
<li>Un personaje constante es una hoja de referencia más una carta gris por escena; el ojo engaña (+22,7° de tono con ΔE de solo 4,0).</li>
<li>La luz mezclada se corrige por zonas, pero la carta tiene que estar donde está el personaje: hoy el degradado perdió frente a una sola ganancia.</li>
<li>Retoque al 65 %, grano en sombras y máscara de luces: menos es más, y lo claro se protege.</li></ul></div>
<div><h2>Qué practicar</h2><ul class="limpia">
<li>Cartas grises junto al sujeto, no a los lados.</li>
<li>Repetir el flujo completo con una imagen de IA real con piel (en cuanto Canva genere).</li>
<li>Edición sin re-generar con Change / Preserve / Constraints sobre las luces.</li>
<li>Una serie de 3 carteles de Natural Life RP con la misma retícula y el mismo personaje.</li></ul>
<div class="aviso">Pendiente técnico: Canva generate-image falló en los cuatro bloques (sin jobId) y la subida a Adobe sigue bloqueada por la red. Todo se hizo con maquetas de Blender medibles.</div></div></div></section>
<section class="band"><div class="wrap peq">Respaldo: <code>respaldo/ia-visual/maraton/</code> en el repo, con scripts y medidas de cada bloque.</div></section></body></html>"""
open(os.path.join(OUT, '2026-12-11_resumen.html'), 'w').write(res)
print('ok')
