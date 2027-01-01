# Genera el HTML de la sesión 21 (auditoría y arreglo de fallos típicos).
# Uso: python3 s21_pagina.py CARPETA_TRABAJO SALIDA.html
# CARPETA_TRABAJO: banco/{limpio,sucio,arreglado_frames,verdad.json,psnr.json}, a_*.json, s21_*.jpg/mp4, canva_k1.jpg
import sys, os, base64, html, re, json, io, subprocess
from PIL import Image
D, OUTF = sys.argv[1:3]
AQUI = os.path.dirname(os.path.abspath(__file__))
e = html.escape
def b64(data, mime): return f'data:{mime};base64,' + base64.b64encode(data).decode()
def fich(p, mime): return b64(open(p, 'rb').read(), mime)
def jpg(im, q=80):
    b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, optimize=True); return b64(b.getvalue(), 'image/jpeg')
J = lambda n: json.load(open(f'{D}/{n}'))
A_SUC, A_ARR, A_MAS, A_V2 = J('a_sucio.json'), J('a_arreglado.json'), J('a_master.json'), J('a_v2.json')
PS = J('banco/psnr.json'); VER = J('banco/verdad.json')

CSS = re.findall(r'<style>(.*?)</style>', open(f'{AQUI}/../2026-12-23_sesion-17.html').read(), re.S)[0]
CSS += """
.lab{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px}
#linea{display:block;width:100%;height:auto;aspect-ratio:1200/520;border-radius:12px;background:#070707;cursor:crosshair;touch-action:manipulation}
.fila{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}
.modo,.chip{background:#0d0d0d;border:1px solid var(--line);border-radius:12px;color:var(--text);min-height:44px;padding:8px 12px;font:600 14px system-ui,sans-serif;cursor:pointer}
.modo[aria-pressed=true],.chip[aria-pressed=true]{border-color:var(--acc);background:#1c1806}
.chip i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:0}
.tira{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin-top:10px}
.tira figure{margin:0}.tira img{width:100%;border-radius:6px;border:1px solid var(--line);display:block}
.tira img.on{border-color:var(--acc);outline:2px solid var(--acc)}
.tira figcaption{font:12px ui-monospace,Menlo,monospace;color:var(--mute);text-align:center;margin-top:2px}
.cont{font:600 14px ui-monospace,Menlo,monospace;color:var(--mute)}.cont b{color:var(--acc)}
.hoja{width:100%;border-radius:12px;border:1px solid var(--line);margin:10px 0;display:block}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{border-bottom:1px solid var(--line);padding:9px 8px;text-align:left;vertical-align:top}th{color:var(--acc);font-weight:600}
pre{background:#0b0b0b;border:1px solid var(--line);border-radius:10px;padding:14px;font:13.5px/1.55 ui-monospace,Menlo,monospace;white-space:pre-wrap}
.copiar{background:#1c1806;border:1px solid var(--acc);color:var(--acc);border-radius:10px;min-height:44px;padding:8px 14px;font:600 14px system-ui;cursor:pointer}
.ok{color:#7ddc8a}.no{color:#ff7a7a}.duda{color:var(--acc)}
.dos video{max-width:380px;width:100%;border-radius:12px;border:1px solid var(--line)}.dos{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:14px;align-items:start}
.hero{grid-template-columns:minmax(0,1fr)!important}.hero .lab{max-width:900px}
"""
COL = {'parpadeo': '#FFC83D', 'congelado': '#5fb4ff', 'salto': '#5fb4ff', 'inventado': '#ff7ad9', 'color': '#ff8a3d',
       'negro': '#ffffff', 'corte': '#3a3a3a'}

# ---------- 1. Línea de tiempo del auditor: sucio y arreglado, con miniaturas de cada fallo ----------
CASOS = [('parpadeo', 203), ('congelado', 254), ('color', 400), ('negro', 480), ('inventado', 544)]
def mini(d, i): return jpg(Image.open(f'{D}/banco/{d}/f{i:04d}.jpg').resize((108, 192), Image.LANCZOS), 72)
TH = {}
for t, f in CASOS:
    TH[t] = {'f': f, 'sucio': [mini('sucio', i) for i in range(f - 3, f + 4)],
             'arreglado': [mini('arreglado_frames', i) for i in range(f - 3, f + 4)],
             'limpio': [mini('limpio', i) for i in range(f - 3, f + 4)]}
def serie(a): return {'d': a['serie']['dif'], 'l': a['serie']['luz'], 'ev': [[x['f'], x['tipo']] for x in a['fallos'] if x['f'] > 0],
                      'c': a['cortes_en']}
DATA = json.dumps({'sucio': serie(A_SUC), 'arreglado': serie(A_ARR), 'th': TH, 'col': COL,
                   'aceptados': [9, 10, 26, 318, 319, 573, 576, 585]}, ensure_ascii=False)
CHIPS = ''.join(f'<button class="chip" data-t="{t}" aria-pressed="{str(k == 1).lower()}"><i style="background:{COL[t]}"></i>{t.capitalize()} · {f}</button>'
                for k, (t, f) in enumerate(CASOS))

# ---------- 2. Catálogo de fallos ----------
CAT = [
 ('Parpadeo', 'El brillo sube y baja en 1-4 imágenes sin corte.', 'Cada imagen se genera algo suelta de las vecinas; el humo, el pelo y el agua lo agravan.', 'Brillo medio menos su mediana móvil de 9: más de 3 niveles es pulso.', 'Ganancia por canal hasta las vecinas sanas (deflicker local).', '«Constant exposure, one light source from the top right, no flicker».'),
 ('Congelado + salto', 'La imagen se para y luego llega de golpe.', 'El generador se atasca, se cae la codificación o se recorta mal en el montaje.', '3 o más imágenes iguales dentro de un plano que se movía, y después una diferencia ×3.', 'Intermedias por flujo óptico. Lo bueno es regenerar el tramo con primer y último fotograma.', '«Continuous motion for the whole shot, no pauses».'),
 ('Inventado o derretido', 'Una imagen a medio camino entre dos que no se parecen: fantasma, cuatro ojos.', 'Interpolar a través de un corte o de un salto seco (la lección del 321).', 'La imagen queda lejos de las dos vecinas, y las vecinas, muy lejos entre sí.', 'Repetir la imagen buena del mismo plano.', 'Pedir el corte de forma explícita: «Hard cut, no transition».'),
 ('Color que cambia', 'El plano se calienta o se enfría de golpe sin corte.', 'Extender un clip o pedir «cambia de color» en el mismo plano.', 'Escalón de a*/b* en Lab mayor de 3 entre 6 imágenes antes y 6 después.', 'Igualar media y contraste en Lab al plano sano de antes y de después.', 'Repetir la paleta con colores concretos en cada clip.'),
 ('Negro o caída', 'Una o dos imágenes negras o a medio cargar.', 'Render interrumpido, concatenar sin volver a codificar, fallo del códec.', 'Brillo casi cero entre dos imágenes normales.', 'Reconstruir por flujo óptico entre las vecinas.', 'No es un fallo del prompt: volver a codificar al juntar.'),
 ('Audio recortado', 'La voz o el golpe «rompe».', 'Subir el volumen en el montaje sin limitar o juntar pistas ya fuertes.', 'Muestras pegadas al techo, canal a canal.', 'adeclip + limitador + loudnorm.', '«SFX: … at a natural level», y la música, fuera del prompt.'),
 ('Cadencia falsa', 'Dice 24 imágenes por segundo, pero se ve a saltos.', 'El máster a doses (12 distintas) o un 25 convertido a 24.', 'Imágenes distintas por segundo menos del 70 % del fps.', 'Interpolar la placa sin rótulos (sesión 20).', 'Generar a 24 nativos.'),
 ('Deriva de identidad', 'La cara, la ropa o el producto cambian.', 'No hay referencia o el clip es demasiado largo.', 'A ojo: principio, mitad y final contra la referencia. El auditor no lo ve.', 'Regenerar con referencias (Elements, ingredientes).', 'Bloque de identidad repetido palabra por palabra.'),
 ('Texto o marca inventados', 'Letras raras o logotipos que no existen.', 'Pedir texto en pantalla a un modelo de vídeo.', 'A ojo: leer cada palabra visible en el export final.', 'Rótulos fuera, en el montaje.', '«No on-screen text, no logos», y no nombrar el texto.'),
 ('Música colada', 'Suena música aunque se pidió que no.', 'Veo y Kling la meten por defecto.', 'Escuchar. Con Picsart se puede separar la voz.', 'Separar pistas o quitar el audio y montar con el sonido propio.', 'Repetir «no background music» al final del prompt.'),
]
CT = ''.join(f'<tr><td class="name">{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td>{e(d)}</td><td>{e(x)}</td><td>{e(y)}</td></tr>' for a, b, c, d, x, y in CAT)

# ---------- 3. Resultado del banco ----------
def detectado(tipo, a, b, rep):
    return [x['f'] for x in rep['fallos'] if x['tipo'] in ({'congelado': ('congelado', 'salto')}.get(tipo, (tipo,))) and a - 6 <= x['f'] <= b + 6]
NOMBRE = {'parpadeo': 'Parpadeo', 'congelado': 'Congelado + salto', 'inventado': 'Inventado', 'color': 'Color', 'negro': 'Negro'}
BR = ''
for k in ['parpadeo', 'congelado', 'color', 'negro', 'inventado']:
    a, b = VER[k]; det = detectado(k, a, b, A_SUC); res = detectado(k, a, b, A_ARR)
    BR += (f'<tr><td class="name">{NOMBRE[k]}</td><td>{a if a == b else f'{a}–{b}'}</td><td class="ok">{", ".join(map(str, det))}</td>'
           f'<td>{PS[k]["sucio_db"]:.1f} → <b>{PS[k]["arreglado_db"]:.1f} dB</b></td><td class="{"ok" if not res else "no"}">{"limpio" if not res else res}</td></tr>').replace('.', ',')
au_s, au_a = A_SUC['audio'], A_ARR['audio']
BR += (f'<tr><td class="name">Audio recortado</td><td>14–15,5 s</td><td class="ok">{", ".join(f"{x:.2f}–{y:.2f} s" for x, y in au_s["tramos_recortados_s"]).replace(".", ",")}</td>'
       f'<td>{au_s["muestras_recortadas"]} → <b>{au_a["muestras_recortadas"]} muestras</b>; pico +{str(au_s["pico_real_dbtp"]).replace(".", ",")} → {str(au_a["pico_real_dbtp"]).replace(".", ",").replace("-", "−")} dBTP</td><td class="ok">limpio</td></tr>').replace('+', '+')

# ---------- 4. El máster real ----------
n1 = lambda x: f'{x:.1f}'.replace('.', ',').replace('-', '−')
M_F = [
 ('Fotogramas 9, 10 y 26', 'parpadeo', 'El humo respira: la textura volumétrica del render cambia el brillo medio. Se ve natural a velocidad normal.', 'duda', 'Aceptado: es contenido.'),
 ('Fotogramas 318 y 319', 'inventado', 'Es el rótulo «Blanco y espeso», que se funde en dos imágenes justo antes del salto del 320. No hay humo derretido: la protección de la sesión 20 funcionó.', 'duda', 'Aceptado. Nota de montaje: acabar el fundido una imagen antes del salto.'),
 ('Fotogramas 573–576', 'congelado + salto', 'La pausa en penumbra: 3 imágenes iguales y un paso más largo. Son restos del 12 → 24 en un plano casi quieto.', 'ok', 'Arreglado en la v2: el empuje de cámara lo disimula.'),
 ('Fotogramas 585–617', 'congelado', 'La cartela final está quieta 1,4 s, placa incluida. TikTok puede leerlo como vídeo parado.', 'ok', 'Arreglado en la v2: empuje suave del 3 %.'),
 ('Audio', 'sonoridad', f'{n1(A_MAS["audio"]["lufs"])} LUFS, pico {n1(A_MAS["audio"]["pico_real_dbtp"])} dBTP. TikTok, Reels y Shorts normalizan a unos −14: el vídeo sonaría flojo al lado de los demás.', 'ok', f'Arreglado en la v2: {n1(A_V2["audio"]["lufs"])} LUFS, pico {n1(A_V2["audio"]["pico_real_dbtp"])} dBTP, 0 muestras recortadas.'),
]
MT = ''.join(f'<tr><td class="name">{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td class="{cl}">{e(v)}</td></tr>' for a, b, c, cl, v in M_F)
v2 = f'{D}/s21_master_v2_540.mp4'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/s21_cuatro_humos_master_v2.mp4', '-vf', 'scale=540:960:flags=lanczos', '-c:v', 'libx264',
                '-preset', 'veryfast', '-crf', '27', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', v2], check=True)
POSTER = jpg(Image.open(f'{D}/banco/limpio/f0600.jpg').resize((540, 960)), 75)

o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '2.2', '-i', f'{D}/s21_comparacion_fallos.mp4', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
CPOST = jpg(Image.open(io.BytesIO(o)), 75)
# ---------- 5. Prompts ----------
VEO = """{
  "shot": "Low static shot at bumper height behind a small unbranded hatchback at night, blank number plate, 50mm lens",
  "subject": "Thick white exhaust smoke pouring from the pipe and rolling along the wet ground",
  "action": "The smoke keeps billowing for the whole shot in one continuous motion, with no pauses: it swells, rolls forward toward the camera and spreads wide. Constant density and constant color from the first frame to the last.",
  "camera": "Locked off on a tripod. No zoom, no drift, no shake.",
  "lighting": "One cold street lamp from the top right, steady, no flicker. Wet asphalt reflects it. Constant exposure for the whole shot.",
  "palette": "Cold blue night #1B2433, white smoke #E9EEF2, sodium highlight #E9A23B only in the reflection",
  "style": "Natural motion blur, 180-degree shutter. No film grain, no sharpening, no on-screen text, no subtitles, no logos.",
  "frames": "First frame: keyframe A (uploaded). Last frame: keyframe B (uploaded). Match both exactly.",
  "technical": {"fps": 24, "resolution": "1080p", "aspect_ratio": "9:16", "duration_seconds": 8},
  "audio": "SFX: low engine idle and the soft hiss of smoke at a natural level. No background music."
}"""
KLING = """Preserve the car's rear bumper, blank number plate and the chrome exhaust exactly as in the first frame. Low static shot at bumper height, 50mm lens, camera locked off for the whole shot. Thick white smoke pours from the pipe and keeps rolling forward along the wet asphalt in one continuous motion with no pauses, ending exactly on the last frame. Constant exposure from one cold street lamp at the top right, reflected in the wet ground. Constant color: white smoke over cold blue night. 24 fps, 1080p, 9:16, 8 seconds.
Audio: low engine idle and a soft hiss at a natural level, no music.

Negative: freeze frame, stutter, flicker, brightness pulsing, color shift, frame blending, ghosting, morphing, melted shapes, camera drift, subtitles, text, logo, watermark, music."""
MALO = "Epic cinematic 8k hyperrealistic masterpiece: thick white smoke pours from a car exhaust, then turns blue and then black, dynamic camera, dramatic lighting, the title 'Cuatro humos' appears on screen, 10 seconds."

FUENTES = [
 ('Magic Hour · Cómo arreglar el parpadeo en vídeo IA (act. 26-12-2026; vende herramientas)', 'https://magichour.ai/blog/how-to-fix-flicker-in-ai-video'),
 ('Magic Hour · Lista de QA de vídeo IA: 42 comprobaciones (act. 28-12-2026)', 'https://magichour.ai/blog/ai-video-quality-assurance-checklist'),
 ('Magic Hour · Seguimiento de lanzamientos de modelos de vídeo 2026 (act. 29-12-2026)', 'https://magichour.ai/blog/ai-video-model-release-tracker-2026'),
 ('VideoGen · Seedance 2.6 en VideoGen (nota de prensa, 20-12-2026)', 'https://www.globenewswire.com/news-release/2026/12/20/3424836/0/en/seedance-2-6-now-in-videogen.html'),
 ('Verus-Insight: detección explicable de artefactos en vídeo generado (arXiv 2610.30866)', 'https://arxiv.org/pdf/2610.30866'),
 ('Gregory-Esman · ai-film-pipeline, skill video-qa (revisada, no recomendada)', 'https://raw.githubusercontent.com/Gregory-Esman/ai-film-pipeline/main/video-qa/SKILL.md'),
 ('Serge Shima · visual-skills (CC BY 4.0): dramaturgy, universal-rules, fixes-and-skeletons, veo y kling', 'https://github.com/smixs/visual-skills'),
]
FU = ''.join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in FUENTES)

H = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vídeo IA · Sesión 21 — Auditoría y arreglo de fallos típicos</title>
<meta name="claude:search" content="Sesión de un curso de vídeo con IA sobre cómo auditar y arreglar los fallos típicos de un clip generado: parpadeo, congelados, fotogramas inventados, color que cambia, negros y audio recortado. Tiene una línea de tiempo interactiva del auditor con miniaturas antes y después, un banco de fallos medido en dB, la auditoría real de un máster y prompts de reparación para Veo y Kling. Fondo negro con acento amarillo.">
<style>{CSS}</style></head><body><main>
<header>
 <p class="meta">Laboratorio de Vídeo IA · sesión 21 de 24 · viernes 01-01-2027</p>
 <h1>Auditoría y arreglo de fallos típicos</h1>
 <p class="lead">Un clip de IA no se revisa mirándolo una vez. Hay que medirlo imagen a imagen, y un ojo decide qué es fallo y qué es contenido. Después se arregla cada fallo con su herramienta y solo en sus fotogramas. Hoy he estropeado a propósito «Cuatro humos» con seis fallos. El auditor los ha encontrado todos y el arreglo los ha quitado. Al auditar el máster de verdad han salido tres cosas que nadie había visto: la versión 2 ya está hecha.</p>
 <div class="hero">
  <div class="lab">
   <canvas id="linea" width="1200" height="520" role="img" aria-label="Línea de tiempo de 656 fotogramas: movimiento entre imágenes y marcas de cada fallo detectado"></canvas>
   <div class="fila" role="group" aria-label="Versión"><button class="modo" data-v="sucio" aria-pressed="true">Con fallos</button><button class="modo" data-v="arreglado" aria-pressed="false">Arreglado</button><span class="cont" id="cont"></span></div>
   <div class="fila" role="group" aria-label="Fallos del banco">{CHIPS}</div>
   <div class="tira" id="tira"></div>
   <p class="now" id="now"></p>
  </div>
 </div>
</header>
<nav class="scroll" aria-label="Secciones"><a href="#idea">Idea</a><a href="#tecnica">Técnica</a><a href="#resultado">Banco</a><a href="#master">Máster real</a><a href="#nuevo">Lo nuevo</a><a href="#storyboard">Storyboard</a><a href="#prompts">Prompts</a><a href="#auditoria">Auditoría</a><a href="#fotogramas">Fotogramas</a><a href="#ejercicio">Ejercicio</a><a href="#aprendizajes">Aprendizajes</a><a href="#mejorar">Qué mejorar</a><a href="#estudio">Estudio</a></nav>

<section id="idea">
 <h2>Idea clave</h2>
 <p>Medir, mirar, arreglar y volver a medir. La máquina ve cosas que el ojo no ve (una imagen negra de 1/24 s, un pulso de brillo del 12 %). El ojo ve lo que la máquina no entiende: que el humo respira o que un rótulo se funde a propósito. Por eso cada aviso lleva veredicto humano, y lo aceptado no se toca.</p>
 <div class="cifras">
  <div><p class="big">6 / 6</p><p>fallos del banco encontrados, con su fotograma</p></div>
  <div><p class="big">+{PS['negro']['arreglado_db'] - PS['negro']['sucio_db']:.0f} dB</p><p>el negro: de {PS['negro']['sucio_db']:.0f} a {PS['negro']['arreglado_db']:.0f} dB frente al original</p></div>
  <div><p class="big">3</p><p>fallos reales en el máster de la sesión 20, arreglados en la v2</p></div>
  <div><p class="big">0 €</p><p>ffmpeg, OpenCV y numpy en el entorno</p></div>
 </div>
</section>

<section id="tecnica">
 <h2>Técnica: los diez fallos típicos</h2>
 <p>Los seis primeros se miden con el auditor. Los cuatro últimos, con los ojos y los oídos. La última columna es la prevención: qué poner en el prompt para no tener que arreglar después.</p>
 <div class="scroll"><table><thead><tr><th>Fallo</th><th>Cómo se ve</th><th>Por qué pasa</th><th>Cómo se mide</th><th>Arreglo</th><th>En el prompt</th></tr></thead><tbody>{CT}</tbody></table></div>
 <div class="reglas">
  <p><b>Orden del arreglo:</b> primero audio y negros (no dependen de nada). Después congelados e inventados, que cambian qué imágenes existen. Luego el color y al final el parpadeo, porque la ganancia se calcula con las vecinas ya arregladas. Los rótulos siempre van fuera: el flujo óptico deforma las letras (en el banco pasó hasta que las protegí).</p>
 </div>
</section>

<section id="resultado">
 <h2>Resultado: el banco de fallos</h2>
 <p>He estropeado el máster limpio de la sesión 20 en fotogramas conocidos. El auditor no sabía dónde estaban; el PSNR mide cuánto se parece cada tramo al original (más de 35 dB no se distingue a simple vista).</p>
 <div class="scroll"><table><thead><tr><th>Fallo</th><th>Dónde lo puse</th><th>Dónde lo vio</th><th>Parecido al original</th><th>Tras arreglar</th></tr></thead><tbody>{BR}</tbody></table></div>
 <p class="cont">El congelado solo sube a {n1(PS['congelado']['arreglado_db'])} dB: las 7 imágenes perdidas no existen y el flujo óptico se inventa el humo intermedio. Se ve fluido, pero no es el original. Para entregar, se regenera el tramo con primer y último fotograma (prompts de abajo).</p>
 <div class="dos">
  <div><video src="{fich(f'{D}/s21_comparacion_fallos.mp4', 'video/mp4')}" poster="{CPOST}" controls playsinline loop muted preload="metadata" aria-label="Tres columnas a media velocidad: original, con el fallo y arreglado, para cada uno de los cinco fallos de imagen"></video>
  <p class="cont">Original · con el fallo · arreglado, 1 s alrededor de cada fallo, a media velocidad.</p></div>
  <div><img class="hoja" src="{fich(f'{D}/s21_hoja_fallos.jpg', 'image/jpeg')}" alt="Hoja de cinco filas: parpadeo, congelado, color, negro e inventado; original, con el fallo y arreglado"></div>
 </div>
</section>

<section id="master">
 <h2>El máster real: qué ha encontrado el auditor</h2>
 <p>El primer caso de hoy era el fotograma 321 derretido de la sesión 20. El auditor vuelve a pararse ahí (318 y 319), pero al mirarlo es el rótulo que se funde: la protección aguantó. Lo nuevo está en otra parte.</p>
 <div class="scroll"><table><thead><tr><th>Dónde</th><th>Aviso</th><th>Qué es al mirarlo</th><th>Veredicto</th></tr></thead><tbody>{MT}</tbody></table></div>
 <div class="dos">
  <div><video src="{fich(v2, 'video/mp4')}" poster="{POSTER}" controls playsinline preload="metadata" aria-label="Cuatro humos, versión 2 auditada: sonoridad a menos 15 LUFS y cartela final con empuje suave"></video>
  <p class="cont">«Cuatro humos» v2 (vista a 540 p; el máster a 720 p está en el respaldo). Distintas por segundo: {n1(A_MAS['distintas_por_seg'])} → <b>{n1(A_V2['distintas_por_seg'])}</b>.</p></div>
  <div><p>También he pasado el auditor por la V2 de 12 s de la sesión 19: cadencia de 11,4 imágenes distintas por segundo, el «a doses» que la sesión 20 ya arregló. Sirve de control: el auditor ve el antes y el después.</p>
  <p>El audio sí que sorprendió. La primera versión del auditor veía recortes en el 18,4 s y el 24,1 s. Mezclaba los dos canales a mono, la suma pasaba del techo y salían recortes falsos. Medido canal a canal, el pico real es −1,4 dBTP y no hay ningún recorte. El auditor también se audita.</p></div>
 </div>
</section>

<section id="nuevo">
 <h2>Lo nuevo esta semana</h2>
 <div class="scroll"><table><thead><tr><th>Qué</th><th>Dato</th><th>Para el laboratorio</th></tr></thead><tbody>
  <tr><td class="name">Seedance 2.6</td><td>Anunciado el 16-12 y en VideoGen desde el 20-12: 4–30 s a 24 fps, 720p/1080p (4K en cuentas elegibles), hasta 50 referencias y primer y último fotograma. VideoGen dice que mejora el movimiento rápido y las caras; no da pruebas.</td><td>De pago. Candidato para regenerar tramos largos con referencias.</td></tr>
  <tr><td class="name">Kling 4.5 Preview</td><td>Desde el 14-12 para suscriptores: hasta 45 s y borrador a 480p. La API, solo para empresas.</td><td>Primer y último fotograma: la reparación de congelados. De pago.</td></tr>
  <tr><td class="name">PixVerse V7, Muse Video 2, HappyWan, FLUX 3.1 Video</td><td>Lanzados entre el 7 y el 16-12. Muse, 0,08 $/s por API; HappyWan, desde 0,06 $/s a 480p.</td><td>Ninguno gratis según el seguimiento de Magic Hour.</td></tr>
  <tr><td class="name">Cinco tipos de parpadeo</td><td>Magic Hour separa pulsos de brillo, vibración de cámara, centelleo de textura, deriva de geometría y fallos de entrega. Cada uno pide un arreglo distinto, y lo primero es mirar el archivo descargado, no la vista previa.</td><td>Adoptado: el auditor distingue pulso (arreglable) de textura (aceptable).</td></tr>
  <tr><td class="name">QA de 42 comprobaciones</td><td>Seis bloques: brief, identidad, movimiento, texto y marca, sonido y entrega. Incluye abrir el export en otro reproductor y probar la subida real.</td><td>Sus bloques 2, 3 y 5 son los que automatizo hoy.</td></tr>
  <tr><td class="name">Verus-Insight</td><td>Modelo de visión (Qwen3-VL-8B) entrenado por Kling Team y universidades para señalar artefactos con su fotograma y explicar por qué. 89 % de precisión equilibrada en su banco frente al 67 % del modelo base.</td><td>Lo que el auditor no ve (manos, mirada) lo verá un modelo así. Aún no hay versión gratis usable.</td></tr>
 </tbody></table></div>
</section>

<section id="storyboard">
 <h2>Storyboard: plan de reparación plano a plano</h2>
 <div class="scroll"><table><thead><tr><th>Plano</th><th>Tiempo</th><th>Fallo encontrado</th><th>Arreglo</th><th>Vía</th></tr></thead><tbody>
  <tr><td class="name">P1 · gancho</td><td>0–1,3 s</td><td>Humo que respira (9, 10, 26)</td><td>Ninguno: es contenido</td><td>Aceptado</td></tr>
  <tr><td class="name">P3 · blanco fino</td><td>8–9 s</td><td>Parpadeo (banco 203–213)</td><td>Ganancia por canal</td><td>ffmpeg/OpenCV</td></tr>
  <tr><td class="name">P4 · espeso</td><td>10,4–10,8 s</td><td>Congelado + salto (banco 250–258)</td><td>Parche por flujo; para entregar, regenerar con primer y último fotograma</td><td>Veo 3.1 Lite en Flow o Kling 4.5</td></tr>
  <tr><td class="name">P5 · azul</td><td>16,7–19,1 s</td><td>Color (banco 400–459)</td><td>Igualar en Lab</td><td>OpenCV</td></tr>
  <tr><td class="name">P6 · negro</td><td>20 s</td><td>Dos negros (banco 480–481)</td><td>Reconstruir por flujo</td><td>OpenCV</td></tr>
  <tr><td class="name">P7 · silencio</td><td>22,7 s</td><td>Inventado en el corte (banco 544)</td><td>Repetir la imagen del plano nuevo</td><td>OpenCV</td></tr>
  <tr><td class="name">P7–P8 · cierre</td><td>23,9–27,3 s</td><td>Congelados reales (573, 585)</td><td>Empuje de cámara del 3 %</td><td>v2</td></tr>
  <tr><td class="name">Mezcla</td><td>Todo</td><td>−18,3 LUFS; recorte en el banco</td><td>adeclip, limitador y loudnorm</td><td>ffmpeg</td></tr>
 </tbody></table></div>
</section>

<section id="prompts">
 <h2>Prompts de reparación</h2>
 <p>Objetivo: regenerar el plano P4 sin congelado. Se le da la imagen de antes del fallo como primer fotograma y la de después como último. Los dos prompts cierran las puertas a los seis fallos del catálogo.</p>
 <h3>Veo 3.1 Lite (Google Flow, 10 créditos de los gratuitos)</h3>
 <pre id="p1">{e(VEO)}</pre><button class="copiar" data-p="p1">Copiar el prompt de Veo</button>
 <h3>Kling 4.5 Preview (primer y último fotograma)</h3>
 <pre id="p2">{e(KLING)}</pre><button class="copiar" data-p="p2">Copiar el prompt de Kling</button>
</section>

<section id="auditoria">
 <h2>Auditoría de los prompts</h2>
 <p>Primero, el prompt que provoca los fallos (formato D de fixes-and-skeletons):</p>
 <pre>{e(MALO)}</pre>
 <div class="scroll"><table><thead><tr><th>Sección</th><th>Diagnóstico</th></tr></thead><tbody>
  <tr><td class="name">Qué funciona</td><td>El sujeto (humo de escape) y la duración.</td></tr>
  <tr><td class="name">Qué rompe la generación</td><td>«Turns blue and then black» en el mismo plano da un escalón de color y humo derretido. Lo que va en tres planos se pide con cortes.</td></tr>
  <tr><td class="name">Falta dirección</td><td>«Dynamic camera» y «dramatic lighting» no dicen nada: provocan deriva y pulsos de brillo. Falta la fuente de luz, su dirección y el objetivo.</td></tr>
  <tr><td class="name">Riesgos de continuidad</td><td>El título en pantalla sale con letras inventadas. «Epic, 8k, masterpiece» empuja al aspecto de arte IA.</td></tr>
  <tr><td class="name">Sintaxis del modelo</td><td>En Kling los negativos van en su campo, no en el cuerpo. En Veo, el primer y el último fotograma se suben aparte.</td></tr>
  <tr><td class="name">Dónde se va el espectador</td><td>En el segundo 4, cuando el humo cambia de color sin corte y se deforma. El pico debería ser el negro y la imagen final, los cuatro colores.</td></tr>
  <tr><td class="name">Versión fuerte</td><td>Los dos prompts de arriba, uno por plano, con los colores en planos distintos.</td></tr>
 </tbody></table></div>
 <div class="scroll"><table><thead><tr><th>Punto</th><th>Veo 3.1 Lite</th><th>Kling 4.5 Preview</th></tr></thead><tbody>
  <tr><td class="name">Tres detalles</td><td>Asfalto mojado que refleja la farola, humo que rueda hacia la cámara y paleta con tres colores en hex.</td><td>Matrícula en blanco, humo por el suelo mojado y una sola farola arriba a la derecha.</td></tr>
  <tr><td class="name">Antifallos</td><td>«Continuous motion, no pauses», «constant exposure», «constant color» y «no music».</td><td>Los mismos en positivo, más el campo negativo con freeze frame, flicker, color shift y ghosting.</td></tr>
  <tr><td class="name">Riesgo</td><td>El Lite a veces se salta el último fotograma. Revisar la imagen 192 antes de montar.</td><td>Puede meter música aunque se pida que no. Y es de pago: no se lanza sin un sí.</td></tr>
  <tr><td class="name">Corregido</td><td>He quitado «cinematic» y he pasado la cámara al principio (U2: el peso va delante).</td><td>He empezado por «Preserve…» (regla de imagen a vídeo: fijar primero y mover después).</td></tr>
  <tr><td class="name">Nota</td><td>9 / 10</td><td>8,5 / 10</td></tr>
 </tbody></table></div>
</section>

<section id="fotogramas">
 <h2>Fotogramas revisados</h2>
 <div class="dos">
  <div><img class="hoja" src="{fich(f'{D}/canva_k1.jpg', 'image/jpeg')}" alt="Fotograma de referencia de Canva: escape cromado de noche con humo y reflejos en el asfalto mojado" style="max-width:220px">
  <p class="cont">Canva ha vuelto a generar después de diez sesiones fallando (id MAHfauK8cC4). Revisado: no sale la marca del coche ni la matrícula. El problema es el humo, fino y gris, no espeso. Vale como referencia de luz y asfalto, pero no como primer fotograma del P4. Canva solo devuelve una vista de 112 × 198: el original se abre en Canva.</p></div>
  <div><p>He revisado una a una las imágenes de la hoja del banco. La reparación del congelado deformaba el rótulo «Blanco y espeso» («espeso» salía doblado). Lo he arreglado con una máscara de lo que no se mueve entre las dos imágenes buenas: esa zona se mezcla sin flujo. Queda un desgarro pequeño en el borde del humo, abajo a la izquierda, en el 254. Por eso el tramo se regenera.</p></div>
 </div>
</section>

<section id="ejercicio">
 <h2>Ejercicio: audita tu último clip</h2>
 <ol>
  <li>Pasa el auditor por un clip tuyo (o por <code>s19_V2_vertical_12s.mp4</code> del respaldo).</li>
  <li>Para cada aviso, abre el fotograma y escribe el veredicto: fallo, contenido o intención.</li>
  <li>Arregla solo los fallos y deja los aceptados en <code>--aceptar</code>.</li>
  <li>Vuelve a auditar. La lista tiene que quedarse solo con lo aceptado.</li>
  <li>Reto: estropea tú un clip con <code>s21_banco.py</code> sin mirar los números y comprueba si el auditor te pilla.</li>
 </ol>
 <pre id="p3">python3 s21_auditor.py clip.mp4 --json informe.json
ffmpeg -i clip.mp4 -q:v 1 -start_number 0 frames/f%04d.jpg
ffmpeg -i clip.mp4 -vn audio.wav
python3 s21_arreglar.py frames audio.wav informe.json arreglado.mp4 --aceptar 9,10,26
python3 s21_auditor.py arreglado.mp4</pre><button class="copiar" data-p="p3">Copiar los comandos</button>
</section>

<section id="aprendizajes">
 <h2>Aprendizajes</h2>
 <ul>
  <li><b>Un aviso no es un fallo.</b> De los 8 avisos del máster real, 5 eran contenido o intención. El veredicto es humano, y lo aceptado se apunta para no volver a discutirlo.</li>
  <li><b>Cada fallo, su herramienta y solo sus fotogramas.</b> Un deflicker aplicado a todo el vídeo habría aplastado el humo que respira.</li>
  <li><b>Lo perdido no se recupera.</b> El flujo óptico tapa un congelado, pero no lo reconstruye: 27,6 dB. Para entregar, se regenera con primer y último fotograma.</li>
  <li><b>Los rótulos estorban al arreglo.</b> Sin la máscara de lo quieto, el flujo dobló las letras. Otra razón para arreglar sobre la placa limpia.</li>
  <li><b>El auditor también se audita.</b> Mezclar a mono inventaba recortes. Medir canal a canal.</li>
  <li><b>La sonoridad es un fallo invisible.</b> −18,3 LUFS no se ve en ninguna hoja. Al lado de otros vídeos suena flojo.</li>
 </ul>
</section>

<section id="mejorar">
 <h2>Qué mejorar</h2>
 <ul>
  <li>Enseñar al auditor a reconocer rótulos que se funden, comparando con la placa sin letras, para que no los marque como inventados.</li>
  <li>Añadir deriva de identidad con una medida de parecido de caras o de producto entre el principio y el final (embeddings gratis en CPU).</li>
  <li>Regenerar de verdad el P4 en Flow con Veo 3.1 Lite (gratis) y medirlo con el auditor.</li>
  <li>Sesiones 22–23: el corto de 30 s se monta a 1080 × 1920 desde el principio y pasa por el auditor antes de entregarse.</li>
  <li>Sigue pendiente la voz de vidIQ en la mezcla (quedan 61 créditos).</li>
 </ul>
</section>

<section id="estudio">
 <h2>Estudio: lidera IA visual</h2>
 <p>Creativo propuso tres vías. Calidad las puntuó e IA visual produjo la ganadora con prompts-video, estudio-ia-visual, video-motion (eligió ffmpeg y OpenCV), control-calidad y blindaje-web para las páginas leídas. De Serge Shima usé dramaturgy.md, universal-rules.md, fixes-and-skeletons.md (formato D), veo.md y kling.md.</p>
 <div class="scroll"><table><thead><tr><th>Idea</th><th>Impacto</th><th>Claridad</th><th>Encaje</th><th>Coste</th><th>Media</th></tr></thead><tbody>
  <tr><td class="name">Banco de fallos con la verdad conocida + auditor + arreglo dirigido</td><td>9</td><td>10</td><td>10</td><td>10</td><td><b>9,75</b></td></tr>
  <tr><td class="name">Galería comentada de fallos de vídeos virales</td><td>8</td><td>7</td><td>7</td><td>8</td><td>7,5</td></tr>
  <tr><td class="name">Regenerar los planos en Canva o vidIQ y auditarlos</td><td>9</td><td>8</td><td>8</td><td>3</td><td>7,0</td></tr>
 </tbody></table></div>
 <p>Gana el banco porque se puede medir: hay una verdad con la que comparar. La galería enseña menos y la regeneración gasta créditos. Herramientas: Canva genera de nuevo; Cardboard y HyperFrames siguen conectados (usados en las sesiones 16 y 19), pero hoy no aportaban: sus análisis piden subir el clip con selector. No hay conectores nuevos de vídeo. Créditos sin tocar: vidIQ 61/150, Orshot 100/100, Picsart 5. Skill de terceros revisada: video-qa (ai-film-pipeline). No la propongo: no tiene licencia, es solo para Higgsfield, depende de otras dos skills que no incluye y no mide nada. Mejora propuesta para prompts-video: una sección nueva, «Auditar el clip generado», con el catálogo, el orden de arreglo y las cláusulas antifallo.</p>
 <h3>Fuentes</h3><ul>{FU}</ul>
</section>
</main>
<script>
{{
const D={DATA};
const cv=document.getElementById('linea'), cx=cv.getContext('2d'), tira=document.getElementById('tira'), now=document.getElementById('now'), cont=document.getElementById('cont');
let ver='sucio', caso='congelado', foco=null;
const N=D.sucio.d.length+1;
function dibuja(){{
  const s=D[ver], W=cv.width, H=cv.height, x=i=>i/(N-1)*W;
  cx.fillStyle='#070707'; cx.fillRect(0,0,W,H);
  s.c.forEach(c=>{{cx.fillStyle='#262626'; cx.fillRect(x(c)-1,0,2,H)}});
  const th=D.th[caso]; cx.fillStyle='rgba(255,200,61,.10)'; cx.fillRect(x(th.f-12),0,x(24),H);
  cx.strokeStyle='#8a8a8a'; cx.lineWidth=2; cx.beginPath();
  s.d.forEach((v,i)=>{{const y=H-24-Math.min(v,30)/30*(H-90); i?cx.lineTo(x(i+1),y):cx.moveTo(x(i+1),y)}}); cx.stroke();
  s.ev.forEach(([f,t])=>{{const ac=D.aceptados.includes(f); cx.fillStyle=ac?'#555':(D.col[t]||'#fff');
    cx.beginPath(); cx.arc(x(f),30,ac?5:9,0,7); cx.fill()}});
  cx.fillStyle='#9a9a9a'; cx.font='22px system-ui'; cx.fillText('movimiento entre imágenes · gris = aviso aceptado a ojo',14,H-6);
  const real=s.ev.filter(([f])=>!D.aceptados.includes(f)).length;
  cont.innerHTML=ver==='sucio'?'<b>'+real+'</b> avisos por arreglar':'<b>'+real+'</b> avisos por arreglar · solo quedan los aceptados';
}}
function mini(){{
  const th=D.th[caso]; tira.innerHTML='';
  th[ver].forEach((src,k)=>{{const f=th.f-3+k, fig=document.createElement('figure');
    fig.innerHTML='<img src="'+src+'" alt="Fotograma '+f+' '+(ver==='sucio'?'con el fallo':'arreglado')+'" class="'+(k===3?'on':'')+'"><figcaption>'+f+'</figcaption>';
    tira.appendChild(fig)}});
  const txt={{parpadeo:'Pulsos de brillo en 203–213: ganancia por canal hasta las vecinas sanas.',congelado:'Siete imágenes iguales (250–257) y salto en la 258: intermedias por flujo óptico, con los rótulos protegidos.',
    color:'El plano se calienta de golpe en la 400 y vuelve en la 460: igualado en Lab al plano sano.',negro:'Dos imágenes negras (480–481): reconstruidas entre la 479 y la 482.',
    inventado:'Fundido fantasma en el corte de la 544: se repite la imagen del plano nuevo.'}};
  now.innerHTML='<b>'+caso[0].toUpperCase()+caso.slice(1)+'</b>: '+txt[caso];
}}
document.querySelectorAll('.modo').forEach(b=>b.addEventListener('click',()=>{{ver=b.dataset.v;document.querySelectorAll('.modo').forEach(x=>x.setAttribute('aria-pressed',x===b));dibuja();mini()}}));
document.querySelectorAll('.chip').forEach(b=>b.addEventListener('click',()=>{{caso=b.dataset.t;document.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x===b));dibuja();mini()}}));
cv.addEventListener('click',ev=>{{const r=cv.getBoundingClientRect(), f=Math.round((ev.clientX-r.left)/r.width*(N-1));
  let best=null,bd=1e9; Object.entries(D.th).forEach(([t,v])=>{{const d=Math.abs(v.f-f); if(d<bd){{bd=d;best=t}}}});
  if(bd<40){{caso=best;document.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x.dataset.t===caso));dibuja();mini()}}}});
document.querySelectorAll('.copiar').forEach(b=>b.addEventListener('click',async()=>{{
  try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.p).textContent);b.textContent='Copiado'}}catch(e){{b.textContent='Selecciona y copia a mano'}}}}));
dibuja(); mini();
}}
</script></body></html>"""
open(OUTF, 'w').write(H)
print('ok', OUTF, round(len(H) / 1e6, 2), 'MB')
