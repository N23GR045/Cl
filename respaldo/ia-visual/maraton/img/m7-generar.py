# Maratón IA Visual 2026-12-11 · Bloque 2 — genera las dos piezas HTML a partir de los renders y medidas de m7
import json, base64, io, os, html
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, 'm7'); OUT = os.path.join(H, '..')
def b64(p, w=520, q=82):
    im = Image.open(os.path.join(M, p)).convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    bio = io.BytesIO(); im.save(bio, 'JPEG', quality=q); return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()
med = json.load(open(os.path.join(M, 'medidas.json')))
e = html.escape

CSS = """
:root{color-scheme:dark;--bg:#111214;--panel:#1a1b1f;--line:#2c2d33;--ink:#ECEAE4;--mute:#a7a59e;--acc:#FFC83D;--rojo:#ff8f7a;--verde:#6fd49a}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
h1,h2,h3{font-family:Archivo,Inter,sans-serif;letter-spacing:-.02em;line-height:1.08;margin:0}
h1{font-size:clamp(32px,5vw,50px);font-weight:800}h2{font-size:clamp(24px,3vw,32px);font-weight:800;margin-bottom:14px}h3{font-size:19px;font-weight:700;margin-bottom:6px}
p{margin:0 0 12px}a{color:var(--acc)}code{font-family:'IBM Plex Mono',monospace;font-size:.92em;color:var(--acc)}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px)}.band+.band{border-top:1px solid var(--line)}
.wrap{max-width:1240px;margin:0 auto}.kicker{color:var(--acc);font-weight:600;margin-bottom:10px}.lead{font-size:18px;max-width:68ch;margin-top:12px}
.sel{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 14px}
.sel button{font:600 15px Inter,sans-serif;background:var(--panel);color:var(--ink);border:1px solid #3a3b42;border-radius:10px;min-height:46px;padding:0 16px;cursor:pointer}
.sel button:hover{border-color:var(--acc)}.sel button[aria-pressed=true]{background:var(--acc);color:#111214;border-color:var(--acc)}
.sel button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.hoja{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;background:#1d1d20;border:1px solid var(--line);border-radius:14px;padding:12px}
@media(min-width:760px){.hoja{grid-template-columns:repeat(4,minmax(0,1fr))}}
.hoja figure{margin:0;position:relative}.hoja img{width:100%;display:block;border-radius:8px;transition:opacity .35s ease}
.hoja figcaption,.caras figcaption{font-size:13px;color:var(--mute);margin-top:4px}
.caras{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:10px}.caras figure{margin:0}.caras img{width:100%;border-radius:8px;display:block}
.dos{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}@media(min-width:820px){.dos{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.tres{display:grid;grid-template-columns:minmax(0,1fr);gap:18px}@media(min-width:900px){.tres{grid-template-columns:repeat(3,minmax(0,1fr))}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
.pasos{margin:0;padding-left:22px}.pasos li{margin-bottom:10px}ul.limpia{padding-left:20px;margin:0}ul.limpia li{margin-bottom:8px}
pre{background:#0b0b0d;border:1px solid var(--line);border-radius:10px;padding:14px;font:14px/1.55 'IBM Plex Mono',ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0}
.modelo{display:inline-block;background:#2a2416;color:var(--acc);border-radius:8px;padding:2px 10px;font-weight:600;font-size:14px}
.anclas{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;margin-top:14px}
.ancla{display:flex;gap:12px;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.sw{width:34px;height:34px;border-radius:8px;flex:none;border:1px solid #0006}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;margin-top:8px}
th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--mute);font-weight:600}td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
.ok{color:var(--verde)}.mal{color:var(--rojo)}.reg{color:var(--acc)}.peq{font-size:14px;color:var(--mute)}
.comp{position:relative;border-radius:12px;overflow:hidden;max-width:560px;margin-inline:auto;aspect-ratio:4/5;background:#000;touch-action:pan-y}
.comp img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.comp .top{clip-path:inset(0 0 0 var(--x,50%))}.comp .raya{position:absolute;top:0;bottom:0;left:var(--x,50%);width:2px;background:var(--acc);box-shadow:0 0 0 1px #0008}
.comp .et{position:absolute;top:10px;font:600 13px Inter;background:#000a;padding:3px 9px;border-radius:6px}.comp .et.i{left:10px}.comp .et.d{right:10px}
input[type=range]{width:100%;max-width:560px;display:block;margin:12px auto 0;accent-color:var(--acc);min-height:32px}
.fade{animation:entra .6s cubic-bezier(.2,.7,.2,1) both}@keyframes entra{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.fade{animation:none}.hoja img{transition:none}}
"""
HEAD = """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet"><style>{css}</style></head><body>"""

FUENTES = [
 ('fal — AI Character Consistency: Prompts &amp; Workflows', 'https://fal.ai/learn/tools/ai-character-consistency', '22-9-2026, guía de un fabricante', '«Big features survive almost anything, while the small ones fail first»'),
 ('Kapwing — How to Create a Character Reference Sheet With AI', 'https://www.kapwing.com/resources/how-to-create-a-character-reference-sheet-with-ai/', '19-8-2026', '«AI has to invent anything it cannot see.»'),
 ('Figma — AI character consistency across scenes', 'https://www.figma.com/resource-library/ai-character-consistency/', 'sin fecha visible, fabricante', '«Check new generations against the character sheet.»'),
 ('IMG.LY — Why AI Can\'t Hold a Character Across Scenes (benchmark de 26 modelos)', 'https://img.ly/ai-benchmarks/findings/consistency/', 'sin fecha, © 2026, fabricante', '«Make identity an asset, not a prompt.»'),
 ('SelfieLab — Nano Banana Pro: Master Character Consistency Prompts', 'https://selfielabstudio.com/blog/nano-banana-pro-master-character-consistency-prompts-20260302', 'modificado 6-8-2026; sus porcentajes no tienen fuente', '«Always include 3-5 anti-drift terms»'),
]
def fuentes():
    return '<ul class="limpia">' + ''.join(f'<li><a href="{u}">{t}</a> ({f}): {q}</li>' for t, u, f, q in FUENTES) + '</ul>'
def prompts(lista):
    return '<div class="tres" style="margin-top:18px">' + ''.join(
        f"<div class='card'><span class='modelo'>{e(m)}</span><h3 style='margin-top:10px'>{e(t)}</h3><p class='peq'>{e(d)}</p><pre>{e(p)}</pre></div>" for m, t, d, p in lista) + '</div>'

# ---------------- PIEZA A: hoja de personaje ----------------
vistas = [('frente', 'Frente'), ('tresq', 'Tres cuartos'), ('perfil', 'Perfil'), ('espalda', 'Espalda')]
plana = {n: b64(f'hoja-{n}.png', 420) for n, _ in vistas}
dura = {n: b64(f'dura-{n}.png', 420) for n, _ in vistas}
caras = [(b64(f'hoja-cara-{n}.png', 360), t) for n, t in (('frente', 'Cabeza, frente'), ('tresq', 'Cabeza, tres cuartos'), ('nuca', 'Nuca: el nudo del pañuelo'))]
ANCLAS = [('#F2A80D', 'Pañuelo amarillo', 'cinta en la frente, nudo detrás con una punta caída'), ('#4A5226', 'Mono verde oliva', 'mangas remangadas por encima del codo'),
          ('#F25A0D', 'Dos franjas naranjas', 'solo en la espalda, a la altura de los riñones'), ('#B3100D', 'Trapo rojo', 'bolsillo trasero derecho, asomando'),
          ('#5E3A1F', 'Botas marrones', 'puntera ancha, caña corta'), ('#CC8C78', 'Cicatriz', 'ceja izquierda, en diagonal')]
SPEC = ("Rita, tow-truck mechanic, about 40, short dark curly hair, a mustard-yellow headband tied at the back with one loose tail, "
        "olive-green work overalls with sleeves rolled above the elbow, two orange reflective stripes across the lower back only, "
        "a red rag hanging from the right back pocket, wide-toe brown boots, a small diagonal scar through the left eyebrow")
PA = [
 ('Nano Banana Pro', 'De retrato aprobado a hoja 4 × 2', 'Una sola imagen fuente; luz plana para no hornear sombras en la cara.',
  f"Using the attached approved portrait as the only identity source, create a character turnaround sheet of the same person: {SPEC}. "
  "Top row full body, same height and scale: front, three-quarter, left profile, back. Bottom row head-and-shoulders crops of the same four angles. "
  "Plain warm-grey seamless background, flat shadowless studio light, neutral relaxed pose, arms slightly away from the body. "
  "Identical face, hair and outfit in every panel. No text, no labels, no logos."),
 ('Midjourney V8', 'Expresiones sin perder la mandíbula', 'Omni Reference con el panel frontal; peso moderado para que la expresión pueda cambiar.',
  "head-and-shoulders expression sheet of the same woman, 3 panels in a row: calm, laughing with eyes half closed, annoyed with one eyebrow raised, "
  "mustard-yellow headband, short dark curly hair, scar through the left eyebrow, flat even light, plain warm-grey background "
  "--oref <url-del-panel-frontal> --ow 250 --ar 3:1 --no text, logos, extra people"),
 ('GPT Image (edición)', 'Proponer la espalda y aprobarla', 'La IA inventa lo que no ve: la vista trasera es una propuesta que se aprueba o se corrige.',
  "Change: show this exact character from directly behind, full body, same pose and scale.\n"
  "Preserve: face shape, hair volume, headband colour, overall colour and proportions from the reference.\n"
  "Constraints: the headband knot sits centred at the back with one tail falling to the left; exactly two horizontal orange reflective stripes at the lower back; "
  "a red rag from the RIGHT back pocket; no text, no logos, plain warm-grey background."),
]
A_HTML = HEAD.format(t='IA Visual · Maratón 2026-12-11 · Bloque 2 — Hoja de personaje', css=CSS) + f"""
<header class="band"><div class="wrap fade">
<div class="kicker">Maratón IA Visual · 11 dic 2026 · Bloque 2 de 4 · Hoja de personaje</div>
<h1>Rita, la de la grúa: una hoja que fija quién es</h1>
<p class="lead">Personaje original para Natural Life RP. Antes de pedirle nada a la IA, una maqueta 3D fija las proporciones y la ropa, y seis señas pequeñas (las que antes se pierden) la hacen reconocible desde cualquier ángulo. Cambia la luz para ver por qué la hoja se ilumina plana.</p>
<div class="sel" role="group" aria-label="Luz de la hoja"><button type="button" aria-pressed="true" data-l="plana">Luz plana (la buena)</button><button type="button" aria-pressed="false" data-l="dura">Luz lateral dura (antiejemplo)</button></div>
<div class="hoja">{''.join(f'<figure><img data-v="{n}" src="{plana[n]}" alt="Rita, vista {t.lower()}" width="420" height="840"><figcaption>{t}</figcaption></figure>' for n, t in vistas)}</div>
<div class="caras">{''.join(f'<figure><img src="{s}" alt="{t}" loading="lazy" width="360" height="360"><figcaption>{t}</figcaption></figure>' for s, t in caras)}</div>
<p class="peq" style="margin-top:10px">Render propio en Blender (Cycles en CPU, cámara ortográfica, misma escala en las cuatro vistas). Maqueta de proporciones, no imagen final: la piel la pondrá el modelo de imagen.</p>
</div></header>
<section class="band"><div class="wrap">
<h2>Las seis anclas de Rita</h2><p class="lead" style="margin-top:0">Lo grande (pelo, mono) aguanta casi cualquier generación; lo pequeño falla primero. Por eso cada seña pequeña tiene sitio fijo y se escribe igual en todos los prompts.</p>
<div class="anclas">{''.join(f'<div class="ancla"><span class="sw" style="background:{c}"></span><div><strong>{t}</strong><br><span class="peq">{d}</span></div></div>' for c, t, d in ANCLAS)}</div>
<h3 style="margin-top:22px">Ficha que se pega tal cual (nunca se reescribe)</h3><pre>{e(SPEC)}</pre>
</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Idea clave</h2><p>Una hoja de personaje no es un dibujo bonito: es <strong>la referencia contra la que se comprueba todo lo demás</strong>. Si cada imagen nueva se compara con la anterior, los cambios pequeños se suman; si se compara con la hoja, no.</p>
<p>Tres reglas que salieron de la búsqueda y se confirman en la maqueta:</p><ul class="limpia"><li><strong>Una sola imagen fuente.</strong> Guardar «la segunda mejor» acaba creando dos Ritas distintas.</li><li><strong>Luz plana.</strong> Con la luz lateral la mitad del mono pasa a casi negro y el modelo copiará esa sombra como si fuera parte de la ropa.</li><li><strong>La espalda se diseña.</strong> En la primera maqueta la nuca salía calva y el nudo del pañuelo no existía: lo que no se ve, la IA (o tú) lo inventa.</li></ul></div>
<div><h2>Técnica, paso a paso</h2><ol class="pasos"><li><strong>Define las anclas</strong> (6 como máximo): color, sitio y forma de cada una.</li><li><strong>Maqueta de proporciones</strong> en Blender o con un muñeco: 7 cabezas de alto, mismas medidas en todas las vistas.</li><li><strong>Retrato fuente</strong> en el modelo de imagen y aprobado una sola vez.</li><li><strong>Hoja 4 × 2</strong> (cuerpo y cabeza en frente, ¾, perfil y espalda) con luz plana y fondo gris.</li><li><strong>Expresiones</strong> aparte: las muecas fuertes deforman mandíbula y ojos.</li><li><strong>Versiona</strong> cuando cambie el vestuario: <code>Rita_v1_mono</code>, <code>Rita_v2_invierno</code>.</li></ol></div>
</div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2>{prompts(PA)}</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Revisión de las imágenes</h2><ul class="limpia"><li><strong>Manos:</strong> manoplas de maqueta, a propósito; en la imagen final hay que pedir y revisar los cinco dedos.</li><li><strong>Ojos:</strong> dos puntos simétricos, bien colocados en las cuatro vistas.</li><li><strong>Texto, marcas y logos:</strong> ninguno.</li><li><strong>Aspecto plástico:</strong> total, es una maqueta; sirve para proporciones y vestuario, no como imagen para publicar.</li><li><strong>Fallos encontrados:</strong> en la nuca, el pañuelo atraviesa el pelo en dos puntos; y las franjas naranjas salen partidas en cuatro trozos y asoman por los costados en la vista frontal (son cajas rectas que no siguen la curva del torso). Para la IA, la ficha manda: dos franjas continuas solo en la espalda.</li><li><strong>Canva generate-image</strong> volvió a fallar (respuesta sin <code>jobId</code>, sexto fallo seguido), así que no hay imagen generada con IA en esta pieza.</li></ul></div>
<div><h2>Ejercicio (20 min)</h2><ol class="pasos"><li>Elige un personaje tuyo del servidor y escribe sus 6 anclas con color HEX y sitio exacto.</li><li>Genera el retrato fuente con el primer prompt y apruébalo.</li><li>Pide la hoja 4 × 2 y marca con un círculo cada ancla que falte o cambie de sitio.</li><li>Corrige solo esas zonas con el tercer prompt (Change / Preserve / Constraints), sin re-generar la hoja entera.</li></ol>
<h2 style="margin-top:22px">Aprendizajes</h2><ul class="limpia"><li>Las señas pequeñas y asimétricas (trapo a la derecha, cicatriz a la izquierda) son las que mejor delatan una deriva… y las que antes se pierden.</li><li>La maqueta 3D ahorra discusiones: proporciones y escala ya no dependen del modelo.</li><li>La luz plana es fea a propósito: es una herramienta, no una foto.</li></ul>
<h2 style="margin-top:22px">Qué mejorar</h2><ul class="limpia"><li>Pasar la maqueta por un modelo de imagen real (imagen a imagen) en cuanto Canva responda, para ver qué anclas sobreviven.</li><li>Arreglar el cruce pañuelo-pelo en la nuca y dar forma a las manos.</li><li>Añadir una fila de expresiones con la cara modelada (ahora la cara es neutra).</li></ul></div>
</div></section>
<section class="band"><div class="wrap"><h2>Fuentes (búsqueda de hoy)</h2>{fuentes()}</div></section>
<script>
const P={json.dumps(plana)},D={json.dumps(dura)};
document.querySelectorAll('.sel button').forEach(b=>b.addEventListener('click',()=>{{
 document.querySelectorAll('.sel button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 const S=b.dataset.l==='dura'?D:P; document.querySelectorAll('.hoja img').forEach(i=>{{i.style.opacity=.15;setTimeout(()=>{{i.src=S[i.dataset.v];i.style.opacity=1}},180)}});
}}));
</script></body></html>"""
open(os.path.join(OUT, '2026-12-11_bloque-2_hoja-de-personaje.html'), 'w').write(A_HTML)

# ---------------- PIEZA B: el mismo personaje en tres escenas ----------------
esc = [('taller', 'Taller (fluorescente frío)'), ('noche', 'Calle de noche (sodio + azul)'), ('cafeteria', 'Cafetería (cálida)')]
img = {n: dict(b=b64(f'escena-{n}.png', 560), c=b64(f'corregida-{n}.png', 560)) for n, _ in esc}
deriva = b64('deriva-noche.png', 560)
import math
def hue(l): return round(math.degrees(math.atan2(l[2], l[1])) % 360, 1)
filas = ''
for n, t in esc:
    r = med['escenas'][n]
    filas += f"<tr><td>{t}</td><td class='n'><span class='sw' style='display:inline-block;width:16px;height:16px;vertical-align:-3px;background:rgb{tuple(int(x) for x in r['mono_bruto'])}'></span> {r['lab_bruto'][0]}</td><td class='n'><span class='sw' style='display:inline-block;width:16px;height:16px;vertical-align:-3px;background:rgb{tuple(int(x) for x in r['mono_corr'])}'></span> {r['lab_corr'][0]}</td><td class='n'>{hue(r['lab_corr'])}°</td></tr>"
def cls(v): return 'ok' if v < 5 else ('reg' if v < 10 else 'mal')
pares = ''.join(f"<tr><td>{p['par']}</td><td class='n {cls(p['de_bruto'])}'>{p['de_bruto']}</td><td class='n {cls(p['de_corr'])}'>{p['de_corr']}</td></tr>" for p in med['pares'])
PB = [
 ('Nano Banana Pro', 'Escena nueva: la identidad va en la imagen, no en el texto', 'Con referencia adjunta, el prompt describe solo la situación.',
  "Use the attached character sheet as the identity reference. Place this exact character in a small tyre workshop at night: she kneels next to a flat tyre, "
  "holding a lug wrench, cool fluorescent ceiling light, wet concrete floor, a red tool cabinet in the background. Keep her outfit and every detail from the sheet. "
  "Photographic, 35 mm, eye level. No text, no logos."),
 ('Seedream 5.0 Pro', 'Varias referencias por plano', 'Mejor nota del banco de pruebas de IMG.LY (4,86/5); referencias elegidas según el ángulo del plano.',
  "[image 1] front panel of the character sheet, [image 2] back panel. The same woman from image 1 walks away from the camera along a rainy street under orange sodium lamps; "
  "her back must match image 2: headband knot centred, two orange stripes at the lower back, red rag in the right back pocket. Cinematic, 28 mm, no text, no logos."),
 ('GPT Image (edición con máscara)', 'Arreglar la deriva sin re-generar', 'Si el mono vira de color, se corrige solo esa zona con la hoja como referencia.',
  "Change: recolour only the overalls inside the mask to the olive green of the reference sheet (#4A5226 under neutral light), keeping the current scene lighting on them.\n"
  "Preserve: face, hair, headband, skin, background, shadows and grain exactly.\n"
  "Constraints: do not change folds or shape; nothing outside the mask changes."),
]
dn = med['deriva']
B_HTML = HEAD.format(t='IA Visual · Maratón 2026-12-11 · Bloque 2 — El mismo personaje en tres escenas', css=CSS) + f"""
<header class="band"><div class="wrap fade">
<div class="kicker">Maratón IA Visual · 11 dic 2026 · Bloque 2 de 4 · Hoja de personaje en uso</div>
<h1>¿Es el mismo mono en las tres escenas?</h1>
<p class="lead">Rita en el taller, en la calle de noche y en la cafetería. La ropa es idéntica (es el mismo modelo 3D) y aun así parece de tres colores. Una carta gris del 18 % en cada escena permite separar «ha cambiado la luz» de «ha cambiado la ropa». Arrastra para ver el antes y el después.</p>
<div class="sel" role="group" aria-label="Escena">{''.join(f'<button type="button" aria-pressed="{str(i==0).lower()}" data-e="{n}">{t}</button>' for i, (n, t) in enumerate(esc))}<button type="button" aria-pressed="false" data-e="deriva">Deriva simulada</button></div>
<div class="comp" id="comp"><img id="ib" alt="Escena en bruto"><img id="ic" class="top" alt="Escena con el blanco equilibrado"><span class="raya"></span><span class="et i" id="eti">Bruto</span><span class="et d" id="etd">Con la carta gris</span></div>
<input type="range" id="rg" min="0" max="100" value="50" aria-label="Comparar antes y después">
<p class="peq" id="nota" style="text-align:center;margin-top:8px"></p>
</div></header>
<section class="band"><div class="wrap dos">
<div><h2>Las medidas</h2><p>Color medio del mono (máscara del propio render) y diferencia de color ΔE2000 entre escenas. Por debajo de 5 se lee como «el mismo»; de 5 a 10, dudoso; más de 10, otra prenda.</p>
<div class="scroll"><table><thead><tr><th>Escena</th><th>Mono en bruto (L*)</th><th>Corregido (L*)</th><th>Tono corregido</th></tr></thead><tbody>{filas}</tbody></table></div>
<div class="scroll" style="margin-top:14px"><table><thead><tr><th>Par</th><th>ΔE en bruto</th><th>ΔE con carta</th></tr></thead><tbody>{pares}</tbody></table></div></div>
<div><h2>Lo que dicen los números</h2><ul class="limpia"><li><strong>Una sola luz: la carta lo arregla.</strong> Taller y cafetería pasan de <span class="reg">9,0</span> a <span class="ok">3,7</span>: el mono vuelve a ser el mismo.</li><li><strong>Luz mezclada: la carta no basta.</strong> La calle de noche tiene sodio naranja por un lado y azul por el otro; una corrección global la deja en <span class="mal">11,4</span> frente al taller. Hace falta corregir por zonas o reiluminar.</li><li><strong>El ΔE medio no ve todas las derivas.</strong> Al girar el tono del mono 35° (como haría una re-generación), el ΔE frente a la misma escena es solo <span class="ok">4,0</span>, porque el oliva tiene poco color. Lo que sí salta es el <strong>ángulo de tono</strong>: de 124,6° a 147,3°. En prendas apagadas, vigila el tono además del ΔE.</li></ul></div>
</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Idea clave</h2><p>La consistencia se comprueba <strong>contra la hoja y con luz neutra</strong>, nunca a ojo entre dos escenas con luces distintas. El método del servidor: genera en luz neutra, comprueba, y reilumina después.</p></div>
<div><h2>Técnica, paso a paso</h2><ol class="pasos"><li>Mete una carta gris (o un objeto gris conocido) en cada escena de prueba.</li><li>Equilibra el blanco con ella y mide el color de cada ancla.</li><li>Regla de aprobado: ΔE &lt; 5 <em>y</em> tono a menos de 10° de la hoja.</li><li>Si falla, arregla con máscara (tercer prompt), no re-generes toda la imagen.</li><li>Con luz mezclada, comprueba en una versión con luz neutra y reilumina al final.</li></ol></div>
</div></section>
<section class="band"><div class="wrap"><h2>Tres prompts de director</h2>{prompts(PB)}</div></section>
<section class="band"><div class="wrap dos">
<div><h2>Revisión de las imágenes</h2><ul class="limpia"><li><strong>Manos y ojos:</strong> maqueta; sin dedos que contar. En una imagen real, revisar la mano que sujeta la llave.</li><li><strong>Texto, marcas y logos:</strong> ninguno; la carta gris no lleva nada escrito.</li><li><strong>Aspecto plástico:</strong> sí, es 3D sin texturas; sirve para medir, no para publicar.</li><li><strong>Escena de noche:</strong> el primer render dejaba a Rita casi negra detrás de una fachada; se movieron la fachada y la farola y se repitió.</li></ul></div>
<div><h2>Ejercicio (15 min)</h2><ol class="pasos"><li>Coge tres imágenes de un mismo personaje tuyo con luces distintas.</li><li>Recorta un trozo de su prenda principal en cada una y mira el tono en cualquier cuentagotas (HSL).</li><li>Si el tono baila más de 10°, decide: ¿luz o deriva? Si hay algo gris en la escena, úsalo de referencia.</li></ol>
<h2 style="margin-top:22px">Aprendizajes</h2><ul class="limpia"><li>Con una sola luz, la carta gris separa luz y ropa casi por completo.</li><li>Con luz mezclada, ninguna corrección global vale: hay que medir en luz neutra.</li><li>En colores apagados, el ángulo de tono avisa antes que el ΔE.</li></ul>
<h2 style="margin-top:22px">Qué mejorar</h2><ul class="limpia"><li>Corrección por zonas (dos cartas, una por luz) en la escena de noche y medir otra vez.</li><li>Añadir al control las otras anclas (pañuelo y franjas), no solo el mono.</li><li>Repetir con imágenes de IA reales cuando Canva vuelva a responder.</li></ul></div>
</div></section>
<section class="band"><div class="wrap"><h2>Fuentes (búsqueda de hoy)</h2>{fuentes()}<p class="peq" style="margin-top:12px">Pieza hermana: «Hoja de personaje» de este mismo bloque. Script y medidas en el respaldo (<code>img/m7-*</code>).</p></div></section>
<script>
const I={json.dumps(img)}, DER={json.dumps(deriva)};
const notas={{taller:'Taller: la carta quita el tinte azul; el mono vuelve al oliva de la hoja.',noche:'Noche: el lado naranja y el lado azul no se arreglan con una sola corrección.',cafeteria:'Cafetería: la carta quita el tinte cálido; ΔE con el taller 3,7.',deriva:'Izquierda: noche corregida. Derecha: el mismo plano con el mono «re-generado» 35° más verde azulado. ΔE 4,0; tono +22,7°.'}};
const eti=document.getElementById('eti'), etd=document.getElementById('etd'), c=document.getElementById('comp'), ib=document.getElementById('ib'), ic=document.getElementById('ic'), rg=document.getElementById('rg');
function ver(k){{ if(k==='deriva'){{ib.src=I.noche.c;ic.src=DER;eti.textContent='Corregida';etd.textContent='Con deriva';}} else {{ib.src=I[k].b;ic.src=I[k].c;eti.textContent='Bruto';etd.textContent='Con la carta gris';}}
 document.getElementById('nota').textContent=notas[k]; document.querySelectorAll('.sel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.e===k)); }}
document.querySelectorAll('.sel button').forEach(b=>b.addEventListener('click',()=>ver(b.dataset.e)));
rg.addEventListener('input',()=>c.style.setProperty('--x',rg.value+'%'));
function arr(ev){{const r=c.getBoundingClientRect();const v=Math.max(0,Math.min(100,(ev.clientX-r.left)/r.width*100));rg.value=v;c.style.setProperty('--x',v+'%');}}
c.addEventListener('pointerdown',ev=>{{c.setPointerCapture(ev.pointerId);arr(ev);c.onpointermove=arr}});c.addEventListener('pointerup',()=>c.onpointermove=null);
ver('taller');
</script></body></html>"""
open(os.path.join(OUT, '2026-12-11_bloque-2_mismo-personaje-tres-escenas.html'), 'w').write(B_HTML)
print('ok')
