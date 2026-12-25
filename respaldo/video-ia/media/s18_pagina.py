# Genera el HTML de la sesión 18 («Cuatro humos») a partir de la partitura y de los archivos renderizados.
# Uso: python3 s18_pagina.py CARPETA_TRABAJO SALIDA.html
import sys, os, json, base64, html, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s18_partitura import *
D, OUTF = sys.argv[1:3]
def b64(p, mime): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
e = html.escape
CSS = re.findall(r'<style>(.*?)</style>', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '2026-12-23_sesion-17.html')).read(), re.S)[0]
CSS += """
.casos{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:6px}
.caso{background:#0d0d0d;border:1px solid var(--line);border-radius:12px;color:var(--text);min-height:64px;padding:10px;font:600 15px system-ui,sans-serif;cursor:pointer;display:flex;align-items:center;gap:10px;text-align:left}
.caso i{flex:none;width:22px;height:22px;border-radius:50%;border:3px solid}
.caso[aria-pressed=true]{border-color:var(--acc);background:#1c1806}
.ficha{margin-top:14px;min-height:12em}.ficha h3{margin:0 0 4px}.ficha .pill{display:inline-block;border-radius:99px;padding:3px 12px;color:#111;font-weight:700;font-size:14px;margin:4px 0 8px}
.barra{display:flex;height:34px;border-radius:8px;overflow:hidden;margin-top:16px;border:1px solid var(--line)}
.barra div{display:flex;align-items:center;justify-content:center;font-size:12px;color:#111;font-weight:700;white-space:nowrap;overflow:hidden}
@media(max-width:760px){.casos{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""

CASOS = [
 ('fino', 'Blanco y fino, al arrancar en frío', '#ECEFF4', VERDE, 'Normal si se va en minutos',
  'Es condensación: agua que se evapora al calentarse el escape. «Debería desaparecer cuando el motor coge temperatura» (Auto Express). Si sigue con el motor caliente, ya no es solo agua (SlashGear).',
  'Nada. Fíjate en si desaparece en unos minutos.', 102),
 ('espeso', 'Blanco, espeso y que no se va', '#E6E6E6', ROJO, 'Al taller ya',
  'Puede ser refrigerante que se quema en la cámara: junta de culata, culata o bloque. Edmunds pide «llamar al mecánico cuanto antes» y no conducir más de lo necesario, porque el motor puede sobrecalentarse.',
  'Mira el nivel de refrigerante en frío y si el aceite de la varilla está lechoso. Si sale humo o vapor del capó, para en un sitio seguro y apaga (Auto Express).', 214),
 ('azul', 'Azul o gris azulado', '#7694D6', AMBAR, 'Que lo revisen pronto',
  'Está quemando aceite. Lo más común son segmentos gastados y después retenes de válvula; en motores turbo, también el turbo (SlashGear, Auto Express). Un cambio de aceite pasado de nivel puede dar humo azul pasajero.',
  'Vigila el nivel de aceite y pide una diagnosis.', 326),
 ('negro', 'Negro', '#0E0E0E', AMBAR, 'Empieza por el filtro de aire',
  'Mezcla rica: entra más combustible del que se quema. Auto Express manda mirar primero el filtro de aire y luego inyectores y regulador de presión; Edmunds apunta a un sensor. En diésel puede ser hollín o el filtro de partículas limpiándose.',
  'Revisa el filtro de aire. Inyectores y sensores, en el taller.', 438),
]
CORTO = ['Blanco fino', 'Blanco espeso', 'Azul', 'Negro']
CASOS_JS = json.dumps([{'id': i, 't': t, 'c': c, 'v': '#%02x%02x%02x' % v, 'p': p, 'que': q, 'haz': h, 'f': f} for i, t, c, v, p, q, h, f in CASOS], ensure_ascii=False)
BOTONES = ''.join(f'<button class="caso" data-i="{k}" aria-pressed="{str(k==0).lower()}"><i style="background:{c};border-color:#{v[0]:02x}{v[1]:02x}{v[2]:02x}"></i>{e(CORTO[k])}</button>' for k, (i, t, c, v, p, q, h, f) in enumerate(CASOS))

NOMBRES = ['1 · Gancho', '2 · Llega Tuerca', '3 · Blanco fino', '4 · Blanco espeso', '5 · Azul', '6 · Negro', '7 · Silencio', '8 · Cierre']
COLB = ['#7694D6', '#FFC83D', '#ECEFF4', '#E6E6E6', '#7694D6', '#555', '#222', '#FFC83D']
BARRA = ''.join(f'<div style="flex:{b-a};background:{c}" title="{e(n)}">{n.split(" · ")[0]}</div>' for (_, a, b), n, c in zip(PLANOS, NOMBRES, COLB))
SB = [
 ('Macro 50 mm a la boca del escape, fija. El humo ya sale en el fotograma 0.', 'Humo azul que se enrosca y cruza el cuadro hacia la derecha.', 'El ralentí suena desde el fotograma 0 y entra el primer soplo.', '—'),
 ('Corte a plano medio bajo, 30 mm, tres cuartos trasero. Fija: la cámara espera a Tuerca.', 'Tuerca cae del cielo junto al escape, se aplasta, rebota, se tambalea y mira a cámara.', 'Golpe metálico 1 fotograma después de tocar el suelo y otro más flojo en el rebote.', 'El color del humo te dice qué le pasa.'),
 ('El mismo encuadre que el 2, fijo. Plano intercambiable por un clip real de 4 s.', 'Humo blanco fino que se deshace enseguida. Tuerca lo mira, tranquilo.', 'Soplos agudos y cortos. Campanita verde al salir la pastilla.', 'Blanco y fino al arrancar en frío: es agua. Normal.'),
 ('Mismo encuadre con empuje lento hacia el humo. La cámara se acerca porque crece la preocupación.', 'Una nube espesa que no se va y envuelve a Tuerca, que cierra los ojos y tose tres veces.', 'Soplos graves y largos, tres toses, campanita roja doble.', 'Blanco y espeso, y no se va: puede ser refrigerante.'),
 ('Mismo encuadre, fijo.', 'Humo azul constante. Tuerca gira un poco hacia el escape.', 'Soplos medios, campanita ámbar doble.', 'Azul: está quemando aceite. Que lo revisen pronto.'),
 ('Mismo encuadre, fijo.', 'Humo negro a borbotones. Tuerca parpadea dos veces.', 'Soplos ásperos y graves, campanita ámbar doble.', 'Negro: sobra gasolina o falta aire. Mira el filtro.'),
 ('Mismo encuadre, fondo oscurecido.', 'Aparecen en fila las cuatro fichas de color con su veredicto. Tuerca mira a cámara.', 'Silencio total durante 1,3 s. Se va hasta el motor.', '—'),
 ('Se aleja despacio y sube.', 'Las cuatro fichas siguen; Tuerca parpadea. Es la imagen para guardar.', 'Golpe grave 2 fotogramas después del corte y un acorde cálido.', 'Guárdalo para la próxima mañana fría.'),
]
def rot(a, b): return ' / '.join(f'{g}' + (f' · {p}' if p else '') for i0, i1, g, p, c in ROTULOS if a <= i0 < b) or '—'
FILAS = ''.join(f'<tr><td data-l="Plano">{n}</td><td data-l="Tiempo">{a/FPS:.2f}–{b/FPS:.2f} s</td><td data-l="Cámara">{e(cm)}</td><td data-l="Acción">{e(ac)}</td><td data-l="Sonido">{e(so)}</td><td data-l="Voz">{e(vz)}</td><td data-l="Rótulo">{e(rot(a,b))}</td></tr>'
                for (_, a, b), n, (cm, ac, so, vz) in zip(PLANOS, NOMBRES, SB))

ANCLA = """TUERCA (same in every clip): a small glossy zinc-yellow (#FFC83D) hexagonal steel nut, about the size of a small cat next to a car wheel, a flat hexagonal front face with a dark threaded hole in the middle and two large round white eyes with black pupils above it, no mouth, no arms, a red workshop rag tied on its right side, two short dark steel legs with washer feet.
PLACE (same in every clip): the rear of a generic blue-grey compact car with no badges and a blank light-grey number plate, a chrome tailpipe at the left under the bumper, a quiet street at cold blue dawn, dark asphalt, a warm street lamp on the right."""

VEO_P4 = json.dumps({
  "model": "Veo 3.1 Lite (Google Flow), image to video, 9:16, 6 s",
  "start_frame": "s18_K04_espeso.jpg (Blender keyframe: composition, camera and light only)",
  "priority": ["no text or letters anywhere", "the smoke stays thick and white for the whole clip", "Tuerca keeps its exact design"],
  "shot": "Low static medium shot, 30mm, three-quarter rear view at bumper height. Slow push-in toward the smoke starting at 0.5 s, ending still.",
  "subject": ANCLA,
  "action": "Thick white smoke pours out of the tailpipe without thinning and piles up beside the car, rolling over Tuerca. Tuerca squeezes both eyes shut and gives three small coughing hops, at 1.2 s, 2.3 s and 3.5 s, then opens one eye toward the camera.",
  "environment": "Cold blue dawn light from behind the car, warm fill from the street lamp on the right that makes the smoke glow at its edges; the smoke throws a soft shadow on the asphalt.",
  "audio": {"ambience": "steady low four-cylinder idle", "sfx": "long low whooshes of exhaust, three tiny metallic coughs synced to the hops", "music": "none"},
  "negative": "no people, no text, no subtitles, no logos, no fire, no flames, no background music",
  "style": "clean stylised 3D animation, soft film grain, gentle contrast"
}, ensure_ascii=False, indent=2)
VEO_P5 = json.dumps({
  "model": "Veo 3.1 Lite (Google Flow), image to video, 9:16, 6 s",
  "start_frame": "s18_K05_azul.jpg",
  "priority": ["no text or letters anywhere", "same framing as the previous clip, camera locked", "smoke is clearly blue-grey, not white"],
  "shot": "Locked-off low medium shot, 30mm, the same framing as the other smoke clips.",
  "subject": ANCLA,
  "action": "A steady stream of thin blue-grey smoke drifts from the tailpipe up and to the right. Tuerca turns a quarter toward the tailpipe at 0.3 s, watches it, then looks back at the camera at 4.8 s.",
  "environment": "Cold blue dawn backlight; the warm lamp on the right picks out the blue tint of the smoke.",
  "audio": {"ambience": "the same idle as before, unchanged", "sfx": "medium soft exhaust puffs every half second", "music": "none"},
  "negative": "no people, no text, no subtitles, no logos, no fire, no background music",
  "style": "clean stylised 3D animation, soft film grain"
}, ensure_ascii=False, indent=2)
KLING = f"""Kling 4.0 · multi-shot · 9:16 · 1080p · 20 s · audio on
Elements: @Tuerca = the four-view turnaround of the nut mascot (front, three-quarter, side, back). @Coche = keyframe s18_K03_fino.jpg for the car rear and the street.

{ANCLA}

No people appear at any moment. No text, no subtitles, no letters, no logos. Same camera position, lens and light in shots 2 to 5: only the colour of the smoke changes.

Shot 1, 0–1.5 s: static macro, 50mm, on the chrome tailpipe tip. Blue-grey smoke is already curling out and across the frame at the first frame. Low idle and one soft exhaust puff.
Shot 2, 1.5–4.5 s: low static medium shot, 30mm, three-quarter rear. @Tuerca drops into frame from above, lands beside the tailpipe, squashes, bounces once, wobbles and settles facing the camera. One bright metallic clink just after it lands.
Shot 3, 4.5–9 s: same framing. Thin white vapour puffs out and vanishes within a second each time. @Tuerca watches calmly and blinks once. Short high hisses.
Shot 4, 9–13.5 s: same framing, slow push-in. Thick white smoke keeps pouring and engulfs @Tuerca, who shuts both eyes and coughs with three small hops. Long low whooshes.
Shot 5, 13.5–17.5 s: same framing, locked. Steady blue-grey smoke. @Tuerca turns a quarter toward the tailpipe. Medium puffs.
Shot 6, 17.5–20 s: same framing, locked. Black sooty smoke in short bursts. @Tuerca blinks twice. Rough low puffs.

Stereo: the tailpipe and its puffs always on the left, Tuerca slightly right. No background music, no narration."""
def bloque(nombre, i, txt): return f'<div class="ph"><h3>{nombre}</h3><button class="copy" data-t="pr{i}" aria-pressed="false">Copiar</button></div><pre id="pr{i}">{e(txt)}</pre>'
PROMPTS = bloque('Veo 3.1 Lite · clip del plano 4, blanco espeso', 1, VEO_P4) + bloque('Veo 3.1 Lite · clip del plano 5, azul', 2, VEO_P5) + bloque('Kling 4.0 · los seis planos de una pasada', 3, KLING)

AUD = [
 ('Comparación', 'Cada color con su propio encuadre y su propia luz', 'El mismo encuadre, la misma luz y la misma duración en los cuatro: solo cambia el humo'),
 ('Personaje', '«a cute nut mascot»: el modelo inventa una tuerca distinta en cada clip', 'Bloque TUERCA literal en cada clip y la hoja de giro como elemento en Kling'),
 ('Boca', 'Sin decir nada, Veo le pone boca y la mueve con la voz', '«no mouth», y la voz es narración en off que no se pide al modelo'),
 ('Humo negro', '«black smoke» a secas se confunde con el fondo de noche', 'Amanecer azul, carrocería gris azulada y luz cálida de lado que recorta el humo'),
 ('Fuego', 'El humo espeso tendía a llamas', '«no fire, no flames» en el negativo'),
 ('Rótulos', 'Veredicto y color pedidos dentro del prompt', '«no text, no letters»; pastillas y subtítulos en el montaje, dentro de la zona segura'),
 ('Sonido', 'Cada clip con su propio ralentí, distinto', '«the same idle as before, unchanged» y la cama del montaje por debajo de todos'),
 ('Datos', 'Primer guion: «el humo azul es la junta de culata»', 'Cada veredicto sale de tres fuentes que coinciden. Auto Express se contradice en su entradilla, y se tomó su texto principal'),
]
AUDITORIA = ''.join(f'<tr><td data-l="Control">{e(a)}</td><td data-l="Primer borrador">{e(b)}</td><td data-l="Versión final">{e(c)}</td></tr>' for a, b, c in AUD)

CL = [('K01_gancho', '1 · El humo ya sale'), ('K02_cae', '2 · Tuerca se aplasta'), ('K03_fino', '3 · Blanco fino'), ('K04_espeso', '4 · Blanco espeso'),
      ('K05_azul', '5 · Azul'), ('K06_negro', '6 · Negro'), ('K07_pausa', '7 · La pausa'), ('K08_cierre', '8 · Cierre')]
CLAVES = ''.join(f'<figure><img loading="lazy" src="{b64(f"{D}/web/s18_{n}.jpg", "image/jpeg")}" alt="{e(t)}"><figcaption>{e(t)}</figcaption></figure>' for n, t in CL if os.path.exists(f'{D}/web/s18_{n}.jpg'))

OUTL = [
 ('Qué significa el color del humo de tu escape (negro, azul, blanco, gris)', 'ubVz_aHhj7c', '0:12', '83 veces', 'Los cuatro colores en 12 s. Una sola promesa, ritmo de lista'),
 ('Que indica el humo del auto', 'bn-UuBgjeS4', '0:31', '9,5 veces', 'Publicado hace 5 días y ya supera las 100.000 vistas'),
 ('¿Tu carro suelta humo azul y no sabes si es grave?', 'Hkn6MbnDGic', '0:23', '9,6 veces', 'La pregunta exacta del espectador como título'),
 ('¿HUMO AZUL solo al ARRANCAR en frío? Sellos', 'UE9rlVWYzBg', '0:11', '7,4 veces', 'Un solo caso muy concreto en 11 s'),
]
OUTLIERS = ''.join(f'<tr><td data-l="Short"><a href="https://www.youtube.com/shorts/{v}">«{e(t)}»</a></td><td data-l="Duración">{d}</td><td data-l="Rendimiento">{r} su media</td><td data-l="Qué funciona">{e(q)}</td></tr>' for t, v, d, r, q in OUTL)

VO_URL = 'https://assets.vidiq.com/voiceovers/1e516019-47b4-4137-86e7-d9c4091dff52/835fe775-1fd3-4173-99c9-ae960a4b3690.mp3'
PAR = json.dumps({'fps': FPS, 'planos': [[a, b, n] for (_, a, b), n in zip(PLANOS, NOMBRES)]}, ensure_ascii=False)
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 's18_plantilla.html')).read()
for k, val in {'@@CSS@@': CSS, '@@VIDEO@@': b64(f'{D}/s18_cuatro_humos.mp4', 'video/mp4'), '@@POSTER@@': b64(f'{D}/web/s18_K04_espeso.jpg', 'image/jpeg'),
               '@@BOTONES@@': BOTONES, '@@CASOS@@': CASOS_JS, '@@BARRA@@': BARRA, '@@STORYBOARD@@': FILAS, '@@PROMPTS@@': PROMPTS,
               '@@AUDITORIA@@': AUDITORIA, '@@CLAVES@@': CLAVES, '@@OUTLIERS@@': OUTLIERS, '@@VO@@': VO_URL, '@@PARTITURA@@': PAR}.items():
    t = t.replace(k, val)
open(OUTF, 'w').write(t); print('ok', len(t) // 1024, 'KB')
