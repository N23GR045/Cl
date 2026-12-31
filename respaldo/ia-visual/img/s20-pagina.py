# IA Visual · Sesión 20 — Genera la página de la sesión con los vídeos e imágenes incrustados.
# Uso: python3 s20-pagina.py DIR_MEDIOS salida.html
# DIR_MEDIOS: s20-<version>.mp4, s20-medidas.json, s20-zonas-<version>.png y las imágenes de img/.
import sys, json, base64, os, html

M, OUT = sys.argv[1], sys.argv[2]
AQUI = os.path.dirname(os.path.abspath(__file__))
CSS = open(os.path.join(AQUI, "s19-estilo.css")).read()
def ruta(p): return p if os.path.exists(os.path.join(M, p)) else os.path.join(AQUI, p)
b64 = lambda p: base64.b64encode(open(os.path.join(M, p) if os.path.exists(os.path.join(M, p)) else os.path.join(AQUI, p), "rb").read()).decode()
img = lambda p: f"data:image/{'png' if p.endswith('png') else 'jpeg'};base64,{b64(p)}"
med = json.load(open(os.path.join(M, "s20-medidas.json")))
capa = b64("s19-capa-interfaz.png")

ORDEN = ["marca", "bien", "abajo", "corto"]          # orden del juego (no revela cuál es cuál)
NOMBRE = {"bien": "Funciona", "marca": "Marca primero", "corto": "Cierre de 1 s", "abajo": "Texto abajo"}
EXPLICA = {
    "bien": "La mano ya baja en el fotograma 0 y el golpe está colocado a 0,08 s (el medidor lo oye por encima de −20 dBFS a 0,16 s). La firma «NATURAL LIFE RP» entra pequeña a los 2,5 s, cuando ya te has quedado. Cada plano cuenta una cosa en una o dos palabras y el cierre aguanta 4 s con la llamada a la acción en un botón amarillo.",
    "marca": "Abre con 2 s del cierre: logo, nombre y botón. Es la pieza más «de marca» y la que antes se salta. Solo se mueve el pequeño empuje del cierre, el primer medio segundo tiene 16 palabras que leer y el gancho llega a los 2 s, cuando la mayoría ya ha pasado. Además, para que quepa en 15 s se ha perdido el plano de la promesa.",
    "corto": "Todo igual hasta los 11 s, pero la calle vacía se queda 3 s y el botón dura 1 s. Quien llega al final no tiene tiempo de leer «Únete gratis en Discord» antes de que el vídeo vuelva a empezar.",
    "abajo": "Las imágenes y el sonido son los del bueno. El texto son frases largas abajo a la izquierda, justo donde la app pone el nombre de usuario, la descripción y la música. Activa «Ver con la interfaz encima»: casi no se lee. No hay firma hasta el cierre, y sin la pregunta amarilla el primer fotograma ya no destaca.",
}
D = [{"v": b64(f"s20-{k}.mp4"), "t": NOMBRE[k], "d": EXPLICA[k], "m": med[k]} for k in ORDEN]

def si(x): return "sí" if x else "no"
def num(x, u="", d=2): return "—" if x is None else f"{x:.{d}f}".replace(".", ",") + u
PR = [("arranca_en_marcha", "Arranca en marcha"), ("se_mueve_el_primer_segundo", "Movimiento 1.er s"), ("destaca_en_el_feed", "Contraste f0"),
      ("suena_antes_de_medio_segundo", "Sonido ≤ 0,5 s"), ("palabras_gancho", "Gancho ≤ 7 palabras"), ("zona_segura", "Zona segura (OCR)"),
      ("marca_3s", "Marca ≤ 3,5 s"), ("cta_3s", "Llamada ≥ 3 s"), ("portada_3_4", "Portada 3:4"), ("sonoridad", "−16 LUFS")]
filas = "<tr><th>Prueba</th>" + "".join(f"<th>{NOMBRE[k]}</th>" for k in ["bien", "marca", "corto", "abajo"]) + "</tr>"
for clave, txt in PR:
    filas += f"<tr><td>{txt}</td>" + "".join(f'<td class="{"ok" if med[k]["pruebas"][clave] else "ko"}">{"✓" if med[k]["pruebas"][clave] else "✗"}</td>' for k in ["bien", "marca", "corto", "abajo"]) + "</tr>"
detalle = ""
for k in ["bien", "marca", "corto", "abajo"]:
    m = med[k]
    detalle += (f'<div class="c"><h3>{NOMBRE[k]} <small class="{"ok" if m["veredicto"] == "listo" else "ko"}">{"listo" if m["veredicto"] == "listo" else "falla"}</small></h3>'
                f'<p>Se mueve a {num(m["t_mov"], " s")} · primer golpe a {num(m["t_sonido"], " s")} · contraste {num(m["contraste_f0"])}<br>'
                f'Gancho leído: «{html.escape(" ".join(m["palabras_gancho"])[:80]) or "—"}» ({len(m["palabras_gancho"])} palabras)<br>'
                f'Palabras fuera de zona: {m["n_fuera"]} · marca a {num(m["t_marca"], " s")}<br>'
                f'Llamada a la acción seguida: {num(m["cta_seguida_s"], " s")} · en el último fotograma: {si(m["cta_en_ultimo"])}<br>'
                f'Sonoridad: {num(m["lufs"], " LUFS", 1)} · pico {num(m["pico_dbtp"], " dBTP", 1)}</p></div>')

def code(txt):
    return f'<div class="code"><button class="copy" type="button">Copiar</button><pre>{html.escape(txt)}</pre></div>'

P1 = """Modelo: Seedance 2.6 (Dreamina) · 9:16 · 15 s en una sola generación, varios planos · con sonido
Referencias: @image1 = fotograma del gancho (mano y llaves), @image2 = jugadora junto al coche, @image3 = calle de noche

Continuity block (repeat in every shot): night city, wet asphalt, warm yellow neon strips (#FFC83D) as the recurring accent, cold blue streetlight on the opposite side, dark red generic four-door sedan with a blank plate, young woman in a dark navy jacket and dark trousers, short dark hair. 35mm look, light film grain, no text, no logos, no subtitles.

Shot 1 (0–2.5 s), close-up at counter height, @image1: a hand is already coming down onto a black key fob on a scratched wooden counter; it slaps down at 0.1 s, the fingers close around the fob, the thumb wraps underneath, and the hand lifts the keys out of frame to the right. Camera locked, then tilts up 0.25 s after the lift. <hand slap on wood at 0.1 s> <keys jingle>
Shot 2 (2.5–5 s), medium shot from behind, @image2: the woman stands by the car facing the neon; at 3.0 s she turns her head over her shoulder and looks straight into the lens with a small knowing smile. Slow push-in after the turn. <low bass hit on the cut>
Shot 3 (5–6 s): a car raised on a workshop lift under a hard white work light, a mechanic's gloved hand tightening a wheel nut.
Shot 4 (6–7 s): blue and red emergency lights flashing on the roof of a generic white car, rain drops in the light. <short two-tone siren>
Shot 5 (7–8 s): a street-food stall with a yellow neon sign glowing and fruit on the counter, steam rising.
Shot 6 (8–11 s), low wide shot at bumper height, @image3: the red sedan pulls away down the wet street, tail lights streaking, street lamps receding. Camera stays still and lets the car leave. <engine starts and fades away>
(steady electronic beat at 120 BPM from 2.5 s to 11 s, no vocals)
Keep the upper third clean in every shot for on-screen text added in the edit. The last 4 s (end card) are made in the edit, not generated."""
P2 = """Modelo: Veo 3.1 Lite en Google Flow (gratis, 10 créditos por clip) · imagen a vídeo · 9:16 · 8 s
Fotograma inicial: s20-ia-gancho-llaves.jpg (o tu propio fotograma)

The hand is already moving when the clip starts: at 0.1 s it presses down on the black key fob, the fingers close and the thumb slides under the fob, then the hand lifts the keys up and out of frame to the right by 1.5 s. The camera stays locked for the first 0.3 s, then tilts up to follow the keys and settles on the blurred yellow neon in the background. Warm lamp from the upper left, cold blue window light behind. Shallow depth of field, light film grain. Exactly five fingers, natural knuckles, no extra hands.
SFX: a hand slapping on wood at 0.1 s, keys jingling as they lift, quiet garage room tone.
Audio: no music, no voice, no subtitles.
(Usa solo los 2,5 primeros segundos: tira los 0,1–0,3 s iniciales si el modelo arranca desde parado.)"""
P3 = """Modelo: MiniMax H3 Max en Canva (create-video, guía «generic») · 9:16 · 15 s · 5 planos · PLAN LISTO, SIN GENERAR

Brief: anuncio de 15 s de un servidor de rol ficticio, «Natural Life RP». Idea: «¿NPC o jugador?». Noche, asfalto mojado, neón amarillo #FFC83D como acento. Sin marcas, sin logos, sin texto generado (los rótulos se ponen en el montaje), sin música con letra.
Storyboard (milisegundos):
  0–2500     Mano que golpea unas llaves sobre un mostrador y las levanta. Golpe a 100 ms. Cámara fija y luego sigue a las llaves.
  2500–5000  Mujer de espaldas junto a un coche rojo genérico; gira la cabeza y mira a cámara a 3000 ms. Empuje lento.
  5000–8000  Tres insertos de 1 s: coche en elevador de taller · luces azules y rojas en un techo · puesto con neón amarillo.
  8000–11000 El coche rojo se aleja por la calle mojada. Cámara quieta.
  11000–15000 Cierre en negro (se sustituye en montaje por la plantilla de Orshot).
Audio: golpe de mano y llaves, golpe grave en cada corte, sirena corta en el segundo inserto, motor que se aleja; ritmo electrónico a 120 BPM desde 2500 ms.
Referencias: s20-ia-gancho-llaves.jpg y s20-ia-promesa-calle.jpg.

Di "genera el vídeo de la sesión 20" y lo lanzo."""
P4 = """Arreglo sin re-generar (Change / Preserve / Constraints) · Nano Banana 2.1 edit · sobre s20-ia-gancho-llaves.jpg

Change: the hand is caught mid-slam: add slight motion blur to the fingertips and the back of the hand; the thumb wraps under the key fob instead of pressing on top; one small puff of dust lifts from the counter where the fob hits.
Preserve: the counter texture, the key fob and ring, the lamp, the blue window, the yellow neon strip, the camera angle and the shallow focus.
Constraints: exactly five fingers, natural knuckles, no text, no logos, keep 9:16.

Y sobre s20-ia-promesa-calle.jpg:
Change: redesign the sedan as an invented model: rounder tail lights in one thin horizontal strip, a smoother boot lid, no badge shapes; the car is moving, with slight motion blur on the wheels.
Preserve: the street, the wet reflections, the yellow neon wall, the lamps, the camera height.
Constraints: blank plate, no text, no logos."""

h = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>IA Visual · Sesión 20 — Anuncio de 15 s para Natural Life RP</title>
<meta name="claude:search" content="Sesión 20 de un curso de imagen y vídeo con IA: anuncio vertical 9:16 de 15 segundos para Natural Life RP, un servidor de rol. Reproductor oscuro con acento amarillo y cuatro versiones del mismo anuncio (funciona, marca primero, cierre de 1 s, texto abajo), medidor con OCR que lee los textos, guion plano a plano, cierre hecho con Orshot, prompts para Seedance 2.6, Veo 3.1 Lite y MiniMax H3 en Canva, imágenes generadas revisadas y ejercicio.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;800&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}
td.ok{{color:var(--ok);font-weight:700;text-align:center}} td.ko{{color:var(--ko);font-weight:700;text-align:center}}
.tl{{display:grid;grid-template-columns:repeat(15,1fr);gap:2px;margin:18px 0 6px}} .tl div{{padding:8px 4px;font-size:12px;border-radius:4px;background:#1b1d22;text-align:center;line-height:1.25}}
.tl .a{{background:#3a2f12;color:#FFC83D}} .tl .b{{background:#1d2a36}} .tl .c{{background:#2a1d2d}} .tl .d{{background:#16261c}} .tl .e{{background:#FFC83D;color:#111}}
</style>
</head>
<body>
<header class="w">
<p class="kick">Entrenamiento IA Visual · Bloque 7, Formatos · Jueves 31-12-2026</p>
<h1>Sesión 20 — Anuncio de 15 s para Natural Life RP</h1>
<p class="lead">Un anuncio de 15 s no se ve 15 s: casi todo el mundo ve el primero y medio. Por eso se construye al revés que una película: la pregunta delante, la marca cuando ya te has quedado y la llamada a la acción el tiempo suficiente para leerla. Aquí el mismo material, montado de cuatro maneras.</p>
</header>
<nav class="scroll" aria-label="Secciones"><a href="#juego">Juego</a><a href="#teoria">Teoría</a><a href="#guion">Guion</a><a href="#lab">Medidor</a><a href="#referencias">Referencias</a><a href="#modelos">Modelos</a><a href="#prompts">Prompts</a><a href="#imagenes">Imágenes</a><a href="#ejercicio">Ejercicio</a><a href="#cierre">Aprendizajes</a><a href="#fuentes">Fuentes</a></nav>

<section id="juego"><div class="w">
<h2>¿Qué le falla a cada anuncio?</h2>
<p>Las cuatro versiones usan los mismos 132 fotogramas del plató y el mismo cierre. Una funciona. Las otras tres tienen uno de los errores más comunes en anuncios de servidores de rol. <b>Pon sonido</b>, mira cada una entera y elige.</p>
<div class="juego v916">
 <div><div class="pant vert"><video id="v" controls loop playsinline preload="auto"></video><img id="ui" class="ui" alt="" src="data:image/png;base64,{capa}" hidden></div>
 <div class="chips" id="lista" aria-label="Versiones"></div>
 <label class="tog"><input type="checkbox" id="vui"> Ver con la interfaz encima (botones y pie genéricos, sin logos)</label>
 <p class="nota">Maqueta de bloques en Blender (Cycles, animatic a 12 fps pasado a 24 fps, 540×960), cierre hecho con Orshot y sonido sintetizado y normalizado a −16 LUFS.</p></div>
 <div class="lado">
  <h3 id="tt">Versión 1</h3>
  <p class="nota">¿Qué le pasa?</p>
  <div class="chips" id="resp"></div>
  <div class="res" id="res" aria-live="polite"></div>
  <p class="nota" id="pts"></p>
 </div>
</div>
</div></section>

<section id="teoria"><div class="w">
<h2>Idea clave</h2>
<p class="big">Gancho en el fotograma 0, marca antes de 3 s pero nunca delante del gancho, una idea por plano y una llamada a la acción que se lea 3 s o más, dentro de la zona segura.</p>
<div class="tl" aria-label="Estructura del anuncio en 15 segundos">
<div class="a">0–1<br>gancho</div><div class="a">1–2<br>gancho</div><div class="a">2–2,5<br>giro</div><div class="b">3<br>jugador + firma</div><div class="b">4<br>jugador</div><div class="c">5<br>taller</div><div class="c">6<br>policía</div><div class="c">7<br>negocios</div><div class="d">8<br>promesa</div><div class="d">9<br>promesa</div><div class="d">10<br>promesa</div><div class="e">11<br>cierre</div><div class="e">12</div><div class="e">13</div><div class="e">14–15</div>
</div>
<p class="nota">Cada casilla es un segundo. Amarillo oscuro: gancho; azul: revelación y firma; morado: pruebas; verde: promesa; amarillo: cierre con llamada a la acción.</p>
<div class="g3" style="margin-top:22px">
<div class="c"><h3>Tres actos comprimidos</h3><p>Las guías de TikTok de este año reparten los 15 s en gancho (0–3 s), mensaje (3–11 s) y llamada a la acción (11–15 s). Segwise dice lo mismo de otra forma: en 15 s, contexto y demostración se funden en un solo bloque.</p></div>
<div class="c"><h3>La marca, a los 3 s</h3><p>Kaushik lo llama «Brand in 3»: para casi todos, un anuncio de 15 s funciona como un anuncio estático de 1 s, así que la marca tiene que reconocerse pronto. Pronto no es primero: abrir con el logo es la forma más rápida de perder el primer segundo.</p></div>
<div class="c"><h3>Una idea por plano</h3><p>«Taller», «Policía», «Negocios»: una palabra por segundo, no una lista. Las guías piden cinco palabras como mucho por rótulo, centradas o en el tercio superior, nunca abajo.</p></div>
<div class="c"><h3>El cierre se lee</h3><p>La llamada a la acción aguanta de 3 a 5 s, con mucho contraste, y sigue en el último fotograma. En un bucle, el último fotograma es lo que se ve mientras el vídeo vuelve a empezar.</p></div>
<div class="c"><h3>El sonido lleva el ritmo</h3><p>Golpe a 0,08 s, un golpe grave dos fotogramas después de cada corte y un ritmo a 120 BPM, que a 24 fps cae justo cada 12 fotogramas. Se oye y se ve el mismo compás.</p></div>
<div class="c"><h3>Honestidad del rol</h3><p>«+18 · Rol serio» en el cierre: si el servidor tiene contenido para adultos, se dice. Y si el anuncio es de pago, va marcado como publicidad en la propia red.</p></div>
</div>
<p class="nota" style="margin-top:20px">Las cifras de estas guías (tasa de gancho del 30–40 %, «el 63 % ve sin sonido») vienen de blogs de herramientas que citan a otros blogs. Sirven para orientarse. Lo que sí puedes medir es tu propio anuncio: para eso está el medidor.</p>
</div></section>

<section id="guion"><div class="w">
<h2>Guion plano a plano</h2>
<div class="scroll"><table class="t">
<thead><tr><th>Tiempo</th><th>Plano</th><th>Función</th><th>Acción</th><th>Cámara</th><th>Luz</th><th>Sonido</th><th>Texto</th></tr></thead>
<tbody>
<tr><td>0–2,5 s</td><td>Detalle, mostrador</td><td>Gancho</td><td>La mano ya baja, golpea las llaves (0,08 s), cierra los dedos y se las lleva</td><td>Fija; sigue a las llaves 0,25 s después de que suban</td><td>Cálida arriba a la izquierda, fría detrás, neón desenfocado</td><td>Palmada en madera + tintineo</td><td>¿NPC o jugador?</td></tr>
<tr><td>2,5–5 s</td><td>Medio, de espaldas</td><td>Revelación</td><td>Gira la cabeza y mira a cámara (3,0–3,7 s)</td><td>Quieta hasta el giro; después empuja</td><td>Neón amarillo de contra, farola cálida</td><td>Golpe grave en el corte, entra el ritmo</td><td>Es un jugador. Como tú. + firma</td></tr>
<tr><td>5–8 s</td><td>Tres insertos de 1 s</td><td>Pruebas</td><td>Coche en elevador · sirena azul y roja · puesto con neón</td><td>Fija en cada inserto</td><td>Luz de trabajo · destellos · neón</td><td>Golpe en cada corte, sirena corta</td><td>Taller / Policía / Negocios</td></tr>
<tr><td>8–11 s</td><td>General bajo, calle</td><td>Promesa</td><td>El coche arranca y se aleja</td><td>Quieta: deja que el coche se vaya</td><td>Farolas de sodio, pilotos rojos</td><td>Motor que se aleja</td><td>Aquí nadie es NPC</td></tr>
<tr><td>11–15 s</td><td>Cierre (Orshot)</td><td>Llamada a la acción</td><td>Nombre, promesa, botón y aviso</td><td>Empuje de 102 a 100 % en 0,3 s</td><td>Fondo casi negro, franja amarilla</td><td>Golpe de cierre y acorde</td><td>NATURAL LIFE RP · Únete gratis en Discord · +18 · Rol serio</td></tr>
</tbody></table></div>
<p class="nota">Arco sonoro por bloques (prueba de <code>retention.md</code>): sala y golpe seco (gancho) → golpe grave y ritmo (revelación) → mismo ritmo con un evento distinto por plano (pruebas) → motor (promesa) → acorde que cierra. Si intercambias el sonido de dos bloques vecinos, se rompe: hay contraste.</p>
</div></section>

<section id="lab"><div class="w">
<h2>El medidor ahora lee</h2>
<p><code>s20-anuncio.py</code> amplía el de la sesión 19. Ya no necesita que le digas dónde está el texto: cada 0,25 s pasa Tesseract (en español) por el fotograma, de dos maneras (página entera y texto disperso, también invertido), y con lo que lee comprueba la zona segura, las palabras del gancho, cuándo aparece la marca, cuánto dura la llamada a la acción y si la portada aguanta el recorte 3:4. Además mide la sonoridad con ffmpeg. Sirve con cualquier MP4 vertical, también ajeno.</p>
<div class="scroll"><table class="t">{filas}</table></div>
<div class="g2" style="margin-top:18px">{detalle}</div>
<div class="g2" style="margin-top:18px">
<figure><img src="{img('s20-zonas-bien.png')}" alt="Fotograma de la versión buena con la zona segura común y el recorte 3:4 dibujados; las palabras leídas, en verde, dentro"><figcaption>«Funciona»: las palabras que lee el OCR (verde) caen dentro de la zona común; la línea blanca es el recorte 3:4.</figcaption></figure>
<figure><img src="{img('s20-zonas-abajo.png')}" alt="Fotograma de la versión con texto abajo: las palabras leídas, en rojo, caen en la franja inferior"><figcaption>«Texto abajo»: las palabras en rojo caen en la franja que tapan el pie y la música, y además fuera del recorte 3:4.</figcaption></figure>
</div>
<p class="nota">Primera prueba del OCR: con un solo modo leía todo el cierre menos el botón (texto oscuro sobre amarillo). El modo «página» lo lee; por eso el medidor combina los dos. Umbrales: palabras del gancho ≤ 7, marca ≤ 3,5 s, llamada a la acción ≥ 3 s seguidos y en el último fotograma, −16 ± 1,5 LUFS y pico ≤ −1 dBTP.</p>
</div></section>

<section id="referencias"><div class="w">
<h2>Qué hacen los vídeos de rol que se disparan</h2>
<p>Búsqueda con vidIQ (5 créditos) de reels y TikToks en español de los últimos 30 días que superan con mucho la mediana de su cuenta, filtrando por ganchos de GTA y rol. Diez piezas, de 3,9 a 1645 veces su mediana. Lo que se repite:</p>
<div class="g3">
<div class="c"><h3>Cara arriba, juego abajo</h3><p>Ocho de las diez son pantalla partida: alguien hablando a cámara arriba y el juego abajo. La cara pone la voz y la emoción desde el fotograma 0; el juego, la prueba.</p></div>
<div class="c"><h3>Voz desde el primer instante</h3><p>Todas empiezan hablando o con el texto ya puesto. Ninguna abre con logo ni con cartela. La única que abre sin cara tiene una frase escrita de cuatro palabras.</p></div>
<div class="c"><h3>Curiosidad en mayúsculas</h3><p>«NO MUCHA GENTE LO SABE» se repite en dos de las diez, y una de las más fuertes en España arranca con una queja que todos han sentido. Preguntas o secretos, no descripciones.</p></div>
</div>
<p class="nota">Para un servidor, la guía de anuncios de FiveM de Vertexmods propone lo mismo con otras palabras: gancho en 1–2 s («pensaba que era un NPC…»), menos de 15 s, subtítulos siempre, «Únete en Discord» en pantalla y el enlace en la biografía. Ojo: los datos de vidIQ son de cuentas ajenas, de un mes y una búsqueda, y sus precios de anuncios no coinciden con los de otra guía: compruébalos en el gestor de anuncios.</p>
</div></section>

<section id="modelos"><div class="w">
<h2>Modelos: qué ha cambiado este mes</h2>
<div class="g3">
<div class="c"><h3>Seedance 2.6</h3><p>Desde el 16-12-2026 en Dreamina: de 4 a 30 s con sonido sincronizado. Los 15 s del anuncio caben en una generación con varios planos (prompt 1).</p></div>
<div class="c"><h3>Kling 4.5 Preview y Muse Video 2</h3><p>Kling 4.5 (14-12): hasta 45 s y modo borrador a 480p, solo para suscriptores. Muse Video 2 de Meta (16-12): hasta 30 s desde texto o referencias, a 0,08 $ por segundo. Los dos de pago.</p></div>
<div class="c"><h3>Gratis de verdad</h3><p>Veo 3.1 Lite en Flow sigue siendo la vía gratis para el plano del gancho (prompt 2). Omni Flash 1.2 llega hasta 15 s, pero el seguimiento de Magic Hour lo ata a los planes de pago de Google donde esté disponible.</p></div>
</div>
<p class="nota">Regla del curso: el gancho se genera aparte, como clip de 4–8 s, y se corta para que entre a mitad del gesto. Los textos, la marca y el cierre se hacen en el montaje.</p>
</div></section>

<section id="prompts"><div class="w">
<h2>Prompts listos</h2>
<h3>1 · El anuncio entero en una generación (Seedance 2.6)</h3>{code(P1)}
<h3>2 · El gancho, gratis (Veo 3.1 Lite en Flow)</h3>{code(P2)}
<h3>3 · Plan para Canva (MiniMax H3 Max), sin generar</h3>{code(P3)}
<h3>Extra · Arreglar las dos imágenes sin re-generar</h3>{code(P4)}
<h3>El cierre en Orshot</h3>
<p>Plantilla reutilizable «IA Visual S20 · Cierre anuncio Natural Life RP» (1080×1920) con cuatro campos editables: <code>marca</code>, <code>promesa</code>, <code>cta</code> y <code>aviso</code>. Se ha usado su vista previa, sin gastar créditos: siguen 100 de 100. Renderizarla como vídeo de 4 s costaría 4 créditos. Orshot avisó de que no lleva imagen; es a propósito, porque el cierre tiene que leerse en un vistazo.</p>
</div></section>

<section id="imagenes"><div class="w">
<h2>Imágenes generadas y revisadas</h2>
<p>Dos imágenes con Nano Banana 2.1 vía Cloudinary, gratis, para los fotogramas de los prompts 1 y 2. Quedan 3 de 50 créditos de generación este mes: la próxima sesión irá justa. Canva volvió a fallar (el conector no devuelve el trabajo).</p>
<div class="g2">
<figure><img src="{img('s20-ia-gancho-llaves.jpg')}" alt="Mano de hombre cogiendo un mando de coche negro con su anilla y una llave sobre un mostrador de madera rayado, lámpara cálida a la izquierda y ventana azul detrás"><figcaption><b>Gancho.</b> Manos: cinco dedos, nudillos y piel creíbles, sin dedos de más. Pero el pulgar aprieta el mando por encima, no lo rodea por debajo como se pidió, y la mano está quieta: otra vez sin desenfoque de movimiento. Texto: ninguno. La tira de neón amarillo de fondo sí sale. Se corrige con el extra.</figcaption></figure>
<figure><img src="{img('s20-ia-promesa-calle.jpg')}" alt="Berlina roja por detrás en una calle mojada de noche, farolas al fondo y una tira de neón amarillo en una pared de ladrillo a la izquierda"><figcaption><b>Promesa.</b> Matrícula en blanco y sin logos, como se pidió; reflejos y neón muy buenos. Dos fallos: el coche está aparcado, no arrancando, y su silueta recuerda demasiado a una berlina alemana concreta. Para un anuncio, mejor un modelo inventado (extra).</figcaption></figure>
</div>
<div class="g2" style="margin-top:18px">
<figure><img src="{img('s20-fotograma-gancho.png')}" alt="Plató de Blender: mano de bloques que cierra los dedos sobre unas llaves en un mostrador"><figcaption><b>Plató de Blender, fotograma 5.</b> La mano tiene los dedos articulados por primera vez: cada dedo gira sobre su nudillo y el pulgar se cierra. Es una maqueta: sirve para medir tiempos y encuadre, no como imagen final.</figcaption></figure>
<figure><img src="{img('s20-cierre-orshot.png')}" alt="Cierre del anuncio: NATURAL LIFE RP en blanco, Aquí nadie es NPC en amarillo, botón amarillo Únete gratis en Discord y aviso +18 rol serio"><figcaption><b>Cierre de Orshot.</b> Todo dentro de la zona segura y del recorte 3:4; el OCR lo lee entero.</figcaption></figure>
</div>
<p class="nota"><b>Revisión de manos en cinco puntos</b> (el detector automático de manos no se pudo instalar: el modelo de MediaPipe se descarga de un servidor que la red del entorno bloquea): cuenta los dedos · mira dónde está el pulgar respecto al objeto · comprueba que los dedos tocan el objeto y no lo atraviesan · busca una mano o un brazo de más en los bordes · mira si la postura cuadra con el verbo (cogiendo, no posando).</p>
</div></section>

<section id="ejercicio"><div class="w">
<h2>Ejercicio</h2>
<ol class="pasos">
<li>Juega las cuatro versiones sin mirar la respuesta. En la segunda pasada, activa la interfaz encima.</li>
<li>Graba en tu servidor cinco clips de 3 s: un gancho en movimiento, una revelación, tres pruebas (taller, policía, negocio) y un plano que se aleja. Si no puedes grabar, genera el gancho con el prompt 2.</li>
<li>Móntalos con la estructura de la línea de tiempo y rellena la plantilla de Orshot con tu frase y tu llamada a la acción.</li>
<li>Pásale el medidor: <code>python3 s20-anuncio.py anuncio.mp4 --marca "NATURAL LIFE" --cta "Discord" --png zonas.png</code>. Arregla lo que salga en rojo y vuelve a medir.</li>
<li>Haz una versión con cara: tú o un compañero arriba diciendo la pregunta del gancho y el juego abajo, como ocho de las diez referencias. Compara las dos a tamaño móvil.</li>
</ol>
</div></section>

<section id="cierre"><div class="w">
<h2>Aprendizajes</h2>
<ul class="l">
<li><b>«Marca en 3 s» no es «marca primero».</b> La versión que abre con el logo pasa la prueba de marca y suspende dos del gancho: casi no se mueve en el primer segundo (3,3 frente a 17,9) y pide leer 16 palabras de golpe. La firma pequeña a los 2,5 s cumple las dos cosas.</li>
<li><b>El cierre corto falla justo donde se decide.</b> Con 1 s de botón, la llamada a la acción no llega a los 3 s seguidos aunque esté en el último fotograma.</li>
<li><b>El OCR necesita dos lecturas.</b> El modo disperso lee rótulos sobre la escena y se salta el botón; el modo página lee el botón. Juntos leen todo lo que pusimos.</li>
<li><b>El texto abajo falla dos veces.</b> Cae en la franja de la interfaz y también fuera del recorte 3:4 de la portada: el mismo error cuesta en el feed y en el perfil.</li>
<li><b>El texto del gancho también es contraste.</b> Sin la pregunta amarilla arriba, el primer fotograma de «Texto abajo» baja de 0,62 a 0,45 y suspende «destaca en el feed». El rótulo no solo informa: es lo más brillante del cuadro.</li>
<li><b>−16 LUFS no sale a la primera.</b> El sonido sintético tiene golpes tan secos que el limitador se comía el volumen (−17,4 LUFS y picos por encima de −1 dBTP). Una compresión suave antes de normalizar lo deja en −16,2 y −2,1.</li>
<li><b>La mano articulada cambia la lectura.</b> Con dedos que giran sobre el nudillo, «coger» se entiende en tres fotogramas; con la mano rígida de la sesión 19 solo se entendía «golpear».</li>
<li><b>Las imágenes vuelven a salir quietas.</b> Ni «mid-slam» ni «pulling away» bastan: el modelo de imagen pinta la pose de reposo. El movimiento se pone en el vídeo o en la edición.</li>
</ul>
<h2 style="margin-top:30px">Qué mejorar</h2>
<ul class="l">
<li>Comprobar dedos automáticamente: el modelo de MediaPipe está bloqueado por la red. Probar otro detector que venga dentro de un paquete de pip, o llevar el medidor a tu ordenador.</li>
<li>Cloudinary se queda con 3 créditos de generación: en la 21 hay que repartir imágenes entre Cloudinary, Wonder (generate_image) y Figma, y volver a probar Canva.</li>
<li>El anuncio no tiene voz y las diez referencias sí. En la 21 (subtítulos y versiones por red) toca una voz sintética en castellano medida en sílabas y subtítulos quemados.</li>
<li>El plató renderiza a 14 s por fotograma: para la 22 (tráiler) hay que bajar muestras o renderizar solo los fotogramas clave e interpolar.</li>
</ul>
<p class="nota" style="margin-top:22px"><b>Estudio:</b> lidera IA visual (prompts-video, estudio-ia-visual y las referencias de dramaturgia y retención de visual-skills, con Blender como plató, Tesseract y OpenCV como medidor y Cloudinary con Nano Banana 2.1 para las imágenes), con Creativo y Calidad. Creativo propuso tres conceptos (un día en la ciudad, «¿NPC o jugador?» y una persecución); ganó «¿NPC o jugador?» porque la pregunta cabe en tres palabras y es el miedo real de quien entra en un servidor nuevo. Calidad obligó a medir las cuatro versiones con el mismo medidor, tumbó la primera lectura del OCR (se saltaba el botón) y exigió revisar manos y coche en las imágenes antes de publicarlas. Herramientas usadas por primera vez en el curso: Orshot (plantilla de cierre) y Tesseract (OCR).</p>
</div></section>

<section id="fuentes"><div class="w">
<h2>Fuentes</h2>
<ul class="l">
<li><a href="https://tikadtools.com/blog/tiktok-15-second-ad/">TikAdTools — TikTok 15-second ad (act. 23-09-2026)</a></li>
<li><a href="https://segwise.ai/blog/anatomy-top-performing-video-ad-frame-by-frame">Segwise — Anatomy of a top-performing video ad (act. 03-12-2026)</a></li>
<li><a href="https://www.kaushik.net/avinash/a-modern-video-ads-playbook-brand-impact/">Avinash Kaushik — 2 Seconds to Brand Impact (act. 19-05-2026)</a></li>
<li><a href="https://vertexmods.com/blog/advertising-your-fivem-server-on-tiktok">Vertexmods — Advertising your FiveM server on TikTok (2026)</a></li>
<li><a href="https://magichour.ai/blog/ai-video-model-release-tracker-2026">Magic Hour — AI video model release tracker (act. 29-12-2026)</a></li>
<li><a href="https://github.com/smixs/visual-skills">visual-skills de Serge Shima (CC BY 4.0) — video/references/patterns-and-genres.md, retention.md y dramaturgy.md</a></li>
<li>vidIQ — búsqueda de piezas destacadas en Instagram y TikTok (31-12-2026, 5 créditos)</li>
</ul>
</div></section>

<script>
{{
const D={json.dumps(D, ensure_ascii=False)};
const v=document.getElementById('v'),lista=document.getElementById('lista'),resp=document.getElementById('resp'),res=document.getElementById('res'),tt=document.getElementById('tt'),pts=document.getElementById('pts');
let cur=0,acier=0,hechas=new Set();
const OP=['Funciona','Marca primero','Cierre de 1 s','Texto abajo'];
function f(x,u,d=2){{return x==null?'—':x.toFixed(d).replace('.',',')+u}}
function pon(i){{cur=i;v.src='data:video/mp4;base64,'+D[i].v;v.play().catch(()=>{{}});tt.textContent='Versión '+(i+1);res.innerHTML='';
 [...lista.children].forEach((b,j)=>b.classList.toggle('on',j===i));[...resp.children].forEach(b=>b.disabled=false)}}
D.forEach((d,i)=>{{const b=document.createElement('button');b.type='button';b.textContent='Versión '+(i+1);b.onclick=()=>pon(i);lista.appendChild(b)}});
OP.forEach(o=>{{const b=document.createElement('button');b.type='button';b.textContent=o;b.onclick=()=>{{
 const d=D[cur],ok=o===d.t;if(!hechas.has(cur)){{hechas.add(cur);if(ok)acier++}}
 const m=d.m;res.innerHTML='<p class="v '+(ok?'ok':'ko')+'">'+(ok?'¡Eso es!':'Es «'+d.t+'»')+'</p><p>'+d.d+'</p><p class="nota">Medidor: se mueve a '+f(m.t_mov,' s')+' · marca a '+f(m.t_marca,' s')+' · llamada a la acción '+f(m.cta_seguida_s,' s')+' seguidos · '+m.n_fuera+' palabras fuera de zona · <b>'+(m.veredicto==='listo'?'listo':m.veredicto)+'</b></p>';
 pts.textContent='Aciertos: '+acier+' de '+hechas.size+(hechas.size===D.length?' · ¡Las cuatro vistas!':'');[...resp.children].forEach(x=>x.disabled=true)}};resp.appendChild(b)}});
document.getElementById('vui').onchange=e=>{{document.getElementById('ui').hidden=!e.target.checked}};
document.querySelectorAll('.copy').forEach(b=>b.onclick=()=>{{const t=b.nextElementSibling.textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>{{b.textContent='Copiado';setTimeout(()=>b.textContent='Copiar',1400)}}).catch(()=>{{const r=document.createRange();r.selectNodeContents(b.nextElementSibling);const s=getSelection();s.removeAllRanges();s.addRange(r)}})}});
pon(0);
}}
</script>
</body>
</html>"""
open(OUT, "w").write(h)
print("ok", OUT, round(len(h) / 1024), "KB")
