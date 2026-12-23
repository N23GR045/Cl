# Genera el HTML de la sesión 17 a partir de la plantilla, la partitura y los archivos renderizados.
import sys, os, json, base64, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s17_partitura import *
D = '/home/claude/s17'; MED = os.path.dirname(os.path.abspath(__file__))
def b64(p, mime): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
e = html.escape
NOMBRES = {'tablero':'1 · Tablero','calle':'2 · Calle','taller':'3 · Taller','taxi':'4 · Taxi','patrulla':'5 · Patrulla','hospital':'6 · Hospital',
           'alta':'7 · Ventanas','contra':'8 · Contraplano','llave':'9 · La llave','titulo':'10 · Título','final':'11 · Salida'}
SB = [
 ('Fijo, 40 mm, empuje lento. El gancho pide quietud: lo único que se mueve es la llave.', 'La llave del centro tiembla dos veces en su gancho. Las otras 17, quietas.', 'Dos tintineos metálicos, nada más.'),
 ('Grúa que sube despacio, 24 mm. Al subir se descubre cuánta ciudad hay.', 'Calle recta de noche, asfalto mojado, todas las ventanas apagadas.', 'Entra el bombo en cada tiempo y un acorde grave.'),
 ('Empuje lento, 30 mm, hacia la luz que aparece.', 'Una persiana sube y una luz naranja se derrama en el suelo mojado.', 'Traqueteo de persiana y golpe al tope.'),
 ('Tres cuartos frontal, 35 mm, casi fijo.', 'El taxi enciende la luz verde del techo y luego los faros.', 'Clic eléctrico y arranque grave.'),
 ('Contrapicado a ras de suelo, 28 mm, para ver el reflejo.', 'La barra de luces alterna azul y violeta, y los destellos pintan el asfalto.', 'Pitidos suaves a tempo. Sin sirena.'),
 ('Panorámica vertical, 35 mm, sube hacia la cruz.', 'La cruz verde parpadea dos veces y se queda encendida.', 'Zumbido de neón con cortes.'),
 ('Plano alto y abierto, 26 mm, que avanza.', 'Las farolas y las ventanas se encienden a corcheas.', 'Cada ventana es una nota del arpegio.'),
 ('Contraplano desde el fondo de la calle, 24 mm.', 'La ciudad se enciende a semicorcheas, el doble de rápido.', 'Arpegio más rápido y bombo más fuerte.'),
 ('Fijo, 40 mm, foco en el tablero.', 'Silencio. La llave sale del gancho y flota hacia el objetivo hasta llenar el plano.', 'Solo el aire de la sala y un roce metálico.'),
 ('Fijo con empuje mínimo.', 'Corte en seco. El tablero, a oscuras, con el gancho vacío y un brillo violeta desde abajo.', 'Golpe grave que cae justo en el corte.'),
 ('Se aleja y sube, 26 mm.', 'La calle entera encendida.', 'Acorde cálido que se queda.'),
]
filas = []
for (i0, i1, cam, fun), (cm, ac, so) in zip(PLANOS, SB):
    rot = ' / '.join(o[2].replace('\n', ' ') for o in ROTULOS if i0 <= o[0] < i1) or '—'
    filas.append(f'<tr><td data-l="Plano">{NOMBRES[cam]}</td><td data-l="Tiempo">{i0/FPS:.1f}–{i1/FPS:.1f} s</td><td data-l="Cámara">{e(cm)}</td><td data-l="Acción">{e(ac)}</td><td data-l="Sonido">{e(so)}</td><td data-l="Rótulo">{e(rot)}</td></tr>')

SEED_A = """Seedance 2.6 · reference-to-video · 9:16 · 720p · 10 s · audio on · pass 1 of 2

@Image1 to @Image7 are keyframes in this order, one per shot. Use them only for composition, camera position and where the light sits. Do not copy their flat untextured look: render real wet asphalt, plaster, brushed metal and glass. No people appear at any moment. No text, no subtitles, no logos, no readable signs.

Must survive every shot: a narrow wooden key board with 18 brass keys in 3 columns and 6 rows, each key carrying a small blank violet tag.

0 to 1.3 seconds: static 40mm close shot of the key board on a dark plaster wall. The middle key in the third row trembles twice on its hook, the other 17 hang still. Violet light grazes the board from the upper left. Two thin metallic ticks.
1.3 to 3.3 seconds: cut to a straight night street between dark apartment blocks. Wet asphalt mirrors a violet sky. Every window is dark and nothing moves. The camera cranes up slowly on 24mm. A low kick drum starts on every beat.
3.3 to 4.7 seconds: cut to a closed garage shutter on the right side of the street. The shutter rolls up with a metal rattle and warm orange light spills across the wet pavement. Slow push-in on 30mm.
4.7 to 6.0 seconds: cut to a parked white taxi seen from the front three-quarter. Its small green roof light switches on, then the headlights, and the engine turns over once, low.
6.0 to 7.3 seconds: cut to ground level beside a parked patrol car. The roof light bar alternates blue and violet six times per second and the flashes paint the wet asphalt. No siren, only soft electronic blips in time.
7.3 to 8.7 seconds: cut to a green cross sign on a dark facade. It flickers twice with an electric buzz and stays on. The camera tilts up on 35mm.
8.7 to 10 seconds: cut to a high wide shot moving forward over the street. Street lamps and windows light up one by one on every eighth note, each light a plucked note.

Priorities: 1) one light switching on per shot, on the beat; 2) the street stays readable, threat-free and empty of people; 3) transitions may freestyle; 4) last frame: the high wide street with about half its windows lit."""
SEED_B = """Seedance 2.6 · reference-to-video · 9:16 · 720p · 9 s · audio on · pass 2 of 2

@Video1 is pass 1: continue its look, lens language and violet night palette. @Image1 to @Image4 are keyframes for the four shots below, composition only. No people. No text, no subtitles, no logos.

0 to 1.3 seconds: reverse wide shot from the far end of the same street, 24mm. Windows light up twice as fast, on sixteenth notes, and the kick drum gets louder.
1.3 to 3.0 seconds: cut back to the key board, static 40mm. Total silence except a faint room tone. The middle key in the third row slides off its hook and floats slowly toward the lens until its brass ring fills the frame, background soft.
3.0 to 5.7 seconds: hard cut on one deep low boom. The board in near darkness, lit only by a violet glow from below. The empty hook is visible where the key was. Hold still.
5.7 to 9 seconds: cut to the street from behind and above, every window and lamp lit, camera pulling back and rising slowly. A warm sustained chord.

Priorities: 1) the silence from 1.3 to 3.0 s, with no music at all; 2) the boom lands exactly on the cut at 3.0 s; 3) frame space in the centre left clear for a title added in editing; 4) last frame: the whole street lit, wide and still."""
KLING = """Kling 4.5 Preview · text and image to video · 9:16 · 19 s · draft 480p first, then 1080p · native sound on

A vertical teaser in eleven shots for a new city roleplay server. Night, violet palette, wet streets, no people anywhere, no text on screen.
Reference image: the key board keyframe, for the board's layout only.

[Shot 1, 0–1.3 s] Static close shot of a wooden board with 18 brass keys in 3 columns and 6 rows, blank violet tags. The middle key of the third row trembles twice. Two metallic ticks.
[Shot 2, 1.3–3.3 s] Night street, dark apartment blocks, every window off, wet asphalt. Slow crane up. Low kick drum on every beat begins.
[Shot 3, 3.3–4.7 s] A garage shutter rolls up, warm orange light spills on the wet ground. Metal rattle.
[Shot 4, 4.7–6.0 s] A parked white taxi: green roof light on, then headlights, one low engine start.
[Shot 5, 6.0–7.3 s] Ground-level shot of a parked patrol car, roof lights alternating blue and violet, reflections on the asphalt. Soft blips, no siren.
[Shot 6, 7.3–8.7 s] A green cross sign flickers twice and stays on. Tilt up. Neon buzz.
[Shot 7, 8.7–10 s] High wide shot moving forward: lamps and windows light one per eighth note, each a plucked note.
[Shot 8, 10–11.3 s] Reverse from the far end, lights now on sixteenth notes.
[Shot 9, 11.3–13 s] Back to the board. Complete silence. The middle key leaves its hook and floats toward the lens until it fills the frame.
[Shot 10, 13–15.7 s] Hard cut on a deep boom: the board almost dark, violet glow from below, empty hook visible. Hold.
[Shot 11, 15.7–19 s] The whole street lit, seen from behind and above, camera pulling back. Warm sustained chord.

Keep the same street, the same violet sky and the same board in every shot. Leave the centre of the frame calm in shots 9 and 10 for a title added later."""
def bloque(nombre, i, txt): return f'<div class="ph"><h3>{nombre}</h3><button class="copy" data-t="pr{i}" aria-pressed="false">Copiar</button></div><pre id="pr{i}">{e(txt)}</pre>'
PROMPTS = bloque('Seedance 2.6 · tanda 1, las promesas', 1, SEED_A) + bloque('Seedance 2.6 · tanda 2, silencio y título', 2, SEED_B) + bloque('Kling 4.5 Preview · de una vez (solo con suscripción)', 3, KLING)

AUD = [
 ('Planos por pasada', '11 planos en 19 s en una sola pasada', 'Dos tandas: 7 planos en 10 s y 4 en 9 s, la segunda continúa la primera con @Video1'),
 ('Tres detalles por plano', 'Taxi y hospital sin sonido propio', 'Cada plano tiene presión del entorno, una acción física y un sonido ancla'),
 ('Personas', '«la ciudad cobra vida» dejaba al modelo meter gente', '«No people appear at any moment», escrito al principio'),
 ('Texto en pantalla', 'Título dentro del prompt', '«No text, no subtitles», y el título se pone en el montaje'),
 ('Etiquetas de las llaves', 'Sin decir nada, el modelo escribe números deformes', '«blank violet tags»'),
 ('Patrulla', '«police chase» empujaba a persecución y sirena', 'Coche aparcado, luces a tempo, «no siren»'),
 ('Silencio', 'Solo «quiet moment», que el modelo rellena con música', '«Total silence except a faint room tone», en primer lugar de prioridades'),
 ('Juego falso', 'Ningún aviso', 'Aviso en pantalla en el montaje: recreación en 3D'),
 ('Marca ajena', 'Mencionaba el juego original del servidor', 'Ninguna marca, mapa ni coche reconocible'),
]
AUDITORIA = ''.join(f'<tr><td data-l="Control">{e(a)}</td><td data-l="Primer borrador">{e(b)}</td><td data-l="Versión final">{e(c)}</td></tr>' for a, b, c in AUD)

CL = [('K01_gancho','1 · Tiembla una llave'),('K02_calle','2 · La ciudad, apagada'),('K03_taller','3 · Sube la persiana'),('K04_taxi','4 · Libre'),
      ('K05_patrulla','5 · Destellos'),('K06_hospital','6 · La cruz'),('K07_ventanas','7 · A corcheas'),('K08_contra','8 · Contraplano'),
      ('K09_llave','9 · Viene hacia ti'),('K10_titulo','10 · El gancho vacío'),('K11_final','11 · Todo encendido')]
CLAVES = ''.join(f'<figure><img loading="lazy" src="{b64(f"{D}/k/s17_{n}_web.jpg","image/jpeg")}" alt="{e(t)}"><figcaption>{e(t)}</figcaption></figure>' for n, t in CL)

PAR = json.dumps({'fps': FPS, 'total': TOTAL, 'silencio': SILENCIO,
                  'planos': [[a, b, NOMBRES[c], f] for a, b, c, f in PLANOS], 'golpes': GOLPES,
                  'rotulos': [[a, b, t] for a, b, t, _ in ROTULOS]}, ensure_ascii=False)
t = open(f'{D}/plantilla.html').read()
for k, val in {'@@VIDEO@@': b64(f'{D}/s17_dieciocho_llaves.mp4', 'video/mp4'), '@@VIDEO_SIN@@': b64(f'{D}/s17_sin_silencio.mp4', 'video/mp4'),
               '@@POSTER@@': b64(f'{D}/k/s17_K01_gancho_web.jpg', 'image/jpeg'), '@@POSTER_LLAVE@@': b64(f'{D}/k/s17_K09_llave_web.jpg', 'image/jpeg'),
               '@@STORYBOARD@@': ''.join(filas), '@@PROMPTS@@': PROMPTS, '@@AUDITORIA@@': AUDITORIA, '@@CLAVES@@': CLAVES, '@@PARTITURA@@': PAR}.items():
    t = t.replace(k, val)
open(sys.argv[1], 'w').write(t); print('ok', len(t)//1024, 'KB')
