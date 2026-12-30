# Genera el HTML de la sesión 20 (reescalado, interpolación y acabado de «Cuatro humos»).
# Uso: python3 s20_pagina.py CARPETA_TRABAJO SALIDA.html
# CARPETA_TRABAJO tiene placas/{doses,mezcla,mci,final}, antes/, despues/, s20_*.jpg y s20_cifras.json
import sys, os, base64, html, re, json, subprocess, io
from PIL import Image
D, OUTF = sys.argv[1:3]
AQUI = os.path.dirname(os.path.abspath(__file__))
e = html.escape
def b64(data, mime): return f'data:{mime};base64,' + base64.b64encode(data).decode()
def fich(p, mime): return b64(open(p, 'rb').read(), mime)
def jpg(im, q=84):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, optimize=True); return b64(b.getvalue(), 'image/jpeg')
def cuadro(video, t):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(o)).convert('RGB')

CSS = re.findall(r'<style>(.*?)</style>', open(f'{AQUI}/../2026-12-23_sesion-17.html').read(), re.S)[0]
CSS += """
.lab{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px}
#lienzo{display:block;width:100%;aspect-ratio:1;border-radius:12px;background:#000;image-rendering:auto}
.modos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:12px}
.modo,.vel{background:#0d0d0d;border:1px solid var(--line);border-radius:12px;color:var(--text);min-height:48px;padding:8px 12px;font:600 15px system-ui,sans-serif;cursor:pointer;text-align:left}
.modo small{display:block;font-weight:400;color:#9a9a9a;margin-top:2px}
.modo[aria-pressed=true],.vel[aria-pressed=true]{border-color:var(--acc);background:#1c1806}
.fila{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}.vel{min-width:64px;text-align:center}
.cont{font:600 14px ui-monospace,Menlo,monospace;color:var(--mute)}.cont b{color:var(--acc)}
.cadena{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:10px;margin:18px 0;padding:0;list-style:none}
.cadena li{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px;margin:0}
.cadena b{display:block;color:var(--acc);font-size:15px}.cadena span{font-size:14px;color:var(--mute)}
.barras{display:grid;gap:10px;margin:14px 0;max-width:640px}
.barra{display:grid;grid-template-columns:8em minmax(0,1fr) 4.5em;gap:10px;align-items:center;font-size:15px}
.barra i{display:block;height:14px;border-radius:7px;background:var(--acc)}.barra i.g{background:#4a4a4a}
.wipe{position:relative;max-width:560px;aspect-ratio:1;border-radius:12px;overflow:hidden;border:1px solid var(--line)}
.wipe img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;image-rendering:pixelated}
.wipe .top{clip-path:inset(0 0 0 var(--x,50%))}.wipe .raya{position:absolute;top:0;bottom:0;left:var(--x,50%);width:3px;background:var(--acc)}
input[type=range]{width:100%;max-width:560px;height:44px;accent-color:#FFC83D}
.hoja{width:100%;border-radius:12px;border:1px solid var(--line);margin:10px 0;display:block}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{border-bottom:1px solid var(--line);padding:9px 8px;text-align:left;vertical-align:top}th{color:var(--acc);font-weight:600}
pre{background:#0b0b0b;border:1px solid var(--line);border-radius:10px;padding:14px;font:13.5px/1.55 ui-monospace,Menlo,monospace;white-space:pre-wrap}
.copiar{background:#1c1806;border:1px solid var(--acc);color:var(--acc);border-radius:10px;min-height:44px;padding:8px 14px;font:600 14px system-ui;cursor:pointer}
@media(max-width:760px){.hero{grid-template-columns:minmax(0,1fr)}}
"""
# ---------- 1. Comparador de cadencia: 48 fotogramas (2 s) alrededor del salto del 321, cuatro modos en hojas ----------
CAJA = (90, 380, 630, 920); N0, N = 298, 48; L = 200
MODOS = [('doses', 'A doses', '12 imágenes distintas por segundo'), ('mezcla', 'Fundido', 'mezcla las dos vecinas: fantasma'),
         ('mci', 'Movimiento', 'inventa imágenes nuevas, también en el salto'), ('final', 'Protegido', 'movimiento, menos en los saltos secos')]
hojas = {}
for m, _, _ in MODOS:
    s = Image.new('RGB', (L * 8, L * 6))
    for k in range(N):
        im = Image.open(f'{D}/placas/{m}/a{N0 + k:03d}.jpg').crop(CAJA).resize((L, L), Image.LANCZOS)
        s.paste(im, ((k % 8) * L, (k // 8) * L))
    hojas[m] = jpg(s, 80)
MJS = json.dumps([{'id': m, 't': t, 'd': d, 'src': hojas[m]} for m, t, d in MODOS], ensure_ascii=False)
BOT = ''.join(f'<button class="modo" data-m="{k}" aria-pressed="{str(k == 3).lower()}">{e(t)}<small>{e(d)}</small></button>' for k, (m, t, d) in enumerate(MODOS))

# ---------- 2. Cortina antes/después del acabado (mismo instante, 200 %) ----------
t = 290 / 24; zona = (180, 640, 540, 1000)
za = cuadro(f'{D}/antes/V1_vertical_27s.mp4', t).crop(zona).resize((720, 720), Image.NEAREST)
zd = cuadro(f'{D}/despues/V1_vertical_27s.mp4', t).crop(zona).resize((720, 720), Image.NEAREST)
WA, WD = jpg(za, 90), jpg(zd, 90)
poster = cuadro(f'{D}/s20_antes_despues_camara_lenta.mp4', 3.0)
cif = json.load(open(f'{D}/s20_cifras.json')); V = cif['versiones']
def fila(v, nom):
    a, d = V[v]['antes'], V[v]['después']
    return (f'<tr><td class="name">{nom}</td><td>{a["distintos_por_seg"]:.1f} → <b>{d["distintos_por_seg"]:.1f}</b></td>'
            f'<td>{a["nitidez"]:.0f} → {d["nitidez"]:.0f}</td><td>{a["mb"]:.2f} → {d["mb"]:.2f} MB</td></tr>').replace('.', ',')
TABLA = ''.join(fila(v, n) for v, n in [('V1_vertical_27s', 'V1 · vertical 27 s'), ('V2_vertical_12s', 'V2 · vertical 12 s'),
                                        ('V3_horizontal_27s', 'V3 · horizontal 27 s'), ('V4_feed_4x5_27s', 'V4 · feed 4:5 27 s')])

VEO = """{
  "shot": "Macro close-up, 100mm lens, low angle just behind the chrome exhaust of a small unbranded hatchback, blank number plate, night",
  "subject": "Pale-blue exhaust smoke leaving the pipe in slow, regular breaths",
  "action": "Three puffs, one every two seconds; each rises, curls to the left and thins out. The third hangs in the lamp light at the end.",
  "camera": "Locked off on a tripod. No movement, no zoom.",
  "lighting": "One sodium street lamp from the top right, wet asphalt with small puddles reflecting it, cold blue night fill",
  "style": "Natural motion blur with a 180-degree shutter. Clean plate: no added film grain, no sharpening, no text, no logos.",
  "technical": {"fps": 24, "resolution": "1080p", "aspect_ratio": "9:16", "duration_seconds": 8},
  "audio": "SFX: low engine idle, a single water drip every second from the bumper. No background music, no subtitles."
}"""
KLING = """Macro close-up behind the chrome exhaust of a small unbranded hatchback at night, blank number plate. Pale-blue smoke leaves the pipe in three slow, regular puffs, one every two seconds; each one rises, curls to the left and thins out, and the last one hangs in the light. Wet asphalt with small puddles reflects a single sodium street lamp from the top right. The camera stays locked off for the whole shot. 100mm lens, shallow depth of field, natural motion blur. Clean image with no film grain, no sharpening and no on-screen text. 24 fps, 4K, 9:16, 10 seconds.
Stereo: low engine idle on the left, a water drip from the bumper on the right, no music.

Negative: jitter, flicker, frame blending, ghosting, oversharpened edges, film grain, noise, text, logo, watermark, camera shake."""

PLANOS = [
 ('P1 · gancho', '0–1,3 s', 'Macro del humo azul que ya sale', 'Fotogramas 1, 3 y 5 protegidos: los soplos saltan de golpe. Nitidez CAS completa: es el primer segundo y se mira en grande.'),
 ('P2 · Tuerca cae', '1,3–4 s', 'Tuerca cae junto al escape', 'Corte en el 31: lo detecta el propio ffmpeg (scd) y repite la imagen. Movimiento interpolado en la caída.'),
 ('P3 · blanco fino', '4–8,7 s', 'Vapor fino en frío', 'Deband fuerte: el humo fino sobre cielo liso es donde salen los escalones. Grano a 5 para tapar lo que quede.'),
 ('P4 · espeso', '8,7–13,3 s', 'Blanco espeso que no se va', 'Interpolación limpia. Bajo la banda esmerilada el grano sigue: lo hace la placa, no el rótulo.'),
 ('P5 · azul', '13,3–18 s', 'Cambia a humo azul', 'Fotograma 321 protegido: el humo pasa de espeso a azul de una imagen a la siguiente. El detector de cortes no lo ve porque el encuadre es el mismo.'),
 ('P6 · negro', '18–22,7 s', 'Humo negro denso', 'Limpieza suave (hqdn3d 2): si se sube, el humo negro se aplasta en una mancha y pierde volumen.'),
 ('P7 · silencio', '22,7–24 s', 'Pausa en penumbra', 'Casi inmóvil: la interpolación no aporta, pero tampoco estropea. El grano mantiene viva la imagen quieta.'),
 ('P8 · cierre', '24–27,3 s', 'Los cuatro colores y la imagen final', 'Fichas y título dibujados encima de la placa ya acabada, nítidos y sin grano.'),
]
PL = ''.join(f'<tr><td class="name">{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td>{e(d)}</td></tr>' for a, b, c, d in PLANOS)

ORDEN = [('1 · Limpiar', 'hqdn3d quita el ruido del render'), ('2 · Interpolar', 'de 12 a 24, protegiendo los saltos'), ('3 · Reescalar', 'lanczos ×2,67 o IA'),
         ('4 · Nitidez', 'CAS 0,45, sin halos'), ('5 · Deband', 'quita los escalones del humo'), ('6 · Grano', 'fino y vivo, sobre la placa'),
         ('7 · Rótulos', 'encima, a resolución final'), ('8 · Codificar', 'x264 veryfast, −14 LUFS')]
ORD = ''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in ORDEN)

FUENTES = [
 ('ComfyUI · SeedVR2 (tutorial oficial)', 'https://docs.comfy.org/tutorials/utility/seedvr2'),
 ('Google Cloud · Veo 3.1 Lite y reescalado de Veo en Vertex AI (3-4-2026)', 'https://cloud.google.com/blog/products/ai-machine-learning/veo-3-1-lite-and-a-new-veo-upscaling-capability-on-vertex-ai'),
 ('Topaz Labs · Starlight', 'https://www.topazlabs.com/starlight'),
 ('No Film School · reescalador gratuito en el navegador (24-3-2026)', 'https://nofilmschool.com/free-video-upscaler'),
 ('fal · 10 reescaladores de vídeo en 2026 (24-8-2026; lo escribe un vendedor)', 'https://fal.ai/learn/tools/video-to-video-upscalers'),
 ('AceVFI · revisión de la interpolación de fotogramas (arXiv 2506.01061)', 'https://arxiv.org/html/2506.01061v3'),
 ('Serge Shima · visual-skills (CC BY 4.0): universal-rules, veo y kling', 'https://github.com/smixs/visual-skills'),
]
FU = ''.join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in FUENTES)

H = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vídeo IA · Sesión 20 — Reescalado, interpolación y acabado</title>
<meta name="claude:search" content="Sesión de un curso de vídeo con IA sobre reescalado, interpolación de fotogramas y acabado. Un comparador anima el mismo instante a doses, con fundido, con interpolación por movimiento y protegido; hay una cortina antes y después, tablas con cifras y prompts para Veo y Kling. Fondo negro con acento amarillo.">
<style>{CSS}</style></head><body><main>
<header>
 <p class="meta">Laboratorio de Vídeo IA · sesión 20 de 24 · miércoles 30-12-2026</p>
 <h1>Reescalado, interpolación y acabado</h1>
 <p class="lead">El acabado se hace sobre la placa, antes de poner los rótulos. Y no se interpola un golpe seco: el paso intermedio de un salto se derrite. «Cuatro humos» pasa hoy de 12 a 24 imágenes por segundo, sale limpio y con grano fino, y sus cuatro versiones se rehacen con esa placa.</p>
 <div class="hero">
  <div class="lab">
   <canvas id="lienzo" width="600" height="600" aria-label="El mismo trozo de imagen, fotograma a fotograma, en el modo elegido"></canvas>
   <div class="fila"><span class="cont" id="cont"></span></div>
  </div>
  <div>
   <p>Son dos segundos alrededor del fotograma 321, donde el humo pasa de espeso a azul de una imagen a la siguiente. Elige un modo y bájale la velocidad. Fíjate en los ojos de Tuerca en el 321.</p>
   <div class="modos" id="modos">{BOT}</div>
   <div class="fila" id="vels"><button class="vel" data-v="1" aria-pressed="false">1×</button><button class="vel" data-v=".25" aria-pressed="true">¼×</button><button class="vel" data-v="0" aria-pressed="false">Paso a paso</button><button class="vel" data-v="-1" aria-pressed="false">Siguiente →</button><button class="vel" id="ir" aria-pressed="false">Ir al 321</button></div>
   <p class="now" id="now"></p>
  </div>
 </div>
</header>
<nav class="scroll" aria-label="Secciones"><a href="#idea">Idea</a><a href="#tecnica">Técnica</a><a href="#resultado">Resultado</a><a href="#nuevo">Lo nuevo</a><a href="#storyboard">Storyboard</a><a href="#prompts">Prompts</a><a href="#auditoria">Auditoría</a><a href="#fotogramas">Fotogramas</a><a href="#ejercicio">Ejercicio</a><a href="#aprendizajes">Aprendizajes</a><a href="#mejorar">Qué mejorar</a><a href="#estudio">Estudio</a></nav>

<section id="idea">
 <h2>El acabado se hace por debajo de las letras</h2>
 <p>El máster de la sesión 18 se renderizó a 270 × 480 y a doses: 12 imágenes distintas por segundo, cada una repetida dos veces. Después se subió a 720 × 1280 y se le pusieron los rótulos. Si hoy se interpolara ese máster, ffmpeg movería también las letras, y en cada frase nueva saldrían palabras partidas o dobles.</p>
 <p>Por eso hoy he vuelto a renderizar la placa limpia, sin un solo rótulo, con el mismo guion de Blender. Toda la cadena se aplica a esa placa. Los rótulos se dibujan al final, encima, y salen tan nítidos como antes. Es lo que pedía la sesión 19: interpolar el animatic de 12 a 24 imágenes y comparar las cuatro versiones antes y después.</p>
 <div class="cifras">
  <div><p class="big">332 → 651</p><p>imágenes distintas de 656 en la placa</p></div>
  <div><p class="big">5</p><p>saltos protegidos sin interpolar</p></div>
  <div><p class="big">0 €</p><p>ffmpeg y Blender en el entorno, sin créditos</p></div>
 </div>
</section>

<section id="tecnica">
 <h2>Ocho pasos, y el orden importa</h2>
 <ol class="cadena">{ORD}</ol>
 <div class="reglas">
  <div><h3>Primero limpiar</h3><p>El render de Cycles a 4 muestras deja un ruido que hierve. Si se reescala sin quitarlo, el ruido se hace más grande, y la interpolación lo confunde con movimiento. <code>hqdn3d=2:1.5:4:3</code> lo quita sin borrar los bordes.</p></div>
  <div><h3>Cuatro maneras de pasar a 24</h3><p><b>A doses</b> repite cada imagen: es honesto y da el ritmo entrecortado de la animación. <b>Fundido</b> mezcla las dos imágenes vecinas y deja un fantasma. <b>Movimiento</b> (<code>minterpolate mci</code>, o RIFE y GIMM-VFI si hay GPU) calcula hacia dónde va cada bloque y dibuja una imagen nueva.</p></div>
  <div><h3>Proteger los saltos</h3><p>La interpolación supone que todo se mueve de forma continua. Un corte, un cambio de pose a propósito o un humo que cambia de color de golpe no son movimiento. Ahí se inventa una papilla. El detector de cortes de ffmpeg (<code>scd=fdiff</code>) cazó el corte del 31, pero no el cambio de humo del 321, porque el encuadre era el mismo. La protección usa una lista sacada de la partitura y además mide la diferencia entre imágenes: por encima de 12, se repite la imagen anterior.</p></div>
  <div><h3>Reescalar no crea detalle</h3><p>Lanczos con nitidez CAS reparte mejor los píxeles que ya había, pero no inventa ninguno. La nitidez medida quedó igual (391 → 394 en V1). El detalle nuevo solo lo dan los reescaladores de IA, como SeedVR2, Starlight o el de Veo, o generar desde el principio a más resolución.</p></div>
  <div><h3>Grano al final de la placa</h3><p>El grano fino y cambiante (<code>noise=c0s=5:c0f=t+u</code>) une planos de origen distinto y tapa los escalones que el deband no quita. Tiene un precio: el archivo crece un 25–37 % y el contador de imágenes distintas ya no sirve, porque con grano todas son distintas. La cadencia se mide sobre la placa antes del grano.</p></div>
  <div><h3>Rótulos a resolución final</h3><p>Si un vídeo de 720 p rotulado se sube a 1080 p, las letras también se reescalan y pierden nitidez. Para entregar a 1080 × 1920 se monta directamente a ese tamaño, con la placa subida y los rótulos dibujados ya a 1080.</p></div>
 </div>
</section>

<section id="resultado">
 <h2>Antes y después, en las cuatro versiones</h2>
 <p>A la izquierda está el vídeo de la sesión 19 y a la derecha el de hoy, partidos por la mitad en el mismo instante y a media velocidad. Mira el humo y las patas de Tuerca: a la izquierda avanzan a saltos y a la derecha se deslizan.</p>
 <div class="ab" style="max-width:380px;grid-template-columns:minmax(0,1fr)"><video src="{fich(f'{D}/s20_antes_despues_camara_lenta.mp4', 'video/mp4')}" poster="{jpg(poster, 80)}" controls playsinline loop muted preload="metadata" aria-label="Pantalla partida: antes a 12 imágenes por segundo a la izquierda, después a 24 a la derecha, a media velocidad"></video></div>
 <h3>Cortina al 200 %, sin suavizar</h3>
 <div class="wipe" id="wipe"><img src="{WA}" alt="Antes: doses y lanczos"><img class="top" src="{WD}" alt="Después: limpieza, CAS, deband y grano"><div class="raya"></div></div>
 <input type="range" id="corte" min="0" max="100" value="50" aria-label="Mover la cortina entre antes y después">
 <p class="cont">← antes · después →</p>
 <h3>Cifras de las cuatro versiones</h3>
 <div class="scroll"><table><thead><tr><th>Versión</th><th>Imágenes distintas por segundo*</th><th>Nitidez (laplaciano)</th><th>Tamaño</th></tr></thead><tbody>{TABLA}</tbody></table></div>
 <p class="cont">* Con grano todas las imágenes son distintas, así que esta columna exagera. La medida fiable es la de la placa sin grano: 332 imágenes distintas de 656 a doses, 651 con movimiento. Las 5 que faltan son los saltos protegidos.</p>
 <div class="barras">
  <div class="barra"><span>A doses</span><i class="g" style="width:{332/656*100:.1f}%"></i><span>332</span></div>
  <div class="barra"><span>Protegido</span><i style="width:{651/656*100:.1f}%"></i><span>651</span></div>
 </div>
 <h3>V2 acabada: 12 s para TikTok, Reels y Shorts</h3>
 <div class="ab" style="max-width:340px;grid-template-columns:minmax(0,1fr)"><video src="{fich(f'{D}/despues/V2_vertical_12s.mp4', 'video/mp4')}" controls playsinline preload="metadata" aria-label="Versión de 12 segundos ya acabada"></video></div>
</section>

<section id="nuevo">
 <h2>Qué hay ahora para reescalar e interpolar</h2>
 <div class="scroll"><table><thead><tr><th>Herramienta</th><th>Qué hace</th><th>Coste y límites</th></tr></thead><tbody>
  <tr><td class="name">SeedVR2 (ByteDance)</td><td>Restaura y reescala vídeo con difusión en un solo paso. Viene en tamaños 3B y 7B, en FP16, FP8, INT8 y NVFP4, y ya está integrado en ComfyUI.</td><td>Gratis, con licencia Apache 2.0. Necesita GPU: el 3B en NVFP4 pesa 2 GB y el 7B en FP16 pesa 16,5 GB. En fal cuesta 0,001 $ por megapíxel.</td></tr>
  <tr><td class="name">Reescalado de Veo</td><td>Sube vídeos de Veo, de otros modelos o de cámara a 1080p y 4K.</td><td>En Vertex AI, en vista previa privada desde el 3-4-2026, con la pública anunciada. Google no da el precio en el anuncio.</td></tr>
  <tr><td class="name">Topaz Starlight</td><td>El primer modelo de difusión de Topaz para mejorar vídeo. Las versiones son Precise 2.6 y Wonder 3, y exporta en 4K desde marzo.</td><td>De pago. En fal, Precise 2.6 cuesta 1,20 $ cada 10 s hasta 1080p. Su web no explica los límites de la prueba.</td></tr>
  <tr><td class="name">free.upscaler.video</td><td>Reescalador de código abierto que funciona en el propio navegador.</td><td>Gratis, sin cuenta y sin marca de agua, según No Film School (24-3-2026). No lo he podido comprobar desde aquí: pruébalo en el móvil.</td></tr>
  <tr><td class="name">RIFE, GIMM-VFI, EMA-VFI</td><td>Interpolación por flujo con IA. Los problemas que siguen abiertos son las oclusiones, los movimientos grandes, los cambios de luz y el movimiento no lineal (AceVFI).</td><td>Gratis y abiertos, pero piden GPU. En este entorno solo hay CPU, así que hoy he usado <code>minterpolate</code>.</td></tr>
  <tr><td class="name">Generar ya en 4K</td><td>Kling 3.0 y Omni dan 4K nativo; Kling 3.0 Turbo se queda en 1080p (visual-skills, kling.md).</td><td>De pago. Hoy no he gastado nada: vidIQ 66 de 150, Orshot 100 de 100 y Picsart 5 créditos.</td></tr>
 </tbody></table></div>
</section>

<section id="storyboard">
 <h2>Plan de acabado plano a plano</h2>
 <div class="scroll"><table><thead><tr><th>Plano</th><th>Tiempo</th><th>Qué se ve</th><th>Qué se le hace</th></tr></thead><tbody>{PL}</tbody></table></div>
</section>

<section id="prompts">
 <h2>Dos prompts que ya piensan en el acabado</h2>
 <p>Los dos piden lo mismo: cámara quieta, movimiento regular, desenfoque de movimiento natural y una imagen limpia, sin grano ni nitidez añadidos. El grano se pone después, igual en todos los clips, para que no se note dónde empieza cada uno.</p>
 <h3>Veo 3.1 (JSON)</h3>
 <pre id="p1">{e(VEO)}</pre><button class="copiar" data-p="p1">Copiar el prompt de Veo</button>
 <h3>Kling 3.0 Omni (4K nativo)</h3>
 <pre id="p2">{e(KLING)}</pre><button class="copiar" data-p="p2">Copiar el prompt de Kling</button>
</section>

<section id="auditoria">
 <h2>Auditoría de los dos prompts</h2>
 <div class="scroll"><table><thead><tr><th>Punto</th><th>Veo 3.1</th><th>Kling 3.0 Omni</th></tr></thead><tbody>
  <tr><td class="name">Tres detalles</td><td>Asfalto mojado con charcos, soplos que se curvan a la izquierda y goteo cada segundo.</td><td>Los mismos tres, en prosa, con el más importante al principio.</td></tr>
  <tr><td class="name">Pensado para interpolar</td><td>Cámara fija, 24 fps nativos y obturador a 180°: el desenfoque de movimiento ayuda al flujo.</td><td>Igual. La lista de negativos quita «frame blending» y «ghosting», los dos fallos que luego no se pueden arreglar.</td></tr>
  <tr><td class="name">Riesgo</td><td>Veo a veces mete música aunque se pida que no. Hay que quitarla en el montaje y dejar solo el goteo.</td><td>El 4K gasta más créditos. Si no se puede, conviene generar a 1080p y reescalar con SeedVR2 antes que pagar el 4K.</td></tr>
  <tr><td class="name">Corregido</td><td>«Clean plate» era ambiguo, así que ahora dice «no added film grain, no sharpening».</td><td>He quitado «cinematic» (universal-rules: no se ve en la imagen) y he puesto el objetivo, 100 mm.</td></tr>
  <tr><td class="name">Nota</td><td>9 / 10</td><td>8,5 / 10</td></tr>
 </tbody></table></div>
</section>

<section id="fotogramas">
 <h2>Fotogramas revisados</h2>
 <p>Revisados uno a uno a tamaño real. En el 321, el fundido deja cuatro ojos y el movimiento derrite a Tuerca. Con la protección, la imagen se repite y el salto se ve seco, como se había animado.</p>
 <img class="hoja" src="{fich(f'{D}/s20_hoja_interpolacion.jpg', 'image/jpeg')}" alt="El fotograma 321 en cuatro modos: a doses, fundido con fantasma, movimiento derretido y protegido">
 <img class="hoja" src="{fich(f'{D}/s20_hoja_versiones.jpg', 'image/jpeg')}" alt="Las cuatro versiones antes y después con sus cifras">
 <p class="cont">Canva no ha podido generar el fotograma de referencia por décima sesión seguida: su respuesta llega sin el identificador del trabajo. Las imágenes de esta página salen del propio render.</p>
</section>

<section id="ejercicio">
 <h2>Ejercicio: encuentra tu fotograma derretido</h2>
 <ol>
  <li>Coge un clip tuyo a 12 imágenes por segundo, o la placa de «Cuatro humos» que está en el respaldo.</li>
  <li>Sácalo de las tres formas: a doses, con fundido y con movimiento. Los comandos están abajo.</li>
  <li>Mira las tres a ¼ de velocidad y apunta el número de cada fotograma donde algo se derrita o salga doble.</li>
  <li>Compara tu lista con los saltos de tu guion. Todo lo que coincida va a la lista de protección.</li>
  <li>Entrega a 1080 × 1920 con los rótulos dibujados a ese tamaño, sin reescalar un vídeo que ya lleva letras.</li>
 </ol>
 <pre id="p3">ffmpeg -framerate 12 -i p%04d.jpg -vf "fps=24" a_doses.mp4
ffmpeg -framerate 12 -i p%04d.jpg -vf "minterpolate=fps=24:mi_mode=blend" fundido.mp4
ffmpeg -framerate 12 -i p%04d.jpg -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff,hqdn3d=2:1.5:4:3,scale=1080:1920:flags=lanczos,cas=0.45,deband,noise=c0s=5:c0f=t+u" -c:v libx264 -preset veryfast -crf 20 movimiento.mp4</pre><button class="copiar" data-p="p3">Copiar los comandos</button>
</section>

<section id="aprendizajes">
 <h2>Aprendizajes</h2>
 <ul>
  <li><b>Primero limpiar, después interpolar, reescalar, dar nitidez, quitar escalones y poner grano. Los rótulos van al final.</b> Si se cambia el orden, se agrandan los defectos o se mueven las letras.</li>
  <li><b>Un salto seco no se interpola.</b> El detector de cortes de ffmpeg no ve un cambio de color o de pose dentro del mismo encuadre. La lista de saltos sale de la partitura.</li>
  <li><b>El fundido no vale para entregar.</b> Es más barato que el movimiento, pero cualquiera ve el fantasma a velocidad normal.</li>
  <li><b>Reescalar sin IA solo ordena los píxeles que ya hay.</b> Si hace falta detalle, hay que generar a más resolución o usar un modelo de difusión.</li>
  <li><b>La cadencia se mide sin grano.</b> Con grano todas las imágenes son distintas y el contador se engaña.</li>
  <li><b>El grano engorda el archivo un 25–37 %.</b> Hay que tenerlo en cuenta en las redes que vuelven a comprimir el vídeo.</li>
 </ul>
</section>

<section id="mejorar">
 <h2>Qué mejorar</h2>
 <ul>
  <li>Montar directamente a 1080 × 1920, con los rótulos a ese tamaño. Hoy el máster sigue a 720 p porque el guion de montaje tiene los tamaños de letra fijos. Queda para el corto de las sesiones 22 y 23.</li>
  <li>Probar SeedVR2 3B o RIFE en un sitio con GPU. Desde el móvil se puede probar gratis free.upscaler.video con la V2 y comparar con la cortina de arriba.</li>
  <li>Bajar el peso del grano con <code>-tune grain</code> o CRF 19 y medir cómo queda después de que TikTok vuelva a comprimirlo.</li>
  <li>La sesión 21 (fallos típicos) empieza con el fotograma 321 derretido como primer caso.</li>
  <li>Sigue pendiente la voz de vidIQ en la mezcla. Canva lleva diez sesiones sin generar el fotograma.</li>
 </ul>
</section>

<section id="estudio">
 <h2>Estudio: lidera IA visual</h2>
 <p>Creativo propuso tres vías para cumplir lo que pedía la sesión 19. Calidad las puntuó e IA visual produjo la ganadora con prompts-video, Blender por bpy 5.3 (placa limpia: 328 imágenes en unos 12 minutos de CPU) y ffmpeg. De Serge Shima usé universal-rules.md, veo.md y kling.md, y apliqué la comprobación de los tres detalles a los dos prompts.</p>
 <div class="scroll"><table><thead><tr><th>Idea</th><th>Impacto</th><th>Claridad</th><th>Encaje</th><th>Coste</th><th>Media</th></tr></thead><tbody>
  <tr><td class="name">Placa limpia + cadena ffmpeg con saltos protegidos</td><td>9</td><td>9</td><td>10</td><td>10</td><td><b>9,5</b></td></tr>
  <tr><td class="name">Volver a renderizar a 24 imágenes nativas</td><td>9</td><td>8</td><td>8</td><td>5</td><td>7,5</td></tr>
  <tr><td class="name">Reescalar con IA en la nube (SeedVR2 en fal)</td><td>8</td><td>7</td><td>7</td><td>2</td><td>6,0</td></tr>
 </tbody></table></div>
 <p>Renderizar a 24 imágenes nativas sería lo más limpio, pero cuesta el doble de CPU y no enseña a interpolar. La nube pierde porque es de pago. Herramientas: no hay conectores nuevos de vídeo desde la sesión 19. Esta semana no propongo ninguna skill nueva: la única candidata de acabado con ffmpeg que he encontrado (claude-video-enhance, en skills.sh) está sin verificar.</p>
 <h3>Fuentes</h3><ul>{FU}</ul>
</section>
</main>
<script>
{{
const M={MJS}, N={N}, N0={N0}, L={L};
const cv=document.getElementById('lienzo'), cx=cv.getContext('2d'), now=document.getElementById('now'), cont=document.getElementById('cont');
const imgs=M.map(m=>{{const i=new Image();i.src=m.src;return i}});
let modo=3, vel=.25, f=0, t0=performance.now(), acc=0;
function pinta(){{
  const i=imgs[modo]; if(!i.complete) return;
  cx.drawImage(i,(f%8)*L,Math.floor(f/8)*L,L,L,0,0,cv.width,cv.height);
  const n=N0+f, inv=n%2===1;
  cont.innerHTML='fotograma <b>'+n+'</b>'+(inv?' · inventado':' · renderizado')+(n===321?' · salto del humo':'');
}}
function texto(){{now.innerHTML='<b>'+M[modo].t+'</b>: '+M[modo].d+'.'}}
function bucle(ts){{
  if(vel>0 && !matchMedia('(prefers-reduced-motion: reduce)').matches){{acc+=(ts-t0)*vel; while(acc>=1000/24){{acc-=1000/24; f=(f+1)%N}}}}
  t0=ts; pinta(); requestAnimationFrame(bucle);
}}
document.getElementById('modos').addEventListener('click',ev=>{{const b=ev.target.closest('.modo');if(!b)return;modo=+b.dataset.m;
  document.querySelectorAll('.modo').forEach(x=>x.setAttribute('aria-pressed',x===b));texto();pinta()}});
document.getElementById('vels').addEventListener('click',ev=>{{const b=ev.target.closest('.vel');if(!b)return;if(b.id==='ir'){{vel=0;f=321-N0;document.querySelectorAll('.vel').forEach(x=>x.setAttribute('aria-pressed',x.dataset.v==='0'));pinta();return}}const v=+b.dataset.v;
  if(v<0){{vel=0;f=(f+1)%N}}else vel=v;
  document.querySelectorAll('.vel').forEach(x=>x.setAttribute('aria-pressed',x===b&&v>=0||(v<0&&x.dataset.v==='0')));pinta()}});
cv.addEventListener('click',()=>{{vel=0;f=(f+1)%N;pinta()}});
const w=document.getElementById('wipe'), r=document.getElementById('corte');
r.addEventListener('input',()=>w.style.setProperty('--x',r.value+'%'));
document.querySelectorAll('.copiar').forEach(b=>b.addEventListener('click',async()=>{{
  try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.p).textContent);b.textContent='Copiado'}}catch(e){{b.textContent='Selecciona y copia a mano'}}}}));
imgs[3].onload=pinta; f=321-N0; texto(); requestAnimationFrame(bucle);
}}
</script></body></html>"""
open(OUTF, 'w').write(H)
print('ok', OUTF, round(len(H) / 1e6, 2), 'MB')
