# IA Visual · Sesión 19 — Genera la página de la sesión con los vídeos e imágenes incrustados.
# Uso: python3 s19-pagina.py DIR_MEDIOS salida.html   (DIR_MEDIOS: salida de s19-montar.py + medidas)
import sys, json, base64, os, html

M, OUT = sys.argv[1], sys.argv[2]
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s19-estilo.css")).read()
b64 = lambda p: base64.b64encode(open(os.path.join(M, p), "rb").read()).decode()
med = json.load(open(os.path.join(M, "s19-medidas.json")))
ORDEN = ["lento", "bien", "plano", "tapado", "intro"]   # orden del juego (no revela cuál es cuál)
NOMBRE = {"bien": "Funciona", "lento": "Arranca tarde", "tapado": "Texto tapado", "intro": "Cartela delante", "plano": "No destaca"}
EXPLICA = {
    "bien": "La mano ya está entrando en el primer fotograma, el golpe suena antes de medio segundo y la pregunta cae en la franja de 300 a 650 px desde arriba. Pasa las cinco pruebas.",
    "lento": "Es el mismo plano, sin cortar: un segundo de banco vacío. El golpe llega a 1,4 s, cuando la mayoría ya ha pasado al siguiente vídeo.",
    "tapado": "Todo igual que el bueno, salvo el texto: abajo a la derecha, debajo del pie con el nombre de usuario y de la columna de botones. Activa «Ver con la interfaz encima» y compruébalo.",
    "intro": "Un segundo de cartela con el nombre de la serie. Es bonita y no sirve: nada se mueve hasta el segundo 1 y el golpe no suena hasta 1,2 s. La marca va después del gancho, o pequeña en una esquina.",
    "plano": "Se mueve y suena a tiempo, pero el etalonaje plano y el texto gris hacen que en el feed sea un rectángulo gris más. El medidor lo caza con el contraste del primer fotograma.",
}
D = [{"k": k, "t": NOMBRE[k], "d": EXPLICA[k], "m": med[k], "v": b64(f"s19-{k}.mp4")} for k in ORDEN]
capa = b64("s19-capa-interfaz.png")
img = lambda p: f"data:image/{'png' if p.endswith('png') else 'jpeg'};base64,{b64(p)}"

def barra(nombre, valor, maximo, ok, fmt):
    pct = 0 if valor is None else min(100, 100 * valor / maximo)
    txt = "—" if valor is None else fmt.format(valor).replace(".", ",")
    return f'<div class="bar"><span>{nombre}</span><i><b style="width:{pct:.0f}%;background:var(--{"ok" if ok else "ko"})"></b></i><em>{txt}</em></div>'

filas = ""
for k in ["bien", "lento", "tapado", "intro", "plano"]:
    m = med[k]; p = m["pruebas"]
    filas += f'<div class="fila"><h4>{NOMBRE[k]}<small class="{"ok" if m["veredicto"] == "gancho" else "ko"}">{"gancho" if m["veredicto"] == "gancho" else "falla"}</small></h4>'
    filas += barra("Empieza a moverse", m["t_mov"], 1.5, p["arranca_en_marcha"], "{:.2f} s")
    filas += barra("Movimiento 1.er s", m["energia_1s"], 20, p["se_mueve_el_primer_segundo"], "{:.1f}")
    filas += barra("Contraste f0", m["contraste_f0"], 1, p["destaca_en_el_feed"], "{:.2f}")
    filas += barra("Primer golpe", m["t_sonido"], 1.5, p["suena_antes_de_medio_segundo"], "{:.2f} s")
    tf = m.get("texto_fuera", {})
    filas += f'<p class="nota">Texto: {"dentro de las tres zonas" if not tf else "fuera en " + ", ".join(sorted(set(sum(tf.values(), []))))}</p></div>'

def code(txt):
    return f'<div class="code"><button class="copy" type="button">Copiar</button><pre>{html.escape(txt)}</pre></div>'

P1 = """Modelo: Nano Banana 2.1 (gratis vía Cloudinary) · primer fotograma del reel · 9:16

Vertical 9:16 photograph, first frame of a short video already in motion: a weathered mechanic's hand, slightly motion-blurred, slamming a worn brake disc down onto a dark steel workbench, dust lifting off the surface. Camera low at bench height, 35mm lens, shallow depth of field, the disc fills the lower-middle third. Single hard warm practical light from the upper left, deep shadows, cool blue fill from a garage door far behind. Visible scratches, grease on the knuckles, natural skin texture with small cuts, five fingers correctly placed. Upper third is a clean dark wall left empty for a caption. No text, no logos, no brands. Gritty documentary look, slight film grain."""
P2 = """Modelo: Seedance 2.6 o Veo 3.1 (imagen a vídeo, 9:16, 6 s, con sonido) · fotograma inicial: el de arriba

0.0–0.4 s: the hand is already moving down; the brake disc hits the steel bench at 0.4 s with a heavy metallic thud and a puff of dust. Camera locked at bench height, a tiny jolt on impact, no zoom.
0.4–2.5 s: the hand stays pressing the disc; the disc rocks once and settles; dust drifts through the hard warm light.
2.5–6.0 s: slow push-in of a few centimetres toward the worn edge of the disc, showing the groove and the blue heat marks.
Sound: impact thud, short metallic ring, garage room tone. No music, no voice.
Keep the upper third of the frame empty and dark for on-screen text. No text, no logos, no people's faces."""
P3 = """Plantilla de gancho 9:16 (cualquier modelo de vídeo + editor) · rellena los corchetes

PRIMER FOTOGRAMA: [sujeto] ya en mitad de [verbo con impacto], nunca antes de empezar. Corta el clip 2–3 fotogramas después de que arranque el gesto.
SONIDO: [golpe, chasquido o primera palabra] antes de 0,5 s. Nada de música sola de entrada.
TEXTO (≤ 6 palabras, una pregunta o una promesa): «[¿Ese chirrido al frenar?]» entre 300 y 650 px desde arriba en 1080×1920, 108 px de margen a cada lado, nunca por debajo de 1600 px.
CONTRASTE: un punto de luz en el sujeto, fondo oscuro o limpio; el texto en el color de acento.
MARCA: después del gancho (a partir de 1,5 s) o pequeña arriba a la izquierda. Sin cartela al principio.
PORTADA: el primer fotograma ya sirve de portada; comprueba que se entiende recortado a 3:4 en la cuadrícula del perfil.
COMPROBACIÓN: python3 s19-gancho.py medir reel.mp4 --plan plan.json --variante [nombre] → las cinco pruebas en verde."""
P4 = """Arreglo sin re-generar (Change / Preserve / Constraints) · Nano Banana 2.1 edit

Change: rebuild the brake disc as one single piece: the central hat and the outer braking ring are one cast part, same rusty metal, joined by a smooth curved neck; add a slight motion blur to the fingers and the far edge of the disc, as if caught mid-slam.
Preserve: the hand pose, the five fingers, the grease and small cuts, the dust cloud, the light direction, the camera angle and the empty dark upper third.
Constraints: no text, no logos, no extra fingers, keep 9:16."""

h = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>IA Visual · Sesión 19 — Reel 9:16 con gancho en 1 s</title>
<meta name="claude:search" content="Sesión 19 de un curso de imagen y vídeo con IA sobre reels y TikTok verticales 9:16 con gancho en el primer segundo. Un reproductor vertical oscuro con acento amarillo muestra cinco versiones del mismo plano de una mano que golpea un disco de freno sobre un banco, una que funciona y cuatro con fallos (arranca tarde, texto tapado por la interfaz, cartela delante, sin contraste), con una capa que imita los botones de la app y un medidor del primer segundo. Incluye zonas seguras de TikTok, Reels y Shorts, modelos verticales, patrones de reels de taller reales, prompts, imágenes generadas revisadas y ejercicio.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;800&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header class="w">
<p class="kick">Entrenamiento IA Visual · Bloque 7, Formatos · Martes 29-12-2026</p>
<h1>Sesión 19 — Reel 9:16 con gancho en 1 s</h1>
<p class="lead">El primer segundo de un reel no es la introducción: es todo el anuncio de que merece la pena quedarse. Se decide en el montaje, no en el presupuesto. Aquí el mismo plano, cortado de cinco maneras, pasa de funcionar a no funcionar.</p>
</header>
<nav class="scroll" aria-label="Secciones"><a href="#juego">Juego del gancho</a><a href="#teoria">Teoría</a><a href="#zonas">Zonas seguras</a><a href="#modelos">Modelos 9:16</a><a href="#lab">Medidas</a><a href="#referencias">Reels reales</a><a href="#prompts">Prompts</a><a href="#imagenes">Imágenes</a><a href="#ejercicio">Ejercicio</a><a href="#cierre">Aprendizajes</a><a href="#fuentes">Fuentes</a></nav>

<section id="juego"><div class="w">
<h2>¿Cuál engancha?</h2>
<p>Las cinco versiones salen de los mismos 96 fotogramas: una mano golpea un disco de freno contra el banco. Solo cambia cómo empieza. <b>Pon sonido</b>, mira cada una como si fuera el feed y elige qué le pasa. Luego mira lo que mide el medidor.</p>
<div class="juego v916">
 <div><div class="pant vert"><video id="v" controls loop playsinline preload="auto"></video><img id="ui" class="ui" alt="" src="data:image/png;base64,{capa}" hidden></div>
 <div class="chips" id="lista" aria-label="Versiones"></div>
 <label class="tog"><input type="checkbox" id="vui"> Ver con la interfaz encima (botones y pie genéricos, sin logos)</label>
 <p class="nota">Maqueta de bloques en Blender (Cycles, 24 fps, 540×960). El sonido está sintetizado en el script de montaje.</p></div>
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
<p class="big">En el primer fotograma ya está pasando algo. Antes de medio segundo suena. Y la pregunta se lee de un vistazo, donde la app no la tapa.</p>
<div class="g3" style="margin-top:26px">
<div class="c"><h3>Entra a mitad del verbo</h3><p>El gesto ya ha empezado cuando arranca el clip. En el juego, cortar 29 fotogramas (1,2 s) de banco vacío convierte «Arranca tarde» en «Funciona». En las referencias de dramaturgia: «héroe ya en tensión, sin preparación, el problema en pantalla».</p></div>
<div class="c"><h3>El sonido manda antes</h3><p>Un golpe, un chasquido o la primera palabra antes de 0,5 s. Pero buena parte del público ve sin sonido, así que el texto tiene que contar lo mismo: la pregunta escrita no es un adorno.</p></div>
<div class="c"><h3>Seis palabras o menos</h3><p>Una pregunta o una promesa que se lea en un segundo. «¿Ese chirrido al frenar?» son cuatro palabras y una situación que el espectador reconoce. Una frase de dos líneas pide más tiempo del que tienes.</p></div>
<div class="c"><h3>Un punto de luz</h3><p>El feed es una pared de rectángulos que se mueven. Gana el que tiene un sujeto claro sobre fondo oscuro o limpio. El etalonaje plano es el que más se nota en el móvil y el que menos en el monitor del ordenador.</p></div>
<div class="c"><h3>La marca, después</h3><p>Una cartela de un segundo es un segundo sin nada que ver. El nombre de la serie va cuando ya te has quedado, o pequeño en una esquina superior.</p></div>
<div class="c"><h3>El primer fotograma es la portada</h3><p>Si no eliges otra, el perfil enseña ese fotograma recortado a 3:4. Que se entienda también así: sujeto centrado y texto dentro del recorte.</p></div>
</div>
<p class="nota" style="margin-top:20px">Las cifras que circulan («decides en 1,3 s», «el algoritmo decide a los 1,5 s») vienen de blogs de herramientas que citan estudios sin enlazar. Sirven como orientación, no como dato. Lo que sí se puede medir es tu propio clip: para eso está el medidor.</p>
</div></section>

<section id="zonas"><div class="w">
<h2>Zonas seguras en 1080×1920</h2>
<p>Cada app tapa una parte distinta: arriba la barra de pestañas, a la derecha los botones, abajo el usuario, el texto y la música. La zona común sale de tomar el margen mayor de las tres.</p>
<div class="scroll"><table class="t">
<thead><tr><th>Margen (px)</th><th>Arriba</th><th>Abajo</th><th>Izquierda</th><th>Derecha</th></tr></thead>
<tbody>
<tr><td>TikTok</td><td>108</td><td>320</td><td>60</td><td>120</td></tr>
<tr><td>Reels</td><td>210</td><td>310</td><td>60*</td><td>84–90</td></tr>
<tr><td>Shorts</td><td>120</td><td>300 (360 con la descripción abierta)</td><td>60*</td><td>96</td></tr>
<tr class="hl"><td>Zona común</td><td>210</td><td>320</td><td>60</td><td>120 → caja de 900×1390</td></tr>
</tbody></table></div>
<p class="nota">*La guía no da margen izquierdo para Reels y Shorts; se usan 60 px. Para el texto del gancho, mejor 108 px a cada lado y entre 200 y 650 px desde arriba. Son medidas orientativas de guías de terceros: las apps cambian su interfaz sin avisar.</p>
<div class="g2" style="margin-top:20px">
<figure><img src="{img('s19-zonas-bien.png')}" alt="Primer fotograma de la versión que funciona con las tres zonas seguras dibujadas y el texto en verde dentro de la zona común"><figcaption>«Funciona»: el texto (verde) cae dentro de las tres zonas.</figcaption></figure>
<figure><img src="{img('s19-zonas-tapado.png')}" alt="Primer fotograma de la versión con texto tapado: el texto en rojo cae en la franja inferior oscurecida"><figcaption>«Texto tapado»: las cajas en rojo caen en la franja que tapan el pie y los botones.</figcaption></figure>
</div>
</div></section>

<section id="modelos"><div class="w">
<h2>Modelos que ya piensan en vertical</h2>
<div class="g3">
<div class="c"><h3>Seedance 2.6</h3><p>Desde el 20-12-2026 en VideoGen: de 4 a 30 s por generación a 24 fps, 9:16 nativo, sonido sincronizado y hasta 50 referencias (con fotograma inicial y final). Para un reel entero de una tirada, el más cómodo.</p></div>
<div class="c"><h3>Veo 3.1</h3><p>Vertical nativo desde enero de 2026, a partir de imágenes de referencia, con clips de 4, 6 u 8 s y sonido. Bueno para el plano del gancho a partir de un fotograma tuyo.</p></div>
<div class="c"><h3>Kling 4.5 Preview</h3><p>Anunciado el 14-12-2026 con clips de hasta 45 s y un modo borrador barato. La nota de prensa no se pudo abrir: tómalo como titular hasta comprobarlo.</p></div>
</div>
<p class="nota">Regla práctica: genera el gancho como clip aparte de 4–6 s y móntalo delante del resto. Un clip largo de una tirada casi nunca arranca en mitad del gesto, porque los modelos empiezan los movimientos desde parado.</p>
</div></section>

<section id="lab"><div class="w">
<h2>Lo que mide el medidor</h2>
<p><code>s19-gancho.py</code> lee el clip con OpenCV y el sonido con ffmpeg. Cuatro pruebas del primer segundo y una quinta con el plan del montaje: arranca en movimiento antes de 0,25 s, se mueve lo bastante en el primer segundo, el primer fotograma tiene un punto brillante sobre el fondo (contraste ≥ 0,60), suena un golpe a −20 dBFS antes de 0,5 s y los textos caen dentro de las tres zonas.</p>
<div class="filas">{filas}</div>
<p class="nota">El contraste se mide como la diferencia entre el 0,5 % más brillante del primer fotograma y la mediana: es lo que hace que un sujeto «salte» del fondo. El movimiento es la diferencia media entre fotogramas seguidos, a 135×240.</p>
</div></section>

<section id="referencias"><div class="w">
<h2>Qué hacen los reels de taller que funcionan</h2>
<p>Búsqueda con vidIQ (5 créditos) de reels y TikToks en español de este mes que superan con mucho la mediana de su propia cuenta, con el foco en los tres primeros segundos. Diez piezas, de 3,6 a 107 veces su mediana. Lo que se repite:</p>
<div class="g3">
<div class="c"><h3>La pieza va hacia la cámara</h3><p>Cuatro de las diez arrancan con alguien sujetando la pieza sucia delante del objetivo o señalándola. El objeto es el gancho, no la cara.</p></div>
<div class="c"><h3>Golpe antes de música</h3><p>La que más se dispara respecto a su cuenta grande (24,5×) empieza con una palmada contra un piloto y su golpe seco; la música entra después. Es el mismo principio que el golpe del disco.</p></div>
<div class="c"><h3>Pregunta o cifra arriba</h3><p>«¿No tienes grúa? Mira esta cosita», «¿Tu coche llega a 300.000 km?»: preguntas de menos de seis palabras o un dato chocante (kilómetros, precio) en texto grande arriba.</p></div>
</div>
<p class="nota">Ninguna de las diez abre con cartela de marca. Ojo: son datos que devuelve vidIQ sobre cuentas ajenas, de un solo mes y una sola búsqueda; se usan como patrón, no como regla.</p>
</div></section>

<section id="prompts"><div class="w">
<h2>Prompts listos</h2>
<h3>1 · Primer fotograma (imagen)</h3>{code(P1)}
<h3>2 · El gancho en vídeo (imagen a vídeo)</h3>{code(P2)}
<h3>3 · Plantilla de gancho para cualquier reel</h3>{code(P3)}
<h3>Extra · Arreglar la imagen sin re-generar</h3>{code(P4)}
</div></section>

<section id="imagenes"><div class="w">
<h2>Imágenes generadas y revisadas</h2>
<p>Dos imágenes con Nano Banana 2.1 vía Cloudinary (gratis, quedan 13 de 50 créditos de generación este mes): el prompt 1 y un prompt flojo. Canva volvió a fallar. Esta vez sí se han podido revisar antes de publicar: el conector de Wonder lee la imagen por su enlace público.</p>
<div class="g2">
<figure><img src="{img('s19-ia-gancho-mano.jpg')}" alt="Mano de mecánico con grasa apretando un disco de freno oxidado sobre un banco metálico, polvo levantándose, luz cálida desde arriba a la izquierda"><figcaption><b>Prompt de director.</b> Manos: cuatro dedos y el pulgar escondido detrás, nudillos y cortes creíbles, sin dedos de más. Texto: ninguno, como se pidió. Piel: con poros y suciedad, nada de plástico. Fallos: el disco parece dos piezas (campana suelta encima de la pista) y la mano está congelada aunque se pidió desenfoque de movimiento. Se corrigen con el prompt extra.</figcaption></figure>
<figure><img src="{img('s19-ia-gancho-flojo.jpg')}" alt="Banco de taller lleno de herramientas con un disco de freno en el centro, plano general con luz plana"><figcaption><b>Prompt flojo</b> («un banco de taller con un disco, nada se mueve»). Técnicamente limpia, y justo por eso no sirve de gancho: todo está enfocado, nada se mueve, la luz es plana y el disco compite con veinte herramientas. Sin texto ni logos raros; las llaves salen bien.</figcaption></figure>
</div>
</div></section>

<section id="ejercicio"><div class="w">
<h2>Ejercicio</h2>
<ol class="pasos">
<li>Juega las cinco versiones sin mirar la respuesta. Activa la interfaz encima en la tercera pasada.</li>
<li>Coge un clip tuyo de Natural Life RP o de Averías Comunes y busca el fotograma en el que empieza el gesto principal. Corta 2–3 fotogramas después: ese es tu primer fotograma.</li>
<li>Escribe la pregunta del gancho en seis palabras o menos y colócala entre 300 y 650 px desde arriba.</li>
<li>Exporta a 1080×1920 y pásale el medidor: <code>python3 s19-gancho.py medir reel.mp4 --plan plan.json --variante mio --zonas zonas.png</code>. Si algo sale en rojo, arréglalo y vuelve a medir.</li>
<li>Genera el prompt 2 con tu propio fotograma inicial y compara su primer segundo con el de tu montaje.</li>
</ol>
</div></section>

<section id="cierre"><div class="w">
<h2>Aprendizajes</h2>
<ul class="l">
<li><b>El gancho es un corte.</b> Las cinco versiones usan los mismos fotogramas. La que funciona solo quita 1,2 s del principio y pone el texto en su sitio.</li>
<li><b>El primer fotograma tiene que enseñar el sujeto.</b> El primer corte empezaba en el fotograma 26 y la mano solo asomaba por el borde: pasaba el medidor gracias al texto, pero no se veía qué pasaba. Se movió al 29, con mano y disco en cuadro; el golpe queda a 0,2 s.</li>
<li><b>Un corte cuenta como movimiento.</b> La versión con cartela saca 10,7 de movimiento en el primer segundo, casi como la buena, porque el salto de cartela a escena es un cambio enorme de un fotograma. Por eso el medidor no se fía solo de la media: exige que el movimiento empiece antes de 0,25 s.</li>
<li><b>El umbral de contraste es de la casa.</b> «Lo más brillante frente a la mediana» separa el etalonaje plano (0,53) del bueno (0,78), y el 0,60 está calibrado con estos cinco clips. Con material tuyo puede pedir otro número: mide primero un reel que ya te funcione.</li>
<li><b>Las imágenes de Cloudinary ya se pueden revisar.</b> El entorno no llega a Cloudinary, pero el conector de Wonder sí lee la imagen por su enlace público. Pendiente de dos sesiones, resuelto.</li>
<li><b>Los modelos arrancan desde parado.</b> Ni el prompt de imagen consigue el desenfoque de movimiento a la primera: pedir «ya en marcha» no basta, hay que cortar.</li>
</ul>
<h2 style="margin-top:30px">Qué mejorar</h2>
<ul class="l">
<li>La mano de la carta de ajuste está a medias: hay mano en el plató (de bloques) y revisión de mano en la imagen de IA, pero el medidor no comprueba dedos. Pasa a la 20, donde el anuncio de Natural Life RP necesita manos que agarren cosas.</li>
<li>El medidor confía en el plan del montaje para saber dónde está el texto. Un clip ajeno no lo trae: habría que detectar el texto con OCR (Tesseract o EasyOCR) antes de comprobar las zonas.</li>
<li>Orshot (100 créditos) y Picsart (5 créditos) siguen sin usarse: en la 20 y la 21 toca plantilla de anuncio y versiones por red, y ahí el coste por segundo de Orshot compensa.</li>
<li>La portada en 3:4 se explica pero no se mide: añadir al medidor un recorte 3:4 que compruebe que sujeto y texto siguen dentro.</li>
</ul>
<p class="nota" style="margin-top:22px"><b>Estudio:</b> lidera IA visual (prompts-video, estudio-ia-visual y la referencia de retención de visual-skills, con Blender como plató, OpenCV como medidor y Cloudinary con Nano Banana 2.1 para las imágenes), con Creativo y Calidad. Creativo propuso un tablero de ganchos, un reel completo o un juego con el mismo material; ganó el juego porque aísla la única variable que importa, el primer segundo. Calidad obligó a medir antes de publicar, tumbó la primera medida de contraste y exigió revisar las imágenes de IA antes de enseñarlas. Herramientas nuevas en esta sesión: el conector de Wonder como visor de imágenes y vidIQ para referencias reales.</p>
</div></section>

<section id="fuentes"><div class="w">
<h2>Fuentes</h2>
<ul class="l">
<li><a href="https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide">AdaptlyPost — Social media safe zones (act. 12-12-2026)</a></li>
<li><a href="https://www.trymypost.com/blog/instagram-reels-safe-zones-text-placement-2026">TryMyPost — Instagram Reels safe zones and text placement (10-03-2026)</a></li>
<li><a href="https://www.opus.pro/blog/viral-tiktoks-first-3-seconds-2026">OpusClip — 8 things viral TikToks do in the first 3 seconds (act. 23-12-2026)</a></li>
<li><a href="https://blog.mean.ceo/video-hook-retention-statistics/">Mean CEO — Video hook retention statistics (act. 24-12-2026)</a></li>
<li><a href="https://www.globenewswire.com/news-release/2026/12/20/3424836/0/en/seedance-2-6-now-in-videogen.html">GlobeNewswire — Seedance 2.6, now in VideoGen (20-12-2026)</a></li>
<li><a href="https://www.techcrunch.com/2026/01/13/googles-update-for-veo-3-1-lets-users-create-vertical-videos-through-reference-images/">TechCrunch — Veo 3.1 y vídeo vertical (13-01-2026)</a></li>
<li><a href="https://www.plataformamedia.com/en/2026/12/14/media-outreach-508146/">Plataforma Media — Kling 4.5 Preview (14-12-2026, no se pudo abrir)</a></li>
<li><a href="https://github.com/smixs/visual-skills">visual-skills de Serge Shima (CC BY 4.0) — video/references/retention.md y dramaturgy.md</a></li>
</ul>
</div></section>

<script>
{{
const D={json.dumps(D, ensure_ascii=False)};
const v=document.getElementById('v'),lista=document.getElementById('lista'),resp=document.getElementById('resp'),res=document.getElementById('res'),tt=document.getElementById('tt'),pts=document.getElementById('pts');
let cur=0,acier=0,hechas=new Set();
const OP=['Funciona','Arranca tarde','Texto tapado','Cartela delante','No destaca'];
function f(x,u,d=2){{return x==null?'—':x.toFixed(d).replace('.',',')+u}}
function pon(i){{cur=i;v.src='data:video/mp4;base64,'+D[i].v;v.play().catch(()=>{{}});tt.textContent='Versión '+(i+1);res.innerHTML='';
 [...lista.children].forEach((b,j)=>b.classList.toggle('on',j===i));[...resp.children].forEach(b=>b.disabled=false)}}
D.forEach((d,i)=>{{const b=document.createElement('button');b.type='button';b.textContent='Versión '+(i+1);b.onclick=()=>pon(i);lista.appendChild(b)}});
OP.forEach(o=>{{const b=document.createElement('button');b.type='button';b.textContent=o;b.onclick=()=>{{
 const d=D[cur],ok=o===d.t;if(!hechas.has(cur)){{hechas.add(cur);if(ok)acier++}}
 const m=d.m;res.innerHTML='<p class="v '+(ok?'ok':'ko')+'">'+(ok?'¡Eso es!':'Es «'+d.t+'»')+'</p><p>'+d.d+'</p><p class="nota">Medidor: empieza a moverse a '+f(m.t_mov,' s')+' · movimiento '+f(m.energia_1s,'',1)+' · contraste '+f(m.contraste_f0,'')+' · primer golpe a '+f(m.t_sonido,' s')+' · <b>'+(m.veredicto==='gancho'?'gancho':'falla')+'</b></p>';
 pts.textContent='Aciertos: '+acier+' de '+hechas.size+(hechas.size===D.length?' · ¡Las cinco vistas!':'');[...resp.children].forEach(x=>x.disabled=true)}};resp.appendChild(b)}});
document.getElementById('vui').onchange=e=>{{document.getElementById('ui').hidden=!e.target.checked}};
document.querySelectorAll('.copy').forEach(b=>b.onclick=()=>{{const t=b.nextElementSibling.textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>{{b.textContent='Copiado';setTimeout(()=>b.textContent='Copiar',1400)}}).catch(()=>{{const r=document.createRange();r.selectNodeContents(b.nextElementSibling);const s=getSelection();s.removeAllRanges();s.addRange(r)}})}});
pon(0);
}}
</script>
</body>
</html>"""
open(OUT, "w").write(h)
print("ok", OUT, round(len(h) / 1024), "KB")
