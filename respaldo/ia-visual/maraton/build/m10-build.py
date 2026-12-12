# Construye las dos piezas del bloque 1 (2026-12-12) con imágenes incrustadas.
import base64, io, json, os
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(B); I = os.path.join(M, 'img', 'm10')
R = json.load(open(os.path.join(I, 'medidas.json')))
def uri(n, w=720, q=82):
    im = Image.open(os.path.join(I, n)).convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
CSS = """:root{color-scheme:dark;--bg:#111214;--panel:#1a1b1f;--line:#2c2d33;--ink:#ECEAE4;--mute:#a7a59e;--acc:#FFC83D;--rojo:#ff8f7a;--verde:#6fd49a}
*{box-sizing:border-box;min-width:0}body{background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
h1,h2,h3{font-family:Archivo,Inter,sans-serif;letter-spacing:-.02em;line-height:1.08;margin:0}
h1{font-size:clamp(32px,5vw,50px);font-weight:800}h2{font-size:clamp(24px,3vw,32px);font-weight:800;margin-bottom:14px}h3{font-size:19px;font-weight:700;margin-bottom:6px}
p{margin:0 0 12px}a{color:var(--acc)}code{font-family:'IBM Plex Mono',monospace;font-size:.92em;color:var(--acc)}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px)}.band+.band{border-top:1px solid var(--line)}
.wrap{max-width:1240px;margin:0 auto}.kicker{color:var(--acc);font-weight:600;margin-bottom:10px}.lead{font-size:18px;max-width:68ch;margin-top:12px}
.sel{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 14px}
.sel button{font:600 15px Inter,sans-serif;background:var(--panel);color:var(--ink);border:1px solid #3a3b42;border-radius:10px;min-height:46px;padding:0 16px;cursor:pointer}
.sel button:hover{border-color:var(--acc)}.sel button[aria-pressed=true]{background:var(--acc);color:#111214;border-color:var(--acc)}
.sel button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.dos{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}@media(min-width:820px){.dos{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.tres{display:grid;grid-template-columns:minmax(0,1fr);gap:18px}@media(min-width:900px){.tres{grid-template-columns:repeat(3,minmax(0,1fr))}}
.serie{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(6px,1.4vw,16px)}
.serie figure{margin:0;position:relative;border-radius:10px;overflow:hidden;background:#000;aspect-ratio:2/3}
.serie img{width:100%;height:100%;object-fit:cover;display:block;transition:opacity .35s ease}
.rej{position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .3s ease}
.rej.on{opacity:1}.rej i{position:absolute;background:#FFC83Dcc}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
ul.limpia{padding-left:20px;margin:0}ul.limpia li{margin-bottom:8px}ol{padding-left:22px}ol li{margin-bottom:10px}
pre{background:#0b0b0d;border:1px solid var(--line);border-radius:10px;padding:14px;font:14px/1.55 'IBM Plex Mono',ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0}
.modelo{display:inline-block;background:#2a2416;color:var(--acc);border-radius:8px;padding:2px 10px;font-weight:600;font-size:14px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;margin-top:8px}
th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--mute);font-weight:600}td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
.ok{color:var(--verde)}.mal{color:var(--rojo)}.reg{color:var(--acc)}.peq{font-size:14px;color:var(--mute)}
.aviso{border-left:3px solid var(--acc);padding:10px 14px;background:#1f1c14;border-radius:0 10px 10px 0;margin-top:14px}
.comp{position:relative;border-radius:12px;overflow:hidden;max-width:520px;margin-inline:auto;aspect-ratio:2/3;background:#000;touch-action:pan-y}
.comp img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transition:opacity .3s ease}
.comp .et{position:absolute;top:10px;left:10px;font:600 13px Inter;background:#000b;padding:4px 10px;border-radius:6px}
.punto{position:absolute;width:22px;height:22px;margin:-11px 0 0 -11px;border:2px solid var(--acc);border-radius:50%;box-shadow:0 0 0 2px #000a;pointer-events:none;transition:left .3s,top .3s}
.barra{height:10px;border-radius:6px;background:#2c2d33;overflow:hidden;margin-top:4px}.barra b{display:block;height:100%;background:var(--acc)}
.fade{animation:entra .6s cubic-bezier(.2,.7,.2,1) both}@keyframes entra{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.fade{animation:none}.serie img,.rej,.comp img,.punto{transition:none}}"""
HEAD = lambda t: f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>'
FUENTES = """<section class="band"><div class="wrap"><h2>Fuentes (búsqueda de hoy)</h2><ul class="limpia">
<li><a href="https://img.ly/ai-benchmarks/findings/consistency/">IMG.LY · benchmark de consistencia</a>: 26 modelos, 3 escenas y 3 semillas; el mejor (Seedream 5.0 Pro) saca 4,86/5 de identidad y aun así cambian prendas y accesorios. Su consejo: generar el personaje una vez y reutilizarlo como pieza colocada. Es de un vendedor; tómalo con esa cautela.</li>
<li><a href="https://pctechmag.com/2026/09/how-creators-can-keep-ai-characters-consistent-across-images-and-short-videos/">PC Tech Magazine (12-09-2026)</a>: hoja de 4 vistas con luz suave, el peinado como ancla, editar en dos pasos (primero el sitio, luego la prenda) y auditoría con detalles contables, como el número de botones.</li>
<li><a href="https://www.canva.com/design-school/lessons/how-a-poster-becomes-a-campaign">Canva Design School · De un cartel a una campaña</a> (actualizado 20-08-2026): consistencia de diseño, conexiones visuales y color como estrategia de serie.</li>
<li>No se pudo leer <a href="https://tech-insider.org/consistent-ai-character-generator-test-2026/">tech-insider.org</a> (el sitio rechaza la lectura automática).</li></ul></div></section>"""
AVISO_CANVA = '<p class="aviso">Canva generate-image ha vuelto a fallar hoy (respuesta sin <code>jobId</code>, 1 intento con el prompt 1). Por eso las imágenes son una maqueta 3D medible en Blender (Cycles en CPU), con el mismo personaje de la hoja del 11-12. Los prompts de abajo quedan listos para cuando el conector funcione.</p>'

# ---------------- Pieza A ----------------
g = R['geometria']; c = R['contraste_titulo']
ESC = [('noche', 'Grúa · noche'), ('taller', 'Taller · mañana'), ('cafeteria', 'Café · madrugada')]
figs = ''.join(f'<figure><img data-s="{uri(f"cartel-{e}.jpg", 540)}" data-a="{uri(f"anti-{e}.jpg", 540)}" src="" alt="Cartel {n}"><div class="rej"><i style="left:7.8%;top:0;bottom:0;width:2px"></i><i style="right:7.8%;top:0;bottom:0;width:2px"></i><i style="left:0;right:0;top:36.2%;height:2px"></i><i style="left:0;right:0;top:92.7%;height:2px"></i><i style="left:0;right:0;top:8.5%;height:2px"></i><i style="left:46%;right:46%;top:0;bottom:0;background:#FFC83D33"></i></div></figure>' for e, n in ESC)
fil = lambda t: ''.join(f"<tr><td>{f['escena'].replace('cafeteria','cafetería')}</td><td class='n'>{f['cabeza_y']} %</td><td class='n'>{f['alto']} %</td><td class='n'>{f['centro_x']} %</td></tr>" for f in g[t]['filas'])
A = HEAD('IA Visual · Maratón 2026-12-12 · Bloque 1 — Serie de tres carteles') + f"""
<header class="band"><div class="wrap fade"><div class="kicker">Maratón IA Visual · 12 dic 2026 · Bloque 1 de 4 · Series coherentes para Natural Life RP</div>
<h1>Tres carteles que se leen como uno</h1>
<p class="lead">Una serie no es repetir el personaje: es fijar <strong>todo lo que no cambia</strong> (cámara, tamaño de la figura, márgenes, línea del titular, pie) y dejar que solo cambien el sitio, el texto y un color. Pulsa «Por separado» para ver lo que sale cuando cada imagen se pide sola.</p>
<div class="sel" role="group" aria-label="Versión"><button type="button" aria-pressed="true" data-v="s">Serie (con sistema)</button><button type="button" aria-pressed="false" data-v="a">Por separado</button><button type="button" aria-pressed="false" id="brej">Ver la retícula</button></div>
<div class="serie" id="serie">{figs}</div>
<p class="peq" id="nota" style="margin-top:10px">Serie: la cabeza de Rita cae en la misma línea (36,2 % del alto) en los tres carteles.</p>
{AVISO_CANVA}</div></header>
<section class="band"><div class="wrap dos">
<div><h2>La idea clave</h2><p>Los modelos de imagen siguen sin garantizar la misma cara ni la misma ropa al re-generar: en el banco de pruebas de IMG.LY, hasta el mejor modelo cambia prendas entre escenas. La salida práctica es tratar a la protagonista como un <strong>activo</strong> (hoja de personaje + referencias) y fijar también el <strong>plano</strong>: misma lente, misma altura de cámara, misma distancia. Si el plano varía, el ojo lee tres fotos sueltas aunque la cara sea idéntica.</p>
<h3>El sistema de la serie (6 constantes)</h3><ol>
<li><strong>Cámara ancla</strong>: 50 mm, 1,05 m de alto, 5,2 m, 12° a la derecha. Igual en las tres.</li>
<li><strong>Figura</strong>: cabeza en el 36 % del alto, cuerpo ocupando el 40 %, centrada.</li>
<li><strong>Margen</strong>: 84 px (7,8 %) a izquierda y derecha; todo el texto se alinea ahí.</li>
<li><strong>Titular</strong>: una palabra, Inter Display Black a 190 px, misma línea base. Debajo, la hora en cursiva.</li>
<li><strong>Cielo de texto</strong>: el mismo degradado oscuro en el 42 % superior, para que el titular se lea en cualquier fondo.</li>
<li><strong>Pie</strong>: franja negra de 118 px con «01 / 03» y el nombre del personaje. El único color que cambia es el acento.</li></ol></div>
<div><h2>Las medidas</h2><p>Posición de Rita medida con la máscara del propio render (en % del alto del cartel).</p>
<div class="scroll"><table><thead><tr><th>Con sistema</th><th>Cabeza</th><th>Alto figura</th><th>Centro</th></tr></thead><tbody>{fil('serie')}</tbody></table></div>
<div class="scroll" style="margin-top:12px"><table><thead><tr><th>Por separado</th><th>Cabeza</th><th>Alto figura</th><th>Centro</th></tr></thead><tbody>{fil('libre')}</tbody></table></div>
<p style="margin-top:12px">Variación de la altura de la figura: <span class="ok">0,0 puntos</span> con sistema frente a <span class="mal">{g['libre']['rango']['alto']} puntos</span> por separado; la cabeza salta <span class="mal">{g['libre']['rango']['cabeza_y']} puntos</span>.</p>
<div class="scroll"><table><thead><tr><th>Contraste del titular (WCAG)</th><th>Grúa</th><th>Taller</th><th>Café</th></tr></thead><tbody>
<tr><td>Con sistema</td><td class="n ok">{c['serie']['noche']} : 1</td><td class="n ok">{c['serie']['taller']} : 1</td><td class="n ok">{c['serie']['cafeteria']} : 1</td></tr>
<tr><td>Por separado</td><td class="n ok">{c['anti']['noche']} : 1</td><td class="n mal">{c['anti']['taller']} : 1</td><td class="n mal">{c['anti']['cafeteria']} : 1</td></tr></tbody></table></div>
<p class="peq">Primer intento con un degradado más suave: el taller se quedaba en 2,4 : 1 (medido mal además: la caja incluía las letras). Se rehízo midiendo el fondo limpio y oscureciendo más.</p></div></div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2><div class="tres">
<div class="card"><span class="modelo">Nano Banana (Gemini) con referencias</span><h3 style="margin-top:10px">Cartel 1 · la grúa</h3><pre>Usa las imágenes 1-4 (hoja de Rita: frente, 3/4, perfil, espalda) como identidad fija: rizos cortos oscuros, cinta amarilla mostaza en la frente, mono verde oliva remangado, franjas naranjas en la espalda, trapo rojo en el bolsillo trasero.
Plano: retrato vertical 2:3, cuerpo entero, cámara a la altura de la cadera, 50 mm, Rita centrada y ocupando el 40 % del alto, cabeza en el tercio superior.
Escena: calle mojada de noche, farola de sodio a la izquierda, escaparate azul a la derecha, grúa amarilla detrás.
Deja el 40 % superior como cielo oscuro y liso, sin objetos: ahí irá el titular. Sin texto, sin logos.</pre></div>
<div class="card"><span class="modelo">Seedream 5.0 Pro (multirreferencia)</span><h3 style="margin-top:10px">Cartel 2 · el taller</h3><pre>Misma persona y mismo vestuario que las referencias; no cambies el número de franjas (2), ni el color del trapo, ni la cicatriz de la ceja izquierda.
Mismo encuadre que la imagen 5 (cartel 1): misma altura de cámara, mismo tamaño de la figura, misma posición de la cabeza.
Escena: taller de barrio por la mañana, fluorescente frío, banco rojo a la izquierda, columna metálica detrás.
Parte superior: pared lisa y despejada. Textura de piel real, poros, sin brillo plástico. Sin texto.</pre></div>
<div class="card"><span class="modelo">FLUX.1 Kontext (edición)</span><h3 style="margin-top:10px">Cartel 3 · cambiar solo el sitio</h3><pre>Change: el fondo pasa a ser una cafetería de madrugada, luz cálida de 2700 K desde la izquierda, mesa redonda a la derecha.
Preserve: la persona entera (cara, pelo, cinta, mono, botas), su pose, su tamaño y su posición en el encuadre; la altura de cámara.
Constraints: no muevas la figura ni un píxel; no añadas personas ni texto; el tercio superior queda liso para el titular.</pre></div></div>
<p class="peq" style="margin-top:12px">Orden recomendado (PC Tech Magazine): primero cambiar el sitio conservando la ropa, después tocar la ropa si hace falta; nunca las dos cosas a la vez.</p></div></section>
<section class="band"><div class="wrap dos"><div><h2>Ejercicio (20 min)</h2><ol>
<li>Elige un cuarto escenario de Natural Life RP (gasolinera, comisaría, playa).</li>
<li>Escribe su prompt copiando el bloque de identidad y el bloque de plano <strong>sin cambiar una palabra</strong>; cambia solo la escena.</li>
<li>Coloca el resultado en la plantilla: si la cabeza no cae en la línea del 36 %, recorta o re-encuadra; no re-generes.</li>
<li>Pon los cuatro carteles en fila y tapa los textos: ¿sigue pareciendo una serie? Si no, mira qué constante se ha roto.</li></ol></div>
<div><h2>Aprendizajes</h2><ul class="limpia">
<li>La serie la hace el sistema, no el personaje: con la misma Rita, el «por separado» parece tres campañas distintas.</li>
<li>La cámara es parte de la identidad: el alto de la figura varió 15,9 puntos solo por cambiar lente y distancia.</li>
<li>El hueco del texto se pide al generar y se asegura en la maqueta con un degradado igual para todos.</li>
<li>El contraste hay que medirlo sobre el fondo limpio; medir con las letras encima da cifras falsas.</li></ul>
<h2 style="margin-top:22px">Qué mejorar</h2><ul class="limpia">
<li>El cartel de la grúa corta la cabina por la derecha: el decorado también debe tener «plano ancla».</li>
<li>Las tres escenas son maquetas; falta repetir con imágenes de IA reales en cuanto Canva genere.</li>
<li>Probar una cuarta variante horizontal 16:9 del mismo sistema para la web del servidor.</li></ul></div></div></section>
{FUENTES}
<script>
(()=>{{const figs=[...document.querySelectorAll('#serie img')];let v='s';
const pon=()=>figs.forEach(i=>{{i.style.opacity=0;setTimeout(()=>{{i.src=i.dataset[v];i.style.opacity=1}},matchMedia('(prefers-reduced-motion:reduce)').matches?0:180)}});
document.querySelectorAll('[data-v]').forEach(b=>b.addEventListener('click',()=>{{v=b.dataset.v;document.querySelectorAll('[data-v]').forEach(x=>x.setAttribute('aria-pressed',x===b));
document.getElementById('nota').textContent=v==='s'?'Serie: la cabeza de Rita cae en la misma línea (36,2 % del alto) en los tres carteles.':'Por separado: la cabeza salta {g["libre"]["rango"]["cabeza_y"]} puntos y la figura cambia {g["libre"]["rango"]["alto"]} puntos de alto; cada titular va a su aire.';pon()}}));
const br=document.getElementById('brej');br.addEventListener('click',()=>{{const on=br.getAttribute('aria-pressed')!=='true';br.setAttribute('aria-pressed',on);document.querySelectorAll('.rej').forEach(r=>r.classList.toggle('on',on))}});
figs.forEach(i=>i.src=i.dataset.s)}})();
</script></body></html>"""

# ---------------- Pieza B ----------------
k = R['cartas']; nombres = list(k.keys())
fil2 = ''.join(f"<tr><td>{n}</td><td class='n'><span style='display:inline-block;width:16px;height:16px;border-radius:4px;vertical-align:-3px;background:rgb{tuple(v['mono_rgb'])}'></span> L* {v['L']}</td><td class='n'>{v['tono']}°</td><td class='n {'ok' if v['dE']<5 else 'reg' if v['dE']<10 else 'mal'}'>{v['dE']}</td></tr>" for n, v in k.items())
ref = tuple(R['referencia_mono_rgb'])
VIS = [('bruto', 'cartas-noche.png', 'Sin corregir', None), ('izq', 'corr-izq.jpg', 'Con la carta de la izquierda', (8.6, 54.1)), ('der', 'corr-der.jpg', 'Con la carta de la derecha', (83.5, 54.1)), ('pecho', 'corr-pecho.jpg', 'Con la carta del pecho', (48.2, 50.7))]
imgs = ''.join(f'<img data-k="{c}" src="{uri(f, 600)}" alt="{t}" style="opacity:{1 if c=="bruto" else 0}">' for c, f, t, _ in VIS)
botones = ''.join(f'<button type="button" aria-pressed="{"true" if c=="bruto" else "false"}" data-k="{c}" data-x="{p[0] if p else ""}" data-y="{p[1] if p else ""}">{t.replace("Con la carta ","Carta ").replace("Sin corregir","Sin corregir")}</button>' for c, f, t, p in VIS)
de = {c: k[n]['dE'] for c, n in zip(['bruto', 'izq', 'der', 'pecho'], nombres)}
Bh = HEAD('IA Visual · Maratón 2026-12-12 · Bloque 1 — Dónde va la carta gris') + f"""
<header class="band"><div class="wrap fade"><div class="kicker">Maratón IA Visual · 12 dic 2026 · Bloque 1 de 4 · Series coherentes · Práctica pendiente del día 11</div>
<h1>Dónde va la carta gris</h1>
<p class="lead">Ayer quedó apuntado: «cartas grises junto al sujeto, no a los lados». Hoy se ha probado en la calle de noche de la serie, con tres cartas a la vez. Elige con cuál se corrige la imagen y mira qué le pasa al mono de Rita.</p>
<div class="sel" role="group" aria-label="Corrección">{botones}</div>
<div class="comp" id="comp">{imgs}<span class="punto" id="pt" style="display:none"></span><span class="et" id="et">Sin corregir · ΔE {de['bruto']}</span></div>
<p class="peq" style="text-align:center;margin-top:8px">El círculo marca la carta usada. ΔE = diferencia de color del mono frente a la referencia en luz neutra (menos de 5: «el mismo»).</p>
{AVISO_CANVA}</div></header>
<section class="band"><div class="wrap dos">
<div><h2>Las medidas</h2><p>Referencia: el mismo mono con luz blanca envolvente <span style="display:inline-block;width:16px;height:16px;border-radius:4px;vertical-align:-3px;background:rgb{ref}"></span>. Cada carta da una ganancia por canal que se aplica a toda la imagen.</p>
<div class="scroll"><table><thead><tr><th>Corrección</th><th>Mono</th><th>Tono</th><th>ΔE</th></tr></thead><tbody>{fil2}</tbody></table></div>
<h3 style="margin-top:18px">Mitad por mitad</h3><p>El mono medido por lados, con la carta del pecho:</p>
<div class="scroll"><table><thead><tr><th>Carta</th><th>Lado del sodio</th><th>Lado azul</th></tr></thead><tbody>
<tr><td>Pecho</td><td class="n ok">{R['por_lados']['pecho']['sodio']}</td><td class="n mal">{R['por_lados']['pecho']['azul']}</td></tr>
<tr><td>Izquierda</td><td class="n ok">{R['por_lados']['izquierda']['sodio']}</td><td class="n mal">{R['por_lados']['izquierda']['azul']}</td></tr></tbody></table></div></div>
<div><h2>Lo que dicen los números</h2><ul class="limpia">
<li><strong>La carta mal puesta destroza la imagen.</strong> La de la derecha estaba en sombra: la ganancia de azul se fue a ×24,7 y el mono acaba celeste (<span class="mal">ΔE {de['der']}</span>, peor que no corregir: <span class="mal">{de['bruto']}</span>).</li>
<li><strong>«Junto al sujeto» no basta.</strong> La carta del pecho (<span class="reg">{de['pecho']}</span>) no gana a la de la izquierda (<span class="reg">{de['izq']}</span>): las dos reciben la misma luz, la de sodio. Lo que cuenta no es la distancia, es que la carta vea la misma luz que la zona que te importa.</li>
<li><strong>Una carta arregla una luz.</strong> Con la carta del pecho, la mitad iluminada por la farola queda en <span class="ok">{R['por_lados']['pecho']['sodio']}</span> y la mitad azul en <span class="mal">{R['por_lados']['pecho']['azul']}</span>. Con dos fuentes, dos cartas y corrección por zonas (como en el bloque 3 del día 11).</li></ul>
<h3 style="margin-top:18px">La regla, corregida</h3><p>Antes: «la carta junto al sujeto». Ahora: <strong>la carta en el mismo plano y mirando a la misma luz que la parte del sujeto que vas a enseñar; una carta por cada luz que lo toque; y comprobar que no está en sombra</strong> (si una ganancia pasa de ×4, desconfía).</p></div></div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2><div class="tres">
<div class="card"><span class="modelo">GPT Image (edición)</span><h3 style="margin-top:10px">Pedir la carta dentro de la escena</h3><pre>Añade una carta gris neutra del 18 % (sin texto, mate, 20 × 25 cm) sujeta con una pinza al pecho del mono de la persona, orientada a la cámara y recibiendo la misma luz de farola que su cara.
Preserve: todo lo demás de la imagen, píxel a píxel.
Constraints: la carta no proyecta sombra sobre la cara; no cambies el color de la luz.</pre></div>
<div class="card"><span class="modelo">FLUX.1 Kontext</span><h3 style="margin-top:10px">Versión limpia sin carta</h3><pre>Change: quita la carta gris del pecho y rellena con la tela del mono, mismo verde oliva, mismas arrugas y misma luz.
Preserve: cara, pose, cinta amarilla, fondo y encuadre.
Constraints: no cambies el balance de color global; es la placa limpia de la toma de referencia.</pre></div>
<div class="card"><span class="modelo">Nano Banana (Gemini)</span><h3 style="margin-top:10px">Una luz por lado, controlada</h3><pre>Misma persona de las referencias, cuerpo entero, calle mojada de noche.
Luz principal: farola de sodio (2000 K) a su izquierda, a 1,5 m, que ilumina la mitad izquierda del cuerpo.
Luz de recorte: escaparate frío (7000 K) detrás a la derecha, solo un filo en el hombro; el lado derecho del pecho queda en penumbra, no azul.
Piel con poros y textura real, grano fino de película. Sin texto.</pre></div></div>
<p class="peq" style="margin-top:12px">El tercer prompt evita el problema en origen: si el azul solo dibuja un filo, una sola carta (la del lado del sodio) vuelve a bastar.</p></div></section>
<section class="band"><div class="wrap dos"><div><h2>Ejercicio (15 min)</h2><ol>
<li>Coge una foto tuya de noche con dos luces de color distinto (farola y escaparate, por ejemplo).</li>
<li>Con un folio blanco o una carta gris, haz tres tomas: carta a la izquierda, en el pecho y a la derecha.</li>
<li>Corrige cada una con el cuentagotas de balance de blancos del móvil (Snapseed o Lightroom) tocando la carta.</li>
<li>Compara la piel y la ropa: ¿qué carta veía la misma luz que la cara? ¿Alguna se fue al azul o al naranja?</li></ol></div>
<div><h2>Aprendizajes</h2><ul class="limpia">
<li>Una carta en sombra multiplica el ruido y el color: peor que no corregir.</li>
<li>La posición correcta se define por la luz que recibe, no por la distancia al sujeto.</li>
<li>Con luz mezclada no hay ganancia global que salve las dos mitades: o zonas, o reiluminar al generar.</li></ul>
<h2 style="margin-top:22px">Qué mejorar</h2><ul class="limpia">
<li>Medir también la piel de la cara, no solo el mono (la cara es lo que el público mira primero).</li>
<li>Automatizar el aviso «ganancia &gt; ×4 = carta en sombra» en el script de etalonaje.</li>
<li>Repetir con una foto real del móvil del usuario y no solo con maqueta 3D.</li></ul></div></div></section>
{FUENTES}
<script>
(()=>{{const ims=[...document.querySelectorAll('#comp img')],pt=document.getElementById('pt'),et=document.getElementById('et');const D={json.dumps(de)};
const T={{bruto:'Sin corregir',izq:'Carta izquierda',der:'Carta derecha',pecho:'Carta del pecho'}};
document.querySelectorAll('[data-k]').forEach(b=>{{if(b.tagName!=='BUTTON')return;b.addEventListener('click',()=>{{const k=b.dataset.k;
document.querySelectorAll('button[data-k]').forEach(x=>x.setAttribute('aria-pressed',x===b));ims.forEach(i=>i.style.opacity=i.dataset.k===k?1:0);
et.textContent=T[k]+' · ΔE '+String(D[k]).replace('.',',');if(b.dataset.x){{pt.style.display='block';pt.style.left=b.dataset.x+'%';pt.style.top=b.dataset.y+'%'}}else pt.style.display='none'}})}})}})();
</script></body></html>"""
open(os.path.join(M, '2026-12-12_bloque-1_serie-tres-carteles.html'), 'w').write(A)
open(os.path.join(M, '2026-12-12_bloque-1_donde-va-la-carta-gris.html'), 'w').write(Bh)
print(len(A), len(Bh))
