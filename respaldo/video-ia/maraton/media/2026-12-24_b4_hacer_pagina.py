# Genera la página del bloque 4 con el animatic y los fotogramas incrustados.
import base64, html, json, sys, subprocess
from pathlib import Path
F = Path('/home/claude/b4tmp'); OUT = Path(sys.argv[1]); MP4 = Path(sys.argv[2])


def webp(n, w=300):
    p = Path(f'/home/claude/b4/k{n}.webp')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(F / f'f{n:03d}.png'), '-vf', f'scale={w}:-1',
                    '-q:v', '72', str(p)], check=True)
    return 'data:image/webp;base64,' + base64.b64encode(p.read_bytes()).decode()


video = 'data:video/mp4;base64,' + base64.b64encode(MP4.read_bytes()).decode()
poster = webp(36, 360)

planos = [
    (4, '0–1 s', 'Oscuridad que duda', 'Calle mojada, todo apagado y lluvia contra el frío del cielo. La farola del fondo parpadea una vez (0,6 s) y se rinde.',
     'Lluvia; un chasquido débil, lejano.'),
    (20, '1–4 s', 'La luz viene hacia ti', 'Seis farolas se encienden de la más lejana a la más cercana, una cada 0,6 s. La cámara avanza despacio por la acera: va a su encuentro.',
     'Un relé por farola, cada uno más cerca y más fuerte; el zumbido crece.'),
    (40, '4–5 s', 'La última es la tuya', 'La farola más cercana entra arriba a la derecha: una mancha ámbar rectangular. Ese hueco y ese color son el pegamento del corte.',
     'Zumbido pleno; la lluvia sigue igual (raccord sonoro).'),
    (54, '5–10 s', 'Alguien ha llegado', 'Corte por forma y color: la ventana ocupa el sitio y el ámbar de la farola. A los 6,5 s se enciende. Sin personas: la ventana dice «aquí vive alguien».',
     'Interruptor de casa (timbre más agudo: otro sitio). En 9,5 s entra la ciudad: J-cut.'),
    (100, '10–15 s', 'La ciudad abre', 'Picado de toda la calle encendida; la cámara sube. A los 12 s, otra ventana. En 12,5 s el montaje pone «LA CIUDAD ABRE».',
     'Murmullo de ciudad, segundo interruptor y un golpe grave bajo el rótulo.'),
]
tarjetas = ''.join(f'''<li><img src="{webp(n)}" alt="Fotograma del previs: {html.escape(t)}" width="300" height="533">
<div><b>{tc} · {html.escape(t)}</b><p>{html.escape(d)}</p><p class="s">Sonido: {html.escape(s)}</p></div></li>''' for n, tc, t, d, s in planos)

veo = """[Clip 1 · 8 s · 9:16 · 1080p]
Night, a narrow wet European street of old brick facades, light rain clearly
visible as fine streaks against the lamp glow. Six iron street lamps along
the right sidewalk, all OFF. Lighting: cold moonlight 6500K from above-left,
deep blue sky; the only warm light in the whole film is sodium amber 2700K.
Camera: low, at sidewalk level, 35mm, slow dolly forward along the sidewalk.
00:00-00:01 Everything dark. The farthest lamp flickers once and goes out.
00:01-00:05 The lamps turn ON one by one, from the farthest to the nearest,
  one every 0.6 seconds: the light travels toward the camera.
00:05-00:08 The nearest lamp glows in the upper right of frame, an amber
  rectangle; its pool of light shines on the wet asphalt.
Audio: steady rain; one electrical relay click per lamp, each closer and
louder; a mains hum that grows with every lamp. No music, no voices.
No people, no text, no logos.

[Clip 2 · 8 s · 9:16 · 1080p · start frame = last frame of clip 1 ⇢ cut]
Same street, same rain, same light recipe (6500K moon, 2700K amber).
00:00-00:02 Close shot of a dark brick facade: one dark window sits exactly
  where the lamp was in the previous shot, same size, upper right.
00:02 The window lights up warm amber 2700K, warm curtain behind the glass.
00:02-00:05 Hold. Raindrops cross the glow.
00:05-00:08 High angle crane up over the whole street, all lamps on;
  at 00:07 a second window lights up further down.
Audio: rain; a small domestic light-switch click at 00:02; from 00:04 a soft
distant city murmur fades in BEFORE the crane shot (J-cut); a low boom at 00:07.
Keep 1 s of clean ambience at the end for the edit. No people, no text."""

seed = """Duración y formato se ponen en la página de generación: 15 s, 9:16, 720p.
[Estilo fijo] Noche de lluvia en una calle estrecha de ladrillo, asfalto
mojado y lluvia visible. Receta de luz fija en todas las etapas: luna fría
6500 K desde arriba a la izquierda; el único cálido es ámbar de sodio 2700 K.
Fotorrealista, 35 mm, sin personas, sin texto, sin marcas.

Etapa 1 (0–5 s) · Evento principal: seis farolas de la acera derecha se
encienden de la más lejana a la más cercana; la cámara avanza baja por la
acera. Sonido: <relé eléctrico en cada farola, cada vez más cerca>
<zumbido que crece> <lluvia constante>.
Estado final: la farola más cercana, rectángulo ámbar arriba a la derecha.

Etapa 2 (5–10 s) · Corte: una ventana oscura ocupa el mismo sitio y tamaño
que esa farola. A los 6,5 s se enciende en ámbar. Sonido: <clic de
interruptor de casa> <lluvia>; desde los 9,5 s <murmullo lejano de ciudad>
entra antes del corte.
Estado final: la ventana encendida, la lluvia cruzando su luz.

Etapa 3 (10–15 s) · Evento principal: picado que sube sobre toda la calle
encendida; a los 12 s otra ventana se enciende. Sonido: <murmullo de
ciudad> <clic> <golpe grave a los 12,5 s>.
Estado final: plano general quieto, un segundo de ambiente limpio.
[Mantener coherencia] misma calle, misma lluvia, misma receta de luz."""

auditoria = [
    ('Receta de luz escrita igual en los dos modelos (kelvin)', 'Sí', 'Sí'),
    ('Una sola acción principal por tramo', 'Sí', 'Sí (3 etapas, en el rango de 3–4 por 15 s)'),
    ('Sonido pegado al evento que lo produce', 'Sí', 'Sí, con <> para efectos'),
    ('Pegamento del corte descrito (sitio, tamaño y color)', 'Sí, más fotograma de inicio', 'Sí, solo con texto: riesgo medio'),
    ('Colchón de ambiente para el J-cut', '1 s al final', '1 s al final'),
    ('Rótulo y datos fuera del modelo', 'Sí', 'Sí'),
    ('Sin personas reales, marcas ni voces', 'Sí', 'Sí'),
    ('Duración en el prompt', '8 + 8 s (límite de Veo)', 'No: se fija en la página, como pide la guía'),
]
filas = ''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>' for a, b, c in auditoria)

fuentes = [
    ('Luma · Seedance 2.5 prompting guide (30-07-2026): marcas de tiempo, 3–4 tiempos por 15 s y sonido junto al evento', 'https://lumalabs.ai/learning-center/articles/seedance-2-5-prompting-guide'),
    ('Magnific · Seedance 2.5 prompts: 6 tests (act. 07-09-2026): etapas con evento principal y estado final; <> para efectos', 'https://www.magnific.com/blog/seedance-2-5-review/'),
    ('VEED · Kling AI prompting guide 2026: «street lights gradually illuminating», máximo tres acciones por prompt', 'https://www.veed.io/learn/kling-ai-prompting-guide'),
    ('Skywork · Veo 3.1 lighting & camera prompt tricks (2025, referencia): fuente, calidad y color; una dirección de luz principal', 'https://skywork.ai/blog/ai-video/veo-3-1-lighting-camera-prompt-tricks/'),
    ('Google Cloud · Ultimate prompting guide for Veo 3.1', 'https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1'),
    ('Kling · AI video lighting prompts', 'https://kling.ai/blog/ai-video-lighting-prompts-volumetric-golden-hour'),
    ('Serge Shima · visual-skills (CC BY 4.0): dramaturgy.md', 'https://github.com/smixs/visual-skills'),
]
lis = ''.join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in fuentes)

doc = f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vídeo IA · Maratón 2026-12-24 · Bloque 4 — La calle se enciende</title>
<meta name="claude:search" content="Ficha de entrenamiento de vídeo con IA: tráiler vertical de 15 segundos en el que las farolas de una calle lluviosa se encienden hacia la cámara y una ventana se ilumina. Incluye animatic hecho en Blender con sonido guía, storyboard plano a plano, prompts auditados para Veo 3.1 y Seedance 2.5, ejercicio y aprendizajes. Fondo negro con acento amarillo.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#000;--ink:#ecebe6;--mut:#9a988f;--ac:#FFC83D;--li:#1b1a17}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Archivo,system-ui,sans-serif;overflow-x:clip}}
main{{max-width:1180px;margin:auto;padding:0 18px 60px}}
h1{{font-size:clamp(34px,6vw,52px);line-height:1.05;margin:.2em 0}}h2{{font-size:28px;margin:56px 0 12px}}
a{{color:var(--ac)}}.mut{{color:var(--mut);font-size:15px}}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:32px;align-items:center;padding-top:28px}}
video{{width:100%;max-width:380px;aspect-ratio:9/16;background:#111;border-radius:14px;display:block;margin:auto}}
.clave{{font-size:21px;border-left:4px solid var(--ac);padding-left:16px}}
ol.sb{{list-style:none;padding:0;display:grid;gap:14px}}ol.sb li{{display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;background:var(--li);border-radius:12px;padding:12px}}
ol.sb img{{width:150px;height:auto;border-radius:8px}}ol.sb b{{color:var(--ac)}}ol.sb p{{margin:.3em 0}}.s{{color:var(--mut);font-size:15px}}
pre{{background:var(--li);padding:16px;border-radius:12px;overflow-x:auto;font-size:13.5px;line-height:1.5;white-space:pre}}
.dos{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px}}
button{{background:var(--ac);color:#000;border:0;border-radius:8px;padding:10px 16px;font:600 15px Archivo,sans-serif;min-height:44px;cursor:pointer}}
button:focus-visible{{outline:3px solid #fff;outline-offset:2px}}
table{{width:100%;border-collapse:collapse;font-size:15px}}td,th{{text-align:left;padding:9px 8px;border-bottom:1px solid #333;vertical-align:top}}th{{color:var(--ac)}}
.cur{{display:flex;flex-wrap:wrap;gap:6px}}.cur span{{flex:1 1 30px;height:34px;border-radius:4px}}
ul.k li{{margin:.4em 0}}.fin{{font-size:21px;color:var(--ac);margin-top:40px}}
@media(max-width:760px){{.hero{{grid-template-columns:minmax(0,1fr)}}ol.sb li{{grid-template-columns:96px minmax(0,1fr)}}ol.sb img{{width:96px}}}}
@media(max-width:600px){{table{{font-size:13px}}}}
</style></head><body><main>
<section class="hero"><div>
<p class="mut">Maratón Vídeo IA · 24-12-2026 · Bloque 4 de 4 · pieza final</p>
<h1>La calle se enciende</h1>
<p class="clave">La luz que llega hacia ti es una invitación. Lo último que se enciende es el sujeto: aquí, una ventana.</p>
<p>Tráiler 9:16 de 15 s para la apertura de Natural Life RP. Es la versión al revés de «Se apaga la calle» (13-12), que quedó pendiente, y junta lo de los últimos días: la luz como guion, la escalera de pegamentos (forma, color y sonido) y el J-cut con colchón de ambiente. Sin personas: la ventana basta para decir que alguien ha llegado.</p>
<p class="mut">Hoy la tarea arrancó a las 17:19 de Madrid, fuera de los cuatro bloques. La traté como bloque 4 (el último del día) y los bloques 1 a 3 no se hicieron hoy.</p>
</div><video controls playsinline preload="metadata" poster="{poster}" src="{video}" aria-label="Animatic de 15 segundos con sonido guía"></video></section>

<h2>Curva de luz</h2>
<p>Cada casilla es medio segundo. Negro: apagado; ámbar: farolas; amarillo: ventanas. El cálido crece hacia ti y se queda.</p>
<div class="cur" aria-hidden="true">{''.join(f'<span style="background:{c}"></span>' for c in (['#0b0f1c']*2 + ['#3a2410','#6b3d12','#9a5314','#c86a17','#e07a19','#f08a1c'] + ['#f08a1c']*5 + ['#FFC83D']*4 + ['#f08a1c']*5 + ['#FFC83D']*5))}</div>

<h2>Storyboard plano a plano</h2>
<p class="mut">Fotogramas del animatic de Blender (Cycles, 8 muestras). Canva generate-image volvió a fallar hoy (error del conector, sin gasto), así que los fotogramas clave son los del previs.</p>
<ol class="sb">{tarjetas}</ol>

<h2>Prompts</h2>
<div class="dos"><div><h3>Veo 3.1 · 2 clips de 8 s</h3><button data-c="veo">Copiar</button><pre id="veo">{html.escape(veo)}</pre></div>
<div><h3>Seedance 2.5 · 1 clip de 15 s</h3><button data-c="seed">Copiar</button><pre id="seed">{html.escape(seed)}</pre></div></div>
<h3>Auditoría</h3>
<div class="scroll"><table><tr><th>Comprobación</th><th>Veo 3.1</th><th>Seedance 2.5</th></tr>{filas}</table></div>
<p><b>Veredicto:</b> Veo 3.1 para la versión buena (el fotograma de inicio asegura el corte por forma); Seedance 2.5 para probar si un solo clip mantiene la receta de luz en las tres etapas. Riesgo común: que enciendan todas las farolas a la vez. Por eso el orden va en segundos y en palabras («from the farthest to the nearest»).</p>

<h2>Ejercicio</h2>
<p>Con el móvil, esta noche: graba 3 planos de 5 s de luces que se encienden (las del árbol, una lámpara, la luz del portal). Ordénalos de lejos a cerca y monta en CapCut con un J-cut: el sonido del tercero entra medio segundo antes. Prueba de los 3 segundos: si al enseñarlo sin sonido alguien dice «se está encendiendo algo para mí», funciona.</p>

<h2>Aprendizajes</h2>
<ul class="k">
<li>La dirección de la luz es la dirección del relato: si se apaga hacia ti, es una amenaza; si se enciende hacia ti, es una invitación.</li>
<li>El pegamento del corte es un hueco: mismo sitio, mismo tamaño y mismo color. Con eso, de farola a ventana no se nota el salto.</li>
<li>Dos timbres de clic para dos sitios: el relé es la calle, el interruptor es la casa. El sonido cuenta dónde estamos.</li>
<li>El ámbar a la mitad de intensidad se lee naranja con AgX. Al doble se queda blanco y pierde la temperatura.</li>
<li>Las guías de diciembre coinciden: tres o cuatro tiempos por 15 s y el sonido escrito junto al evento que lo produce.</li>
</ul>
<h2>Qué mejorar</h2>
<ul class="k">
<li>En el plano 2 la ventana no cae exactamente donde estaba la farola: hay que ajustar la cámara con superposición al 50 % del último fotograma.</li>
<li>La lluvia del previs son barras rectas: en el fotograma realista pedir «fine streaks lit only inside the lamp glow».</li>
<li>El picado final es oscuro en la mitad izquierda: añadir reflejos en el asfalto o una tercera ventana.</li>
<li>Cuando Canva vuelva a funcionar, generar el fotograma de inicio y el de final del corte y medir si coinciden.</li>
</ul>
<p class="fin">Di «genera el vídeo de La calle se enciende» y lo lanzo.</p>
<h2>Fuentes</h2><ul class="k">{lis}</ul>
<p class="mut">Maratón Vídeo IA · entrenamiento personal · sin personas reales, voces clonadas, marcas ni personajes ajenos.</p>
</main>
<script>{{document.querySelectorAll('button[data-c]').forEach(b=>b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.c).textContent);b.textContent='Copiado'}}catch(e){{b.textContent='No se pudo copiar'}}setTimeout(()=>b.textContent='Copiar',1800)}}))}}</script>
</body></html>'''
OUT.write_text(doc); print(OUT, len(doc) // 1024, 'KB')
