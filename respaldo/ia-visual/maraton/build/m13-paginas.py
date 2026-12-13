import json
css=open('build/m13-head.css').read().replace('aspect-ratio:2/3;max-width:440px','aspect-ratio:3/2;max-width:880px')
M=json.load(open('img/m13/m13-medidas.json'))
def pagina(titulo, cuerpo):
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title><link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;800&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
{css}</head><body><main>{cuerpo}
<footer>Maratón IA Visual · Bloque 1 de 4 · 13-12-2026 · Escena montada en Blender 5.3 (Cycles, CPU) y medida con Python. Sin personas reales, marcas ni logos.</footer></main>
<script>
const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target)}}}}),{{threshold:.12}});
document.querySelectorAll('.reveal').forEach((el,i)=>{{el.style.transitionDelay=Math.min(i%4,3)*60+'ms';io.observe(el)}});
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',async()=>{{const t=b.previousElementSibling.innerText;try{{await navigator.clipboard.writeText(t);b.textContent='Copiado ✓'}}catch(e){{b.textContent='Selecciona y copia'}}setTimeout(()=>b.textContent='Copiar prompt',1600)}}));
document.querySelectorAll('.slider').forEach(s=>{{const r=s.querySelector('input'),top=s.querySelector('.top'),bar=s.querySelector('.bar');const f=()=>{{top.style.clipPath=`inset(0 ${{100-r.value}}% 0 0)`;bar.style.left=r.value+'%'}};r.addEventListener('input',f);f()}});
</script></body></html>'''
def prompt(mod, txt):
    return f'<div class="prompt reveal"><div class="mod">{mod}</div><pre>{txt}</pre><button class="copy">Copiar prompt</button></div>'
FALLO='<p class="mut">Canva <i>generate-image</i> volvió a fallar hoy (respuesta sin <code>jobId</code>, igual que desde el día 10), así que las imágenes son una maqueta propia en Blender: mismo encuadre, luz controlada y, sobre todo, medible.</p>'
rf=M['reflejo_falso']['errores_grados']
# ---------------- Pieza A ----------------
A=f'''<header><div class="eyebrow">IA Visual · Maratón 13-12 · Bloque 1 · De-slop por la física</div>
<h1>El charco que miente</h1>
<p class="lead">Una foto de noche con suelo mojado de Natural Life RP se delata sola si el reflejo no cae donde manda la geometría. Hoy lo medimos con una regla, no a ojo.</p>
<span class="tag">Natural Life RP</span><span class="tag">de-slop</span><span class="tag">reflejos</span></header>
<section class="reveal"><h2>La idea clave</h2>
<p>En un suelo mojado, cada punto y su reflejo están en la <b>misma vertical del mundo</b>. Al hacer la foto, todas esas verticales se juntan en un único punto de fuga (aquí, muy por debajo del encuadre porque la cámara mira un poco hacia abajo). Si la línea que une un objeto con su reflejo no apunta a ese punto, el reflejo es inventado. Es la prueba que proponen los forenses de imagen: la IA dibuja reflejos que «parecen» reflejos, pero no los calcula.</p>
<div class="kpis"><div class="kpi"><b>0,0°</b><span>desvío del reflejo real</span></div><div class="kpi"><b>{M['reflejo_falso']['media']:.1f}°</b><span>desvío medio del reflejo inventado</span></div><div class="kpi"><b>{rf['bolardo1']:.1f}°</b><span>peor caso (bolardo cercano)</span></div><div class="kpi"><b>{rf['farola']:.1f}°</b><span>la farola alta casi engaña</span></div></div></section>
<section class="reveal"><h2>Las dos fotos</h2>{FALLO}
<p>Misma escena: taller con la persiana a medio subir, cuatro bolardos y una farola de sodio. A la izquierda del deslizador, el reflejo calculado por Cycles. A la derecha, el reflejo «de IA»: el charco refleja copias desplazadas medio metro y torcidas 6°, el error típico de un generador.</p>
<div class="slider"><img src="{{{{m13-falso}}}}" alt="Reflejo inventado"><img class="top" src="{{{{m13-real}}}}" alt="Reflejo real"><div class="bar"></div><span class="lab" style="left:10px">Real</span><span class="lab" style="right:10px">Inventado</span><input type="range" min="0" max="100" value="50" aria-label="Comparar reflejo real e inventado"></div>
<p class="mut">Mira el segundo bolardo por la izquierda: en la versión inventada su reflejo sale inclinado hacia la derecha aunque el bolardo está recto. A tamaño de móvil casi no se ve; con la regla salta.</p></section>
<section class="reveal"><h2>La prueba de la regla</h2>
<p>Amarillo: la vertical que va al punto de fuga. Verde o rojo: la línea real objeto → reflejo. El número es el ángulo entre las dos.</p>
<div class="duo"><figure><img src="{{{{m13-real-lineas-s}}}}" alt="Líneas del reflejo real"><figcaption>Real: las cinco líneas caen encima de la vertical (0,0°).</figcaption></figure>
<figure><img src="{{{{m13-falso-lineas-s}}}}" alt="Líneas del reflejo inventado"><figcaption>Inventado: 4–17° de desvío.</figcaption></figure></div>
<table><tr><th>Objeto</th><th class="num">Real</th><th class="num">Inventado</th></tr>
{''.join(f"<tr><td>{k.replace('bolardo','Bolardo ').capitalize()}</td><td class='num ok'>0,0°</td><td class='num bad'>{v:.1f}°</td></tr>" for k,v in rf.items())}</table>
<p><b>Lo que enseña el dato:</b> el mismo error (medio metro y 6°) se nota mucho más en los objetos bajos y cercanos (17°) que en la farola alta (4°). Cuanto más largo es el objeto, más pequeño parece el mismo fallo. Por eso el sitio donde mirar primero es lo bajito y cerca del charco: bolardos, ruedas, bordillos.</p></section>
<section class="reveal"><h2>Técnica: cómo pedirlo para que no mienta</h2>
<ul><li><b>Que el reflejo tenga de qué ser reflejo.</b> Pide pocos objetos verticales y simples junto al agua; cuantos más, más reflejos tiene que inventar.</li>
<li><b>Cámara baja y casi horizontal.</b> Con la cámara recta, el punto de fuga se va al infinito y las verticales son paralelas: mucho más fácil de comprobar y de acertar.</li>
<li><b>Charcos rotos, no espejo.</b> Un suelo que es un espejo entero obliga a reflejarlo todo. Charcos sueltos con asfalto rugoso entre medias esconden menos y fallan menos.</li>
<li><b>Edita, no regeneres.</b> Si solo falla un reflejo, se corrige esa zona (máscara) y se conserva el resto, como en el bloque «Editar sin re-generar» del día 10.</li></ul></section>
<section><h2 class="reveal">3 prompts de director</h2>
{prompt('Nano Banana Pro · generar', 'Night documentary photograph, 35 mm lens, camera at 1.2 m height and level (no tilt), small independent car repair garage on a rainy industrial estate, metal shutter half open, warm tungsten light inside, four short steel bollards in front, one sodium streetlight on the right. Scattered puddles on rough asphalt, each puddle reflects only the objects directly above it, reflections vertically aligned with their objects. Visible sensor noise in the shadows, slight lens vignette, no people, no text, no logos. Avoid: glossy mirror floor, HDR halos, oversaturated orange.')}
{prompt('Nano Banana Pro · editar una zona (Change / Preserve / Constraints)', 'Change: only the reflection of the second bollard from the left inside the puddle; make it a straight vertical mirror image directly below the bollard, same length, slightly darker and softer than the bollard.\\nPreserve: everything else exactly as it is — framing, light, colours, grain, the other reflections.\\nConstraints: do not add objects, do not change the puddle shape, keep the noise pattern.')}
{prompt('FLUX.2 [pro] · alternativa con cámara fijada', 'Photograph, eye-level level camera, 35mm, f/4, 1/30 s, ISO 3200. A quiet garage forecourt at night after rain: half-raised steel shutter glowing warm, four bollards, a streetlight to the right. Broken puddles on matte wet asphalt; reflections fall straight down under each object. Fine luminance noise, stronger in the shadows. Muted colour, no people, no signage, no brand marks.')}
</section>
<section class="reveal"><h2>Ejercicio (10 minutos)</h2>
<div class="paso"><div class="n">1</div>Genera una escena nocturna con charcos (prompt 1) o coge cualquier imagen de IA tuya con agua en el suelo.</div>
<div class="paso"><div class="n">2</div>Ábrela en el móvil con cualquier editor que dibuje líneas. Une la punta de tres objetos con la punta de su reflejo.</div>
<div class="paso"><div class="n">3</div>Si la cámara está recta, las tres líneas deben ser verticales y paralelas. Si una se tuerce, ese reflejo es el que corriges con el prompt 2.</div></section>
<section class="reveal"><h2>Aprendizajes</h2><ul>
<li>El reflejo es una prueba de geometría: objeto y reflejo comparten vertical, y todas las verticales van al mismo punto de fuga.</li>
<li>El mismo fallo pesa más en lo bajo y cercano: 17,1° en el bolardo frente a 4,1° en la farola.</li>
<li>La cámara recta convierte la prueba en «¿son paralelas?», que se ve sin herramientas.</li></ul>
<h2>Qué mejorar</h2><ul><li>Canva sigue sin devolver imágenes: no he podido comprobar si Nano Banana acierta este reflejo de verdad. Primera tarea cuando el conector vuelva.</li>
<li>Falta la misma prueba con sombras de una sola luz (la farola): debería repetirse en el siguiente bloque.</li></ul></section>
<section class="reveal"><h2>Fuentes</h2><ul>
<li><a href="https://www.techspot.com/community/topics/ai-images-are-getting-harder-to-spot-but-physics-still-gives-them-away-if-you-know-where-to-look.297407/">TechSpot — la física aún delata a la IA (reflejos y puntos de fuga, Hany Farid)</a>, 07-05-2026</li>
<li><a href="https://www.digitaltrends.com/contributor-content/sieving-the-pixels-detecting-ai-generated-media-in-2026/">Digital Trends — Detecting AI-generated media in 2026</a>, 13-08-2026</li>
<li><a href="https://blog.google/products/gemini/prompting-tips-nano-banana-pro/">Google — 7 consejos para Nano Banana Pro</a> (sin fecha visible)</li></ul></section>'''
B=f'''<header><div class="eyebrow">IA Visual · Maratón 13-12 · Bloque 1 · De-slop por el ruido</div>
<h1>El ruido que falta</h1>
<p class="lead">Una foto real de noche tiene más ruido en las sombras que en las luces. La imagen «de IA» no tiene casi nada en las sombras, y el grano de filtro lo reparte igual en todas partes. Las dos cosas se miden.</p>
<span class="tag">Natural Life RP</span><span class="tag">de-slop</span><span class="tag">grano y halo</span></header>
<section class="reveal"><h2>La idea clave</h2>
<p>El sensor de una cámara cuenta luz, y esa cuenta tiene un error que crece con la raíz de la luz. Tras la curva de la foto, el resultado es que <b>las sombras se ven igual o más granuladas que las luces</b>. Una imagen generada suele traer las sombras limpias como plástico; y el grano de una app se pone parejo en toda la foto. Ninguna de las dos se comporta como un sensor. Los forenses lo miran en el canal de luminancia: la IA deja «parches demasiado lisos».</p>
<div class="kpis"><div class="kpi"><b>{M['foto']['cociente_sombra_luz']:.2f}</b><span>ruido sombra ÷ luz, «foto»</span></div><div class="kpi"><b>{M['slop']['cociente_sombra_luz']:.2f}</b><span>lo mismo en la versión «IA»</span></div><div class="kpi"><b>{M['sobre']['cociente_sombra_luz']:.2f}</b><span>grano de filtro parejo</span></div><div class="kpi"><b>−47 %</b><span>el anillo oscuro del halo</span></div></div></section>
<section class="reveal"><h2>Cuatro versiones del mismo recorte</h2>{FALLO}
<p>Recorte del borde del hueco iluminado, ampliado 3 veces. Parto del render limpio y fabrico las otras tres.</p>
<div class="duo"><figure><img src="{{{{m13-z-render}}}}" alt="Render limpio"><figcaption>Render limpio (punto de partida).</figcaption></figure>
<figure><img src="{{{{m13-z-slop}}}}" alt="Versión con aspecto de IA"><figcaption class="bad">«IA»: suavizado, saturación ×1,45 y claridad: halo oscuro junto al borde.</figcaption></figure>
<figure><img src="{{{{m13-z-foto}}}}" alt="Versión con ruido de sensor"><figcaption class="ok">«Foto»: ruido que depende de la luz, viñeta y 1 px de aberración.</figcaption></figure>
<figure><img src="{{{{m13-z-sobre}}}}" alt="Grano excesivo"><figcaption class="bad">Grano de filtro: fuerte y parejo. Se ve añadido.</figcaption></figure></div>
<table><tr><th>Versión</th><th class="num">Ruido sombra</th><th class="num">Ruido luz</th><th class="num">Sombra ÷ luz</th><th class="num">Saturación</th></tr>
{''.join(f"<tr{' class=win' if k=='foto' else ''}><td>{n}</td><td class='num'>{M[k]['ruido_sombra']:.2f}</td><td class='num'>{M[k]['ruido_luz']:.2f}</td><td class='num'>{M[k]['cociente_sombra_luz']:.2f}</td><td class='num'>{M[k]['saturacion']:.2f}</td></tr>" for k,n in [('render','Render limpio'),('slop','«IA»'),('sobre','Grano de filtro'),('foto','«Foto»'),('deslop','«IA» + pila de de-slop')])}</table>
<p class="mut">Ruido = desviación típica de la luminancia tras quitar el detalle grande (0–255). Sombra: suelo oscuro abajo a la izquierda; luz: pared iluminada por la farola.</p></section>
<section class="reveal"><h2>La pila de de-slop, y lo que no arregla</h2>
<p>Apliqué a la versión «IA» la misma receta que da la «foto»: bajar la saturación a ⅔ (0,64 → 0,50), ruido que depende de la luz, viñeta suave y 1 px de aberración. El ruido queda bien (sombra ÷ luz {M['deslop']['cociente_sombra_luz']:.2f}, casi igual que la «foto»).</p>
<div class="slider"><img src="{{{{m13-deslop-s}}}}" alt="Después de la pila"><img class="top" src="{{{{m13-slop-s}}}}" alt="Versión IA"><div class="bar"></div><span class="lab" style="left:10px">«IA»</span><span class="lab" style="right:10px">Tras la pila</span><input type="range" min="0" max="100" value="50" aria-label="Comparar antes y después de la pila"></div>
<p><b>Pero el halo se queda.</b> Junto al borde del hueco, el render tiene un brillo de 44,5; la versión «IA» lo hunde a 23,4 (el anillo oscuro de la «claridad»), y después de la pila sigue en 26,2. El grano tapa el plástico; el halo es una forma, y no se tapa. Se quita pidiéndolo bien desde el prompt o editando esa zona.</p></section>
<section><h2 class="reveal">3 prompts de director</h2>
{prompt('Nano Banana Pro · generar con ruido creíble', 'Night photograph shot handheld on a small-sensor camera at ISO 3200, 28 mm, 1/30 s. Garage forecourt after rain, half-open shutter glowing warm, steel bollards, sodium streetlight. Natural luminance noise, more visible in the dark areas than in the lit wall; slight vignette; muted colours. No HDR, no clarity halos around bright edges, no people, no text, no logos.')}
{prompt('GPT Image · editar solo el halo', 'Change: remove the dark halo ring around the bright garage opening so the light falls off smoothly into the dark wall.\\nPreserve: composition, colours, noise and every object exactly as they are.\\nConstraints: no sharpening, no added glow, no new elements.')}
{prompt('Negativo para FLUX / SDXL (revisa antes de culpar al prompt)', 'Negative: plastic, waxy, oversaturated, HDR, glow halo, overprocessed, CGI render\\n— NO pongas «grainy, noise, low quality» en el negativo: borra justo el grano que buscas.')}
</section>
<section class="reveal"><h2>Ejercicio (10 minutos)</h2>
<div class="paso"><div class="n">1</div>Haz con el móvil una foto de noche de tu calle sin flash. Genera otra parecida con el prompt 1.</div>
<div class="paso"><div class="n">2</div>Amplía las dos al máximo en una zona oscura y en una clara. La foto del móvil tendrá grano en la oscura; fíjate si la generada lo tiene.</div>
<div class="paso"><div class="n">3</div>Busca el borde más brillante de la generada: si hay un anillo oscuro alrededor, usa el prompt 2 en vez de añadir grano.</div></section>
<section class="reveal"><h2>Aprendizajes</h2><ul>
<li>El grano creíble depende de la luz: más en las sombras (sombra ÷ luz ≈ 1,1). La «IA» da 0,21 y el filtro parejo 0,63.</li>
<li>Pocas imperfecciones bien elegidas (3–4) ganan a una lista larga de adjetivos.</li>
<li>El grano disimula la piel de plástico, pero no quita los halos: esos se arreglan en el prompt o editando la zona.</li></ul>
<h2>Qué mejorar</h2><ul><li>La aberración de 1 px se ve demasiado al ampliar (borde cian): en la próxima, 0,5 px o solo en las esquinas.</li>
<li>Medir el halo con un perfil de borde automático, no con una franja elegida a mano.</li>
<li>Probar con imágenes reales de Canva en cuanto el conector devuelva trabajos.</li></ul></section>
<section class="reveal"><h2>Fuentes</h2><ul>
<li><a href="https://www.promptzone.com/cillian_yoon/prompting-deliberate-imperfection-for-realistic-ai-photos-3129">PromptZone — Prompting deliberate imperfection</a>, 19-09-2026 (3–4 imperfecciones; el negativo que borra el grano)</li>
<li><a href="https://www.digitaltrends.com/contributor-content/sieving-the-pixels-detecting-ai-generated-media-in-2026/">Digital Trends — luminancia y parches demasiado lisos</a>, 13-08-2026</li>
<li><a href="https://www.techspot.com/community/topics/ai-images-are-getting-harder-to-spot-but-physics-still-gives-them-away-if-you-know-where-to-look.297407/">TechSpot — la física aún delata a la IA</a>, 07-05-2026</li></ul></section>'''
open('build/m13-a.src.html','w').write(pagina('IA Visual · Maratón 2026-12-13 · Bloque 1 — El charco que miente',A))
open('build/m13-b.src.html','w').write(pagina('IA Visual · Maratón 2026-12-13 · Bloque 1 — El ruido que falta',B))
