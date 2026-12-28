# Genera el HTML de la sesión 19 (montaje, subtítulos y versiones por red de «Cuatro humos»).
# Uso: python3 s19_pagina.py CARPETA_SALIDA_DE_s19_versiones SALIDA.html
import sys, os, base64, html, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D, OUTF = sys.argv[1:3]; W = f'{D}/web'
def b64(p, mime): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
e = html.escape
AQUI = os.path.dirname(os.path.abspath(__file__))
CSS = re.findall(r'<style>(.*?)</style>', open(f'{AQUI}/../2026-12-23_sesion-17.html').read(), re.S)[0]
CSS += """
.vers{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:6px}
.ver{background:#0d0d0d;border:1px solid var(--line);border-radius:12px;color:var(--text);min-height:64px;padding:10px 12px;font:600 15px system-ui,sans-serif;cursor:pointer;text-align:left}
.ver small{display:block;font-weight:400;color:#9a9a9a;margin-top:3px}
.ver[aria-pressed=true]{border-color:var(--acc);background:#1c1806}
.marco{display:flex;justify-content:center;align-items:center;background:#050505;border-radius:14px;min-height:420px}
.marco video{max-height:70vh;max-width:100%;border-radius:10px}
.karaoke{font:700 26px 'Inter Display',Inter,system-ui,sans-serif;text-align:center;padding:22px 10px;background:#0b0b0b;border-radius:12px;min-height:2.4em;margin-top:10px}
.karaoke span{transition:color .08s,transform .08s;display:inline-block;margin:0 .18em}.karaoke span.on{color:var(--acc);transform:scale(1.06)}
.ficha{margin-top:12px;min-height:7em}
"""
VERS = [
 ('V1', 'Vertical 27 s', 'YouTube Shorts, web y TikTok largo', 'V1.mp4', '720 × 1280 · 9:16 · 27,3 s · −14 LUFS',
  'La versión completa con subtítulo palabra a palabra. La frase quemada del máster queda bajo una banda esmerilada y encima va el subtítulo nuevo, en bloques de 2 a 5 palabras. La palabra que suena se pone dorada.'),
 ('V2', 'Vertical 12 s', 'TikTok, Reels y Shorts', 'V2.mp4', '720 × 1280 · 9:16 · 12,0 s · −14 LUFS',
  '18 tiempos exactos: 2 de gancho, 3 por color y 4 de cierre. En 2 s no cabe una frase de 10 palabras, así que cada plano lleva una sola palabra clave. El aviso de seguridad del humo espeso se queda.'),
 ('V3', 'Horizontal 27 s', 'YouTube, la web y la tele (Fire TV)', 'V3.mp4', '1920 × 1080 · 16:9 · 27,3 s · −14 LUFS',
  'El vertical en el centro y el fondo desenfocado. A los lados, la pregunta y la leyenda de los cuatro colores, con letra grande para leerla a 3 metros. Hay paneles porque en horizontal sobran dos tercios del cuadro.'),
 ('V4', 'Feed 4:5 27 s', 'Feed de Instagram y Facebook', 'V4.mp4', '1080 × 1350 · 4:5 · 27,3 s · −14 LUFS',
  'Recorte de 180 a 1080 px del vertical. Entran el aviso de recreación, los rótulos, las fichas y Tuerca, y se quedan fuera el cielo y el asfalto vacío.'),
]
VJS = json.dumps([{'id': i, 't': t, 'd': d, 'm': m, 'x': x, 'src': b64(f'{W}/{f}', 'video/mp4')} for i, t, d, f, m, x in VERS], ensure_ascii=False)
BOTONES = ''.join(f'<button class="ver" data-i="{k}" aria-pressed="{str(k==0).lower()}">{i} · {e(t)}<small>{e(d)}</small></button>' for k, (i, t, d, f, m, x) in enumerate(VERS))

# Subtítulos de muestra para el simulador (mismos bloques que el ASS)
ass = open(f'{D}/v1_karaoke.ass').read()
ev = []
for l in ass.splitlines():
    if l.startswith('Dialogue:'):
        p = l.split(',', 9); a, b = p[1], p[2]
        def s(t): h, m, x = t.split(':'); return int(h)*3600 + int(m)*60 + float(x)
        txt = re.sub(r'\{[^}]*\}', '§', p[9]); pal = [w for w in re.sub(r'§', ' § ', txt).split()]
        # posición de la palabra activa = la que va entre dos §
        partes = p[9]; activa = len(re.findall(r'\S+', re.sub(r'\{[^}]*\}', '', partes.split(r'{\c&H003DC8FF')[0])))
        ev.append({'a': round(s(a), 2), 'b': round(s(b), 2), 'w': re.sub(r'\{[^}]*\}', '', p[9]).split(), 'k': activa})
KJS = json.dumps(ev, ensure_ascii=False)

TIEMPOS = [('Gancho', '0,00–1,33', '2', '¿De qué color sale tu humo?', '—', 'Humo azul en macro, ya saliendo'),
           ('Blanco fino', '1,33–3,33', '3', 'Blanco y fino · Normal si se va en minutos', 'Es agua', 'Del plano 3 del máster, 4,67–6,67 s'),
           ('Blanco espeso', '3,33–5,33', '3', 'Blanco y espeso · Al taller ya', 'Refrigerante', 'Con el aviso «para en un sitio seguro y apaga»'),
           ('Azul', '5,33–7,33', '3', 'Azul · Que lo revisen pronto', 'Quema aceite', 'Del plano 5, 14,08–16,08 s'),
           ('Negro', '7,33–9,33', '3', 'Negro · Empieza por el filtro de aire', 'Sobra gasolina', 'Del plano 6, 18,75–20,75 s'),
           ('Cierre', '9,33–12,00', '4', 'Guárdalo para la próxima mañana fría', '—', 'Las cuatro fichas en fila: la imagen para guardar')]
SB = ''.join(f'<tr><td data-l="Plano">{k+1} · {e(a)}</td><td data-l="Tiempo">{b} s</td><td data-l="Tiempos">{c}</td><td data-l="Rótulo">{e(d)}</td><td data-l="Palabra clave">{e(x)}</td><td data-l="De dónde sale">{e(f)}</td></tr>' for k, (a, b, c, d, x, f) in enumerate(TIEMPOS))

ANCLA = """TUERCA (same in every clip): a small glossy zinc-yellow (#FFC83D) hexagonal steel nut, about the size of a small cat next to a car wheel, a flat hexagonal front face with a dark threaded hole in the middle and two large round white eyes with black pupils above it, no mouth, no arms, a red workshop rag tied on its right side, two short dark steel legs with washer feet.
PLACE (same in every clip): the rear of a generic blue-grey compact car with no badges and a blank light-grey number plate, a chrome tailpipe at the left under the bumper, a quiet street at cold blue dawn, dark asphalt, a warm street lamp on the right."""
SEED = f"""Seedance 2.6 · image references · 9:16 · 720p · 12 s · audio on
References: @Tuerca = the four-view turnaround of the nut mascot. @Coche = keyframe s18_K03_fino.jpg (car rear and street, composition and light only).

{{ANCLA}}

No people at any moment. No text, no subtitles, no letters, no logos. Shots 2 to 5 share one locked camera position, lens and light: only the smoke changes. Every stage ends on a clear, still state.

Stage 1, 0–1.3 s: static macro, 50mm, on the chrome tailpipe tip. Blue-grey smoke is already curling out at the first frame and drifts right. End state: a full curl of blue smoke filling the right half.
Cut to Stage 2, 1.3–3.3 s: low locked medium shot, 30mm, three-quarter rear, @Tuerca already standing right of the tailpipe. Thin white vapour puffs out and vanishes within a second. End state: clean air, @Tuerca calm.
Cut to Stage 3, 3.3–5.3 s: same framing. Thick white smoke pours out without thinning and rolls over @Tuerca, who shuts both eyes. End state: @Tuerca half hidden in white.
Cut to Stage 4, 5.3–7.3 s: same framing. A steady stream of blue-grey smoke. @Tuerca turns a quarter toward the tailpipe. End state: @Tuerca looking at the smoke.
Cut to Stage 5, 7.3–9.3 s: same framing. Black sooty smoke in short bursts. @Tuerca blinks twice. End state: a dark cloud drifting right.
Cut to Stage 6, 9.3–12 s: the camera pulls back slowly and rises; the smoke clears; the street is still. End state: @Tuerca small in the lower third looking at the camera, empty dark sky in the upper half.

Audio: one steady low idle under every cut, the puffs change character per stage (high short hisses, long low whooshes, medium puffs, rough low bursts), total silence from 9.3 s to 10.6 s, then one soft low hit. No background music, no narration."""
KLING = """Kling 4.5 Preview · text to video · 16:9 · 1080p · 10 s · native sound on
A locked-off wide shot, 24mm, at bumper height, of the rear of a generic blue-grey compact car with no badges and a blank light-grey number plate, parked on a quiet street at cold blue dawn. The car sits in the centre third of the frame. The left third and the right third are calm and dark: wet asphalt on the left, a low brick wall and a warm street lamp on the right, nothing that draws the eye.
A thin white vapour puffs from the chrome tailpipe every two seconds and fades. The lamp light flickers once, gently, at 6 s. The camera never moves.
Sound: a steady low four-cylinder idle and soft exhaust hisses, a distant bird at 3 s. No music, no voices.
No people, no text, no letters, no subtitles, no logos, no fire."""
def bloque(n, i, txt): return f'<div class="ph"><h3>{n}</h3><button class="copy" data-t="pr{i}" aria-pressed="false">Copiar</button></div><pre id="pr{i}">{e(txt)}</pre>'
PROMPTS = bloque('Seedance 2.6 · el corte de 12 s, nativo en una pasada', 1, SEED.replace('{ANCLA}', ANCLA)) + bloque('Kling 4.5 Preview · placa ancha para la versión 16:9', 2, KLING)

AUD = [
 ('Duración', '«make a 12 second version»: Seedance reparte el tiempo a su aire', 'Seis etapas con su tiempo y un estado final visible cada una, que es la estructura que mejor respeta el modelo'),
 ('Comparación', 'Cada color con un encuadre nuevo', '«one locked camera position, lens and light»: solo cambia el humo, igual que en el máster'),
 ('Texto', 'Palabra clave pedida dentro del vídeo', '«no text, no letters»: las palabras clave y los subtítulos se ponen en el montaje, donde se pueden corregir'),
 ('Cierre', 'El último plano acaba porque se acaba el tiempo', 'Estado final escrito: Tuerca pequeño abajo y cielo vacío arriba, con hueco para el título'),
 ('Silencio', 'Música continua de fondo', 'Silencio de 1,3 s antes del golpe final, el mismo que en el máster'),
 ('16:9', '«make it widescreen»: el modelo estira el vertical o pone el coche a un lado', 'Coche en el tercio central y tercios laterales oscuros, reservados para los paneles'),
 ('Movimiento de fondo', 'Placa ancha con humo de colores', 'Solo vapor fino que se repite: el fondo acompaña y el color lo pone el vertical del centro'),
]
AUDITORIA = ''.join(f'<tr><td data-l="Control">{e(a)}</td><td data-l="Primer borrador">{e(b)}</td><td data-l="Versión final">{e(c)}</td></tr>' for a, b, c in AUD)

FALLOS = [
 ('La banda esmerilada se leía como una barra', 'Bordes rectos y oscuros de lado a lado en los cinco fotogramas', 'Bordes fundidos de 28 px y brillo −10 %. Todavía se intuye en fondos claros (ver «Qué mejorar»)'),
 ('El marcador «Aquí va tu clip real» salía en el corte de 12 s', 'Visible a los 2,5 s del V2', 'Se tapa en las cuatro versiones. Un marcador de producción nunca se publica'),
 ('«pasa.» se quedaba sola en pantalla', 'Bloque de una palabra a los 3,4 s', 'Las cláusulas de una palabra se pegan a la siguiente («Negro: sobra gasolina») o a la anterior («es agua. Normal.»)'),
 ('Dos bloques a la vez durante 0,12 s', 'El adelanto del bloque nuevo se pisaba con el final del anterior', 'Cada bloque termina cuando entra el siguiente'),
 ('«Blanco y fino al / arrancar» partía mal la frase', 'Bloque que acababa en «al»', 'Un bloque nunca termina en palabra de función: «al», «del», «y», «en»…'),
 ('La frase del gancho no se tapaba', 'Subtítulo quemado y subtítulo nuevo superpuestos de 1,5 a 4,1 s', 'Las ventanas de esmerilado salen de la partitura e incluyen la primera frase'),
 ('Sonaba flojo', '−18,3 LUFS el V1 y −20,7 el V2', 'Normalizado en dos pasadas a −14 LUFS y pico −1 dB: −14,6 y −14,0 medidos'),
]
TFALLOS = ''.join(f'<tr><td data-l="Fallo">{e(a)}</td><td data-l="Dónde lo vi">{e(b)}</td><td data-l="Arreglo">{e(c)}</td></tr>' for a, b, c in FALLOS)

MAT = [('Un máster, cuatro cortes con la partitura', 9, 9, 9, 10, 9.3), ('Regenerar cada versión con IA nativa en su formato', 8, 7, 7, 4, 6.5), ('Reencuadre automático con Picsart', 6, 6, 7, 5, 6.0)]
TMAT = ''.join(f'<tr><td data-l="Idea">{e(a)}</td><td data-l="Impacto">{b}</td><td data-l="Claridad">{c}</td><td data-l="Encaje">{d}</td><td data-l="Coste">{f}</td><td data-l="Media"><b>{str(g).replace(".", ",")}</b></td></tr>' for a, b, c, d, f, g in MAT)

img = lambda n: b64(f'{W}/{n}', 'image/jpeg')
SRT = open(f'{D}/cuatro-humos_27s.srt').read()

H = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Vídeo IA · Sesión 19 — Montaje, subtítulos y versiones por red</title>
<meta name="claude:search" content="Sesión 19 de un laboratorio de vídeo con IA: del explicativo «Cuatro humos» salen cuatro versiones (vertical de 27 s con subtítulo palabra a palabra, corte de 12 s para TikTok y Reels, horizontal 16:9 para YouTube y la tele, y 4:5 para el feed), con sonoridad a −14 LUFS, subtítulos SRT y prompts de Seedance 2.6 y Kling 4.5.">
<style>{CSS}</style>
</head>
<body>
<main>
<header>
<p class="meta">Laboratorio de Vídeo IA · Sesión 19 de 24 · lunes 28-12-2026</p>
<h1>Un máster, cuatro cortes: montaje, subtítulos y versiones por red</h1>
<p class="lead">Del explicativo «Cuatro humos» de la sesión 18 salen cuatro vídeos listos para subir. Cada uno tiene su duración, su cantidad de texto y su encuadre, y los cuatro suenan igual de fuerte. Todo se recalcula desde la misma partitura, así que un cambio en el máster llega a las cuatro versiones con un solo comando.</p>
<div class="hero">
  <figure class="marco"><video id="v" controls playsinline preload="metadata" poster="{img('poster.jpg')}"></video></figure>
  <div>
    <h2>Elige la versión</h2>
    <p class="nota">Cada botón carga su vídeo. Compáralos con el móvil en silencio: así los ve la mayoría.</p>
    <div class="vers">{BOTONES}</div>
    <div class="ficha" id="ficha" aria-live="polite"></div>
    <div class="cifras">
      <div><p class="big">4</p><p>versiones desde un máster</p></div>
      <div><p class="big">18</p><p>tiempos exactos en el corte de 12 s</p></div>
      <div><p class="big">−14</p><p>LUFS en todas</p></div>
    </div>
  </div>
</div>
</header>
<nav class="scroll" aria-label="Secciones">
<a href="#idea">Idea</a><a href="#semana">Esta semana</a><a href="#tecnica">Técnica</a><a href="#subtitulos">Subtítulos</a><a href="#storyboard">Storyboard</a><a href="#prompts">Prompts</a><a href="#auditoria">Auditoría</a><a href="#fotogramas">Fotogramas</a><a href="#ejercicio">Ejercicio</a><a href="#aprendizajes">Aprendizajes</a><a href="#mejorar">Qué mejorar</a><a href="#estudio">Estudio</a>
</nav>

<section id="idea">
<h2>Hacer una versión no es cambiar el tamaño</h2>
<p>Si encoges un vídeo de 27 s a 12 s acelerándolo, las frases van a 300 palabras por minuto, y nadie lee tan rápido. Si lo pasas a 16:9 recortándolo, cortas los rótulos. Cada red pide otro tiempo de lectura, otra cantidad de texto y otro hueco libre de interfaz. La versión se monta otra vez con las mismas piezas.</p>
<p>Por eso el máster se guarda con su partitura: dónde empieza cada plano, cada frase y cada rótulo. Con eso un programa sabe qué tapar, dónde cortar a tiempo de música y en qué momento entra cada palabra del subtítulo. Atiende lo que pedía la sesión 18: «sacar las versiones de 27 s y de 12 s, con subtítulos palabra a palabra». Y añade las dos que faltaban para tus pantallas: la horizontal para YouTube y el Fire TV, y la 4:5 para el feed.</p>
</section>

<section id="semana">
<h2>Lo que ha cambiado este mes</h2>
<div class="scroll"><table class="stack"><thead><tr><th>Modelo</th><th>Fecha</th><th>Qué trae</th></tr></thead><tbody>
<tr><td data-l="Modelo">Seedance 2.6 (ByteDance)</td><td data-l="Fecha">16-12</td><td data-l="Qué trae">Clips de 4 a 30 s con sonido sincronizado. Permite hacer el corte de 12 s de una sola pasada.</td></tr>
<tr><td data-l="Modelo">Muse Video 2 (Meta)</td><td data-l="Fecha">16-12</td><td data-l="Qué trae">Hasta 30 s con referencias de imagen, vídeo o audio. Meta lo cobra a 0,08 $ por segundo, sin cuota gratuita conocida.</td></tr>
<tr><td data-l="Modelo">PixVerse V7</td><td data-l="Fecha">15-12</td><td data-l="Qué trae">60 s de una pasada con audio, todavía en beta.</td></tr>
<tr><td data-l="Modelo">Kling 4.5 Preview</td><td data-l="Fecha">14-12</td><td data-l="Qué trae">De 3 a 45 s a 480p o 1080p. Solo para suscriptores, y la API solo para empresas seleccionadas.</td></tr>
<tr><td data-l="Modelo">FLUX 3.1 Video (Black Forest Labs)</td><td data-l="Fecha">9-12</td><td data-l="Qué trae">Texto a vídeo, animar un fotograma, editar vídeo y de 1 a 8 referencias.</td></tr>
<tr><td data-l="Modelo">HappyWan (Alibaba)</td><td data-l="Fecha">7-12</td><td data-l="Qué trae">Hasta 45 s, de 480p a 1080p. Es la línea de Wan.</td></tr>
<tr><td data-l="Modelo">Veo</td><td data-l="Fecha">—</td><td data-l="Qué trae">Nada nuevo. Los extremos de Veo 3.1 Preview se cerraron el 22-10 y Omni 1.1 pasa a funcionar sobre Omni 1.2.</td></tr>
</tbody></table></div>
<p class="nota">El rastreador de Magic Hour (actualizado el 26-12) no dice nada de Runway, Luma ni Hailuo en noviembre y diciembre, y no aparecen modelos abiertos nuevos. Los precios que da son los de su propia API.</p>
<p>Sobre subtítulos, las guías de este mes coinciden en lo básico: líneas de 3 a 7 palabras, cada bloque entre 1,5 y 3 s, en el tercio central y lejos del 25 % de abajo. YouTube recomienda 32 a 42 caracteres y como mucho dos líneas, con el texto entrando 0,1 a 0,3 s antes que la voz. Las cifras de «más tiempo de visionado» que publican (del 12 al 40 %) son de proveedores y no citan estudio, así que aquí no se usan como argumento.</p>
<p>Ninguna red publica una zona segura oficial en píxeles para vídeos que no son anuncios: Reap da porcentajes (15 % arriba, 25–35 % abajo, 10–15 % a los lados) y avisa de que no son oficiales. Nuestra zona de la sesión 18 (200 px arriba y 380 abajo en 1280, es decir 16 % y 30 %) cae dentro de ese margen.</p>
</section>

<section id="tecnica">
<h2>Siete reglas para sacar versiones</h2>
<div class="reglas">
<div><h3>Corta a tiempo de música</h3><p>El corte de 12 s son 18 tiempos de 0,667 s: 2 de gancho, 4 colores de 3 tiempos y 4 de cierre. Cada corte cae en un tiempo y la cama de motor no salta.</p><p class="mal">Cortar a ojo «unos 2,5 s por color»</p><p class="bien">2 + 4×3 + 4 = 18 tiempos = 12,00 s</p></div>
<div><h3>Una idea de texto por plano en el corto</h3><p>En 2 s se leen 7 u 8 palabras como mucho. La frase de 10 palabras se quita y queda una palabra clave: «Es agua», «Refrigerante», «Quema aceite», «Sobra gasolina».</p></div>
<div><h3>Subtítulo palabra a palabra</h3><p>Bloques de 2 a 5 palabras cortados por la puntuación. Cada palabra dura según sus sílabas, el bloque entra 0,12 s antes que la voz y la palabra que suena se pone en #FFC83D un 6 % más grande.</p></div>
<div><h3>Tapa lo quemado y respeta la seguridad</h3><p>La frase quemada del máster se esmerila solo mientras dura, con los bordes fundidos. El marcador «Aquí va tu clip real» no sale en ninguna versión. El aviso «para en un sitio seguro y apaga» no se tapa nunca.</p></div>
<div><h3>Cada formato, su encuadre</h3><p>Para 16:9, el vertical va en el centro sobre un fondo desenfocado, con paneles laterales que se leen a 3 m: título de 66 px y textos de 28 px como mínimo en 1080. Para 4:5 se recorta de 180 a 1080 px y entra todo lo que importa.</p></div>
<div><h3>Todas suenan igual de fuerte</h3><p>Las redes bajan lo que pasa de unos −14 LUFS, pero no suben lo que llega flojo. Las cuatro versiones se normalizan en dos pasadas a −14 LUFS con pico −1 dB.</p></div>
<div><h3>Subtítulos quemados y además en archivo</h3><p>El quemado sirve en el móvil sin sonido. El SRT sirve para subirlo a YouTube, lo leen los lectores de pantalla y se puede traducir. Los dos salen de la misma partitura.</p></div>
</div>
</section>

<section id="subtitulos">
<h2>Así entra cada palabra</h2>
<p>Pulsa reproducir en el V1 y mira el subtítulo de abajo: son los mismos bloques y los mismos tiempos que lleva quemados el vídeo.</p>
<div class="karaoke" id="kar" aria-live="off">—</div>
<h3>Cómo se reparte el tiempo</h3>
<p>Cada frase de la voz tiene un inicio y una duración medidos en la sesión 18. Dentro de la frase, cada palabra recibe una parte proporcional a sus sílabas, y un poco más si lleva coma, dos puntos o punto, porque ahí la voz respira. «refrigerante» (5 sílabas) se queda en pantalla cinco veces más que «y». Cuando se mezcle la voz real, se ajusta en un minuto con la forma de onda.</p>
<h3>El SRT para subir a YouTube</h3>
<pre>{e(SRT)}</pre>
</section>

<section id="storyboard">
<h2>Storyboard del corte de 12 s</h2>
<p>Se trabaja con los mismos planos del máster y otro reparto: sin la entrada de Tuerca ni la pausa, y con el gancho directamente en el humo.</p>
<div class="scroll"><table class="stack"><thead><tr><th>Plano</th><th>Tiempo</th><th>Tiempos</th><th>Rótulo</th><th>Palabra clave</th><th>De dónde sale</th></tr></thead><tbody>{SB}</tbody></table></div>
<p class="nota">Los trozos de sonido se empalman con fundidos de 8 a 12 ms. Son tan cortos que no se oyen, pero quitan el clic del corte.</p>
</section>

<section id="prompts">
<h2>Prompts para dos modelos</h2>
<p><b>Seedance 2.6</b> es nuevo este mes y llega a 30 s con sonido. Con él se puede hacer el corte de 12 s de una pasada, en vertical nativo. Se escribe por etapas, cada una con su tiempo y su estado final. <b>Kling 4.5 Preview</b> sirve para el 16:9: una placa ancha con el coche en el centro y los lados oscuros, que sustituye al fondo desenfocado. Los dos son de pago o solo para suscriptores, así que quedan escritos y no se generan.</p>
{PROMPTS}
</section>

<section id="auditoria">
<h2>Lo que Calidad encontró en los prompts</h2>
<div class="scroll"><table class="stack"><thead><tr><th>Control</th><th>Primer borrador</th><th>Versión final</th></tr></thead><tbody>{AUDITORIA}</tbody></table></div>
<p>La referencia de Serge Shima (retention.md) dice que su skill no recorta material ya rodado, solo escribe prompts. El montaje de hoy lo hace un programa propio con ffmpeg, y la skill se usa solo para los dos prompts nuevos.</p>
</section>

<section id="fotogramas">
<h2>Fotogramas revisados y lo que arreglé</h2>
<figure><img loading="lazy" src="{img('hoja_b.jpg')}" alt="Seis fotogramas del corte de 12 s: gancho, cuatro colores con su palabra clave y cierre"><figcaption>V2 · 12 s: un fotograma por plano, con la palabra clave en dorado</figcaption></figure>
<figure><img loading="lazy" src="{img('hoja_a.jpg')}" alt="Tres fotogramas del V1 con el subtítulo palabra a palabra"><figcaption>V1 · 27 s: el subtítulo nuevo sobre la banda esmerilada</figcaption></figure>
<div class="claves">
<figure><img loading="lazy" src="{img('f_v3.jpg')}" alt="Versión horizontal con paneles laterales"><figcaption>V3 · 16:9 con la pregunta y la leyenda a los lados</figcaption></figure>
<figure><img loading="lazy" src="{img('f_v4.jpg')}" alt="Versión 4:5 con el cierre de las cuatro fichas"><figcaption>V4 · 4:5, el cierre entero dentro del recorte</figcaption></figure>
</div>
<div class="scroll"><table class="stack"><thead><tr><th>Fallo</th><th>Dónde lo vi</th><th>Arreglo</th></tr></thead><tbody>{TFALLOS}</tbody></table></div>
</section>

<section id="ejercicio">
<h2>Ejercicio: el corte de 6 segundos</h2>
<ol>
<li>Haz un corte de 9 tiempos (6,00 s) para un anuncio de YouTube que no se puede saltar o para una historia: 2 de gancho, 3 de un solo color y 4 de cierre.</li>
<li>Elige el color y explica por qué en una frase. Pista: solo uno tiene el semáforo en rojo.</li>
<li>Escribe su SRT a mano con los tiempos de la tabla y comprueba que ningún bloque pase de 3 s.</li>
<li>Pon el V3 en el Fire TV y míralo desde el sofá. ¿Lees «Al taller ya» sin acercarte?</li>
<li>Pon el V2 en el móvil sin sonido. Si al acabar no sabes qué humo es grave, la palabra clave no funciona: cámbiala.</li>
</ol>
<p class="nota">Si quieres que lo monte yo, dime el color y lo saco con el mismo programa. Para generar el corte de 12 s con IA, di «genera el vídeo de la sesión 19» y lo lanzo.</p>
</section>

<section id="aprendizajes">
<h2>Aprendizajes</h2>
<ul>
<li><b>La partitura es lo que más vale del máster.</b> Con los tiempos guardados, tapar, recortar y subtitular se hace con un comando. Sin ellos, cada versión es trabajo a mano.</li>
<li><b>El corto pide quitar texto, no apretarlo.</b> En 2 s solo cabe una palabra que se lea. El vídeo pierde explicación y gana claridad.</li>
<li><b>Hay que montar sin texto quemado.</b> El esmerilado arregla el problema, pero lo correcto es guardar el máster limpio y los rótulos en capas aparte.</li>
<li><b>La sonoridad también forma parte de la versión.</b> El máster estaba a −18 LUFS y el corte a −21: en la red habrían sonado más bajos que el vídeo de al lado.</li>
<li><b>La tele es otra red.</b> En 16:9 el vertical ocupa un tercio del ancho, y los otros dos tercios tienen que decir algo que se lea a 3 m.</li>
</ul>
</section>

<section id="mejorar">
<h2>Qué mejorar</h2>
<ul>
<li>La voz sigue sin mezclar, porque el archivo de vidIQ no se puede descargar desde aquí. Los subtítulos van con los tiempos de la partitura. Cuando tengas la voz, se ajustan con su forma de onda.</li>
<li>En fondos claros (el humo espeso) todavía se ve el borde de la banda esmerilada. Para el corto de las sesiones 22 y 23: rótulos en capas aparte desde el principio, sin quemar nada en el máster.</li>
<li>El fondo de la versión 16:9 es el propio vertical desenfocado. Con la placa de Kling tendría un fondo de verdad.</li>
<li>Para la sesión 20 (acabado): interpolar el animatic de 12 a 24 imágenes por segundo, como quedó pendiente, y comparar las cuatro versiones antes y después.</li>
<li>Canva volvió a fallar al generar la miniatura, y van nueve sesiones. Las imágenes siguen saliendo del propio montaje.</li>
<li>Saldos: vidIQ 71 de 150 (hoy no gasté nada; se renueva el 14-01), Picsart 5 (se renueva el 30-12) y Orshot 100 sin usar.</li>
</ul>
</section>

<section id="estudio">
<h2>Estudio: lidera IA visual</h2>
<p>Creativo trajo tres maneras de sacar las versiones, Calidad las puntuó e IA visual produjo la ganadora con prompts-video, estudio-ia-visual, video-motion, neuro-social (una palabra clave por plano) y blindaje-web al leer las fuentes. De Serge Shima usé dramaturgy.md, universal-rules.md, retention.md, seedance-25.md y kling.md.</p>
<div class="scroll"><table class="stack"><thead><tr><th>Idea</th><th>Impacto</th><th>Claridad</th><th>Encaje</th><th>Coste</th><th>Media</th></tr></thead><tbody>{TMAT}</tbody></table></div>
<p>Regenerar cada versión con IA pierde en coste: los modelos que hacen 12 s seguidos son de pago. El reencuadre de Picsart pierde en claridad y en coste, porque mueve el encuadre pero no quita la frase quemada, y con 5 créditos no da para cuatro versiones.</p>
<p><b>Herramientas:</b> no hay conectores nuevos desde la sesión 18. Cardboard y HyperFrames tienen subtítulos automáticos y medidor de sonoridad, pero solo aceptan material subido desde el selector del chat, y en una ejecución programada no hay nadie para usarlo. Adobe arrancó, pero no tenía ningún vídeo mío en su nube. Busqué skills gratuitas de subtítulos con ffmpeg (hay varias en skills.sh y Smithery) y no verifiqué ninguna, así que no propongo ninguna. El programa de hoy ya hace lo mismo.</p>
<p class="nota">Fuentes: <a href="https://magichour.ai/blog/ai-video-model-release-tracker-2026">Magic Hour, rastreador de modelos (26-12-2026)</a> · <a href="https://www.opus.pro/blog/tiktok-caption-subtitle-best-practices">OpusClip, subtítulos en TikTok</a> · <a href="https://www.opus.pro/blog/instagram-reels-caption-subtitle-best-practices">OpusClip, Reels</a> · <a href="https://www.opus.pro/blog/youtube-shorts-caption-subtitle-best-practices">OpusClip, Shorts</a> (las tres actualizadas el 23-12-2026) · <a href="https://reap.video/blog/short-form-video-safe-zones">Reap, zonas seguras</a> · <a href="https://www.trymypost.com/blog/social-media-safe-zones-templates-2026">TryMyPost, zonas seguras</a> · <a href="https://github.com/smixs/visual-skills">visual-skills de Serge Shima (CC BY 4.0)</a>. Scripts: <code>respaldo/video-ia/media/s19_versiones.py</code> y <code>s19_pagina.py</code>.</p>
</section>
</main>
<script>
const V={VJS}, K={KJS};
const v=document.getElementById('v'), fi=document.getElementById('ficha'), kar=document.getElementById('kar');
const bs=[...document.querySelectorAll('.ver')];
function carga(i){{const x=V[i]; v.src=x.src; v.load(); bs.forEach((b,j)=>b.setAttribute('aria-pressed',j==i));
 fi.innerHTML='<h3>'+x.id+' · '+x.t+'</h3><p class="nota">'+x.m+' · '+x.d+'</p><p>'+x.x+'</p>'; cur=i;}}
let cur=0; bs.forEach((b,i)=>b.addEventListener('click',()=>carga(i))); carga(0);
v.addEventListener('timeupdate',()=>{{ if(cur!==0){{kar.textContent='El simulador sigue al V1';return;}}
 const t=v.currentTime, e=K.find(x=>t>=x.a&&t<x.b);
 if(!e){{kar.textContent='—';return;}} kar.innerHTML=e.w.map((w,j)=>'<span'+(j==e.k?' class="on"':'')+'>'+w.replace(/</g,'&lt;')+'</span>').join('');}});
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',async()=>{{
 try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.t).textContent); b.textContent='Copiado'; b.setAttribute('aria-pressed','true');}}
 catch(err){{b.textContent='Selecciona y copia';}} setTimeout(()=>{{b.textContent='Copiar';b.setAttribute('aria-pressed','false');}},1600);}}));
</script>
</body>
</html>"""
open(OUTF, 'w').write(H); print('ok', len(H) // 1024, 'KB')
