# IA Visual · Sesión 18 — construye la página del artifact (HTML autocontenido).
# Uso: python3 s18-pagina.py DIR SALIDA.html   (DIR con los mp4, medidas, guion y fotogramas)
import sys, json, base64, os, html
D, OUT = sys.argv[1], sys.argv[2]
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
M = json.load(open(f'{D}/s18-medidas.json'))
G = json.load(open(f'{D}/s18-guion-bien.json'))
curvas = json.load(open(f'{D}/s18-curvas.json'))
tira = {k: b64(f'{D}/s18-tira-{k}.jpg') for k in ('bien', 'muneco')}

# Orden del juego: fijo y mezclado
ORDEN = ['muneco', 'bien', 'tarde', 'rapido', 'pronto']
TXT = {
 'bien': ('Bien', 'La boca va un fotograma por delante de la voz, cierra en las tres m y la frase va a 4,5 sílabas por segundo.'),
 'tarde': ('Sonido tarde', 'La pista de voz va 200 ms retrasada; sumada al fotograma de adelanto de la boca, el medidor da unos 240 ms. Pasa la ventana aceptable de 185 ms: parece doblaje malo.'),
 'pronto': ('Sonido antes', 'La pista de voz va 160 ms adelantada: unos 120 ms netos por delante de la boca. Molesta aunque es menos que el retraso del otro clip, porque el sonido adelantado molesta ya a partir de 90 ms.'),
 'muneco': ('Boca de muñeco', 'La boca solo sigue el volumen: se abre y se cierra con el ritmo, pero nunca junta los labios en «me» ni en «mires».'),
 'rapido': ('Atropellado', 'La misma frase a 7 sílabas por segundo. Está sincronizada, pero nadie habla así de tranquilo: es lo que sale al pedir «más rápido».'),
}
clips = [{'k': k, 't': TXT[k][0], 'd': TXT[k][1], 'm': M[k], 'v': b64(f'{D}/s18-{k}.mp4')} for k in ORDEN]

def barras(m):
    def fila(lbl, val, pct, mal, txt=None):
        col = 'var(--ko)' if mal else 'var(--a)'
        return f'<div class="bar"><span>{lbl}</span><i><b style="width:{max(2,min(pct,100)):.0f}%;background:{col}"></b></i><em>{txt or val}</em></div>'
    d = m['desfase_ms']
    mal_d = d > 185 or d < -90
    return (fila('Desfase', d, abs(d) / 300 * 100, mal_d, f'{d:+d} ms') +
            fila('Cierres al hablar', m['cierres_en_habla'], m['cierres_en_habla'] / 3 * 100, m['cierres_en_habla'] == 0) +
            fila('Sílabas por segundo', m['silabas_s'], m['silabas_s'] / 8 * 100, m['silabas_s'] > 6.5, f"{m['silabas_s']:.1f}".replace('.', ',')))

filas_lab = ''.join(
    f'<div class="fila"><h4>{TXT[k][0]} <small class="{"ok" if M[k]["veredicto"]=="limpio" else "ko"}">{"limpio" if M[k]["veredicto"]=="limpio" else "revisar"}</small></h4>{barras(M[k])}'
    f'<p class="nota">{html.escape("; ".join(M[k]["avisos"]) or "Sin avisos.")}</p></div>'
    for k in ['bien', 'tarde', 'pronto', 'muneco', 'rapido'])

P1 = '''Model: Veo 3.1 Lite (Google Flow, free daily credits). 8 s, 16:9, first frame = s18-dialogo-a.jpg.
Medium close-up, 75mm, eye level, static camera. A young woman with short copper-red hair
shaved on one side, mustard work jacket over a dark grey hoodie, on a wet night street.
Warm headlight key from frame right, cool blue-teal rim from behind left.
[0-1s] She blinks, lifts her chin slightly toward someone just off frame right.
[1-4s] She says calmly in Castilian Spanish from Spain, peninsular accent, tired but firm:
"No me mires así. Ya te lo dije."
[4-8s] She holds his gaze, lips pressed together, a small exhale through the nose.
Audio: quiet street ambience, distant traffic hiss, one car idling off frame right.
No music, no subtitles, no other voices. Fine film grain, muted teal and amber grade.'''
P2 = '''Model: Seedance 2.6 (bytedance:seedance@2.6), 6 s, 16:9, audio on.
Reference image 1: s18-dialogo-a.jpg (identity, wardrobe, light). Reference audio: none.
Chest-up two-shot over the shoulder of a man in a dark coat (frame left, back to camera,
out of focus). The woman (frame right, facing camera, copper hair shaved on one side,
mustard jacket, grey hoodie) is the only one who speaks. Steady camera, mouth always visible.
[0-1.5s] Silence. He shifts his weight; she looks up at him.
[1.5-4s] Woman, quiet and tired, Castilian Spanish: "No me mires así."
[4-4.6s] Pause. She swallows.
[4.6-6s] Woman, firmer: "Ya te lo dije."
Close dry tick of a cooling car engine at 4.3s. Low street hiss under everything.
No music, no subtitles, no other voices. The man does not speak.'''
P3 = '''Model: Nano Banana 2.1 (Cloudinary, free plan). Two keyframes for a lip-sync test.
FRAME A (text-to-image) — Cinematic film still, 16:9, medium close-up at eye level, 75mm,
shallow depth of field. A young woman with short copper-red hair shaved on one side, a
mustard work jacket over a dark grey hoodie, on a wet night street in a small Spanish town,
speaks to someone just off frame right, mid-word, lips parted on an open "a" vowel, upper
teeth just visible, eyebrows slightly raised. Warm tungsten headlights from frame right,
cool blue-teal rim from behind left. Natural skin with pores and faint freckles, fine film
grain, muted teal and amber grade. No text, no logos, no subtitles.
FRAME M (edit of A, nano-banana-2.1-edit) — Edit image [1]. Change: her mouth only. Lips
gently pressed together, as on the sound "m", jaw closed, no teeth visible.
Preserve: everything else exactly (face, gaze, eyebrows, hair, wardrobe, light, framing,
grade, grain). Constraints: no text, no new objects, do not smooth the skin.'''

FUENTES = [
 ('Recomendación ITU-R BT.1359-1: sincronía relativa entre sonido e imagen (ITU)', 'https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf'),
 ('Seedance 2.6: dialogue and sound (Runware, 18-12-2026)', 'https://runware.ai/docs/models/bytedance-seedance-2-6/guides/dialogue-and-sound'),
 ('Veo 3.1 dialogue prompts: a practical speaking guide (Magic Hour, actualizado 25-12-2026)', 'https://magichour.ai/blog/how-to-prompt-for-speaking-in-veo-3'),
 ('Best free AI lip sync tools: limits and watermarks (Magic Hour, revisado 20-12-2026)', 'https://magichour.ai/blog/best-free-ai-lip-sync-tools'),
 ('ElevenLabs launches Eleven Lipsync for dubbed video (remio, 20-12-2026)', 'https://www.remio.ai/articles/elevenlabs-launches-eleven-lipsync-for-dubbed-video'),
 ('Ultimate prompting guide for Veo 3.1 (Google Cloud)', 'https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1'),
 ('visual-skills: referencias de vídeo de Serge Shima (CC BY 4.0)', 'https://github.com/smixs/visual-skills'),
]

def code(t, i):
    return f'<div class="code"><button class="copy" data-c="p{i}">Copiar</button><pre id="p{i}">{html.escape(t)}</pre></div>'

silabas = '<span>No</span><span>me</span><span>mi</span><span>res</span><span>a</span><span>sí</span><span class="pz">pausa</span><span>Ya</span><span>te</span><span>lo</span><span>di</span><span>je</span>'

page = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>IA Visual · Sesión 18 — Diálogo, audio y labios</title>
<meta name="claude:search" content="Sesión 18 de un curso de imagen y vídeo con IA sobre diálogo, audio y sincronía de labios. Un reproductor oscuro con acento amarillo muestra cinco versiones de un primer plano 3D diciendo la misma frase, una sincronizada y cuatro con fallos (voz tarde, voz antes, boca de muñeco, frase atropellada), y el alumno adivina cuál es antes de ver lo que mide el medidor. Incluye la ventana de sincronía, sílabas, visemas, sintaxis de diálogo para Veo y Seedance, herramientas gratis de lip-sync, prompts y ejercicio.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;800&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#0d0f12;--p:#161a20;--p2:#1e232b;--ink:#eef1f4;--mute:#a3acb7;--a:#FFC83D;--ko:#ff6b5a;--ok:#7bd88f;--cy:#7FB4C9}}
:root[data-theme=light]{{color-scheme:light;--bg:#f6f4ee;--p:#fff;--p2:#ece8dc;--ink:#16181c;--mute:#555d68;--a:#b07800;--ko:#c2361f;--ok:#1f7a35;--cy:#2f6f86}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3,h4{{font-family:Archivo,Inter,sans-serif;line-height:1.08;margin:0 0 .5em}}
h1{{font-size:clamp(32px,6vw,52px);font-weight:800}}h2{{font-size:clamp(26px,4vw,36px);font-weight:800}}h3{{font-size:20px}}h4{{font-size:17px}}
a{{color:var(--a)}}p{{max-width:70ch}}
.w{{max-width:1240px;margin:0 auto;padding:0 18px}}
header{{padding:34px 0 10px}}.kick{{color:var(--a);font-weight:600;margin:0 0 8px}}
.lead{{font-size:19px;color:var(--mute);max-width:62ch}}
nav.scroll{{display:flex;gap:16px;padding:12px 18px;white-space:nowrap;border-bottom:1px solid var(--p2)}}nav.scroll a{{color:var(--mute);text-decoration:none;font-weight:600;flex:none}}nav.scroll a:hover{{color:var(--a)}}
@media(min-width:900px){{nav.scroll{{position:sticky;top:0;background:var(--bg);z-index:5}}}}
pre,.scroll{{overflow-x:auto}}html{{scroll-padding-top:72px}}
section{{padding:42px 0;border-bottom:1px solid var(--p2)}}
.juego{{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:20px;margin-top:18px}}
@media(max-width:820px){{.juego{{grid-template-columns:minmax(0,1fr)}}}}
.pant{{background:#000;border-radius:14px;overflow:hidden;aspect-ratio:16/9}}
.pant video{{width:100%;height:100%;display:block}}
.lado{{background:var(--p);border-radius:14px;padding:18px}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}}
button{{font:600 15px Inter,sans-serif;min-height:44px;padding:0 14px;border-radius:10px;border:1px solid var(--p2);background:var(--p2);color:var(--ink);cursor:pointer}}
button:hover{{border-color:var(--a)}}button:focus-visible{{outline:3px solid var(--a);outline-offset:2px}}
button.on{{background:var(--a);color:#16181c;border-color:var(--a)}}
.res{{min-height:150px}}.res .v{{font-family:Archivo,Inter,sans-serif;font-size:24px}}.ok{{color:var(--ok)}}.ko{{color:var(--ko)}}
.g3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}
.c{{background:var(--p);border-radius:14px;padding:18px}}.c h3{{color:var(--a)}}.c p{{margin:.3em 0}}
.big{{font-family:Archivo,Inter,sans-serif;font-size:clamp(24px,3.6vw,34px);line-height:1.15;max-width:30ch;margin:0}}
.bar{{display:grid;grid-template-columns:10em minmax(0,1fr) 5.2em;gap:10px;align-items:center;font-size:14px;margin:4px 0}}
.bar i{{display:block;height:10px;background:var(--p2);border-radius:5px;overflow:hidden}}.bar b{{display:block;height:100%}}
.bar em{{font-style:normal;text-align:right;font-variant-numeric:tabular-nums}}
.filas{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}.fila{{background:var(--p);border-radius:12px;padding:14px}}
.fila small{{font:600 13px Inter;margin-left:6px}}
figure{{margin:0}}figure img{{width:100%;border-radius:10px;display:block}}figcaption{{font-size:14px;color:var(--mute);margin-top:6px}}
.code{{position:relative;background:var(--p);border-radius:12px;margin:10px 0 18px}}
.code pre{{margin:0;padding:18px;padding-top:44px;font:13.5px/1.55 ui-monospace,Menlo,monospace;white-space:pre-wrap}}
.copy{{position:absolute;top:8px;right:8px;min-height:36px;font-size:13px}}
.pasos{{counter-reset:p;list-style:none;padding:0}}.pasos li{{counter-increment:p;padding:10px 0 10px 46px;position:relative;border-top:1px solid var(--p2)}}
.pasos li::before{{content:counter(p);position:absolute;left:0;top:8px;width:32px;height:32px;border-radius:50%;background:var(--a);color:#16181c;font:800 16px/32px Archivo;text-align:center}}
ul.l li{{margin:.35em 0}}.nota{{font-size:14px;color:var(--mute)}}
.vent{{position:relative;height:64px;background:var(--p2);border-radius:10px;margin:16px 0 8px}}
.vent div{{position:absolute;top:0;bottom:0}}.vent .ac{{background:color-mix(in srgb,var(--a) 22%,transparent)}}.vent .de{{background:color-mix(in srgb,var(--ok) 40%,transparent)}}
.vent .cero{{left:50%;width:2px;background:var(--ink)}}.vent span{{white-space:nowrap;position:absolute;bottom:-22px;font-size:13px;color:var(--mute);transform:translateX(-50%)}}
.vent em{{position:absolute;top:6px;font-size:13px;font-style:normal;transform:translateX(-50%);white-space:nowrap}}
.sil{{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}}.sil span{{background:var(--a);color:#16181c;font:800 16px Archivo;padding:8px 11px;border-radius:8px}}.sil .pz{{background:transparent;color:var(--mute);border:1px dashed var(--mute);font-weight:600}}
.vis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px}}.vis div{{background:var(--p);border-radius:12px;padding:12px;text-align:center}}
.vis svg{{width:80px;height:50px;display:block;margin:0 auto 6px}}.vis b{{font-family:Archivo;font-size:20px;color:var(--a)}}
#graf{{width:100%;height:240px;display:block;background:var(--p);border-radius:12px}}
.tabs{{display:flex;gap:8px;margin:10px 0}}
.tiras{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin-top:16px}}
table{{border-collapse:collapse;width:100%;font-size:15px}}th,td{{text-align:left;padding:9px 10px;border-bottom:1px solid var(--p2);vertical-align:top}}th{{color:var(--mute);font-weight:600}}
footer{{padding:30px 0 60px;color:var(--mute);font-size:14px}}
@media(max-width:600px){{table{{font-size:13px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px}}.stack td{{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em}}.stack td::before{{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;color:var(--mute)}}}}
</style>
</head>
<body>
<header class="w">
<p class="kick">Entrenamiento IA Visual · Bloque 6, Producción · Sábado 26-12-2026</p>
<h1>Sesión 18 — Diálogo, audio y labios</h1>
<p class="lead">El ojo perdona una mano rara; el oído no perdona una boca que va por su cuenta. En diálogo manda la voz: primero se mide la frase, luego la boca se ajusta a ella y al final se comprueba con números.</p>
</header>
<nav class="scroll" aria-label="Secciones"><a href="#juego">Juego de labios</a><a href="#teoria">Teoría</a><a href="#modelos">Diálogo por modelo</a><a href="#lab">Medidas</a><a href="#prompts">Prompts</a><a href="#imagenes">Imágenes</a><a href="#ejercicio">Ejercicio</a><a href="#cierre">Aprendizajes</a><a href="#fuentes">Fuentes</a></nav>

<section id="juego"><div class="w">
<h2>¿Cuál habla bien?</h2>
<p>Vera dice «No me mires así. Ya te lo dije.» cinco veces. Una está bien y cuatro tienen el fallo típico de un modelo de vídeo o de un montaje con prisa. <b>Pon sonido</b>, dale al play, elige qué ves y después mira lo que dice el medidor.</p>
<div class="juego">
 <div><div class="pant"><video id="v" controls loop playsinline preload="auto"></video></div>
 <div class="chips" id="lista" aria-label="Versiones"></div>
 <p class="nota">Maqueta renderizada en Blender (Cycles, 24 fps). La voz es sintética, hecha con formantes en el propio script: no es ninguna persona ni una voz clonada.</p></div>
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
<p class="big">La voz va primero. La boca se ajusta a ella, un fotograma por delante, y se cierra en cada m, b y p.</p>
<h3 style="margin-top:30px">La ventana de sincronía</h3>
<p>La recomendación ITU-R BT.1359 dice cuándo se nota y cuándo molesta un desfase entre voz e imagen. No es simétrica: el sonido adelantado se nota mucho antes, porque en la vida real la luz llega antes que el sonido, nunca al revés.</p>
<div class="vent" aria-label="Ventana de sincronía">
 <div class="ac" style="left:{50-90/4:.2f}%;right:{50-185/4:.2f}%"></div>
 <div class="de" style="left:{50-45/4:.2f}%;right:{50-125/4:.2f}%"></div>
 <div class="cero"></div>
 <em style="left:{50-70/4:.2f}%">voz antes</em><em style="left:{50+155/4:.2f}%">voz tarde</em>
 <span style="left:{50-90/4:.2f}%">−90</span><span style="left:{50-45/4:.2f}%">−45</span><span style="left:50%">0</span><span style="left:{50+125/4:.2f}%">+125</span><span style="left:{50+185/4:.2f}%">+185</span>
</div>
<p class="nota" style="margin-top:28px">En milisegundos y con el mismo signo que el medidor: + es voz tarde y − es voz antes. Verde: no se nota. Amarillo: se nota pero se tolera. Fuera: molesta. A 24 fps un fotograma son 42 ms, así que la tolerancia real es de un fotograma hacia delante y tres hacia atrás.</p>
<div class="g3" style="margin-top:24px">
<div class="c"><h3>Un fotograma por delante</h3><p>La forma de la boca se prepara antes de que salga el sonido: los labios se juntan antes de la m. En animación se adelanta la boca uno o dos fotogramas, y en el clip «bien» del juego va uno por delante.</p></div>
<div class="c"><h3>Sílabas, no palabras</h3><p>«No me mires así. Ya te lo dije.» son 11 sílabas. A 4,5 por segundo (tono calmado) piden 2,4 s más la pausa. Si no caben en el clip, se corta la frase; pedir «más rápido» da el clip atropellado.</p><div class="sil">{silabas}</div></div>
<div class="c"><h3>Una boca por plano</h3><p>Dos personas hablando son dos planos. El corte se tapa con un J-cut: la respuesta empieza a oírse sobre la cara del que escucha y luego entra su plano. Los modelos mezclan bocas cuando hablan dos en el mismo clip.</p></div>
<div class="c"><h3>La boca, a la vista</h3><p>Plano medio corto o primer plano, cámara quieta, cara hacia cámara o en tres cuartos. De perfil, con la mano delante o de espaldas, el modelo inventa y el lip-sync falla.</p></div>
<div class="c"><h3>Una cama de sonido</h3><p>Del audio del modelo se queda la voz y lo pegado a la imagen. El ambiente va en una sola pista bajo toda la escena; si cada clip trae el suyo, se oyen los cortes (sesión 17).</p></div>
<div class="c"><h3>Voz sin dueño ajeno</h3><p>Nada de voces clonadas de nadie. Sirven tu propia voz, una voz sintética con licencia o la que genere el modelo. Si la plataforma lo pide, se avisa de que es IA.</p></div>
</div>
<h3 style="margin-top:30px">Las bocas que hay que comprobar</h3>
<p>No hace falta mirar cada fotograma: con estas cinco formas se detecta casi todo. Congela el vídeo en cada una.</p>
<div class="vis" id="vis"></div>
</div></section>

<section id="modelos"><div class="w">
<h2>Cómo se escribe el diálogo en cada modelo</h2>
<div class="scroll"><table class="stack"><thead><tr><th>Modelo</th><th>Cómo poner la frase</th><th>Lo que hay que vigilar</th></tr></thead><tbody>
<tr><td>Veo 3.1 (Lite gratis en Flow)</td><td>Verbo y comillas: <code>She says calmly, "…"</code>, o la etiqueta <code>Says:</code>. Clips de 4, 6 u 8 s.</td><td>Si pinta la frase como subtítulo, prueba con dos puntos y sin comillas: <code>The woman says: …</code></td></tr>
<tr><td>Seedance 2.6</td><td>Solo las palabras entre comillas dobles; el tono, fuera. Cada hablante con su sitio fijo en cuadro y su nombre junto a la línea. Tiempos entre corchetes: <code>[1.5-4s]</code>.</td><td>Deja una pausa entre réplicas. Si se corta la frase, quita palabras o alarga un segundo el clip.</td></tr>
<tr><td>Kling 4.0 y 4.5</td><td><code>[Personaje: voz]: "…"</code> y al final <code>Stereo: …</code></td><td>A veces mete música aunque digas que no: separa la pista.</td></tr>
<tr><td>MiniMax H3 (Canva, vidIQ)</td><td>La frase va en su campo de diálogo, no en la descripción del plano.</td><td>En vidIQ, una frase de hasta 5,5 s por plano y la cara mirando a cámara.</td></tr>
</tbody></table></div>
<p class="nota">En todos: <code>No music, no subtitles, no other voices.</code> Y el idioma con nombre: <code>Castilian Spanish from Spain, peninsular accent</code>.</p>
<h3 style="margin-top:28px">Si el modelo no sincroniza: lip-sync aparte, gratis</h3>
<div class="g3">
<div class="c"><h3>Magic Hour</h3><p>Sin cuenta: 3 clips al día de hasta 10 s, con marca de agua. Para probar una frase.</p></div>
<div class="c"><h3>Sync</h3><p>Prueba gratis con registro: 3 clips al mes de hasta 15 s, con marca de agua.</p></div>
<div class="c"><h3>LatentSync 1.6</h3><p>Código abierto de ByteDance, en local y sin límites, pero pide una gráfica con 18 GB de memoria o más.</p></div>
<div class="c"><h3>Eleven Lipsync</h3><p>Nuevo (anunciado el 17-12-2026): vídeo y audio de entrada, boca sincronizada de salida. Prefiere hablantes claros y casi de frente. Revisa su cuota gratis antes de usarlo.</p></div>
</div>
<p class="nota">Límites revisados por Magic Hour el 20-12-2026; cambian a menudo.</p>
</div></section>

<section id="lab"><div class="w">
<h2>Lo que mide el medidor</h2>
<p>El script <code>s18-labios.py</code> busca solo la boca (lo que más se mueve en un primer plano, sin contar los parpadeos), mide cuánto se abre en cada fotograma y lo compara con la energía de la voz. No usa internet ni claves. Da tres números:</p>
<ul class="l">
<li><b>Desfase:</b> cuánto llega tarde (+) o antes (−) la voz respecto a la boca. Se juzga con la ventana de arriba.</li>
<li><b>Cierres al hablar:</b> veces que los labios se juntan mientras suena la voz, sin contar la pausa entre frases. Aquí hay dos m; una boca de muñeco da cero.</li>
<li><b>Sílabas por segundo:</b> picos de voz entre tiempo hablado. Por encima de 6,5 ya no es castellano tranquilo.</li>
</ul>
<div class="tabs" role="tablist"><button class="on" data-g="bien">Bien</button><button data-g="muneco">Boca de muñeco</button></div>
<svg id="graf" role="img" aria-label="Apertura de la boca y energía de la voz en el tiempo"></svg>
<p class="nota">Amarillo: apertura de la boca medida en el vídeo. Azul: energía de la voz. Las marcas «m» son los dos cierres de «me» y «mires». En la boca de muñeco la curva amarilla copia el volumen y no baja a cero en las m.</p>
<div class="filas" style="margin-top:18px">{filas_lab}</div>
<p class="nota" style="margin-top:14px">{html.escape(M["_nota"])}</p>
<div class="tiras">
<figure><img alt="Fotogramas de la versión bien en las sílabas me, mi, a y je" src="data:image/jpeg;base64,{tira["bien"]}"><figcaption><b>Bien.</b> «me», «mi», «a» de así y «je»: labios juntos en las m, la a abre más que nada.</figcaption></figure>
<figure><img alt="Los mismos instantes en la boca de muñeco" src="data:image/jpeg;base64,{tira["muneco"]}"><figcaption><b>Boca de muñeco.</b> Los mismos instantes: entreabierta en las m y sin diferencia clara entre una vocal y otra.</figcaption></figure>
</div>
</div></section>

<section id="prompts"><div class="w">
<h2>Tres prompts listos</h2>
<h3>1 · Una frase, gratis (Veo 3.1 Lite en Flow)</h3>
<p>Primero el gesto y después la frase, que cae entre el segundo 1 y el 4. Los 4 s de después son la reacción: un plano de diálogo también es lo que pasa cuando se calla.</p>
{code(P1,1)}
<h3>2 · Uno habla, el otro escucha (Seedance 2.6)</h3>
<p>Un solo hablante aunque haya dos en cuadro: el que escucha está de espaldas y desenfocado. Tiempos entre corchetes y un sonido pegado a algo que se ve.</p>
{code(P2,2)}
<h3>3 · Fotogramas de prueba para los labios (Nano Banana 2.1)</h3>
<p>La misma cara en «a» y en «m», hecha con edición sin regenerar (sesión 7). Sirven de fotograma inicial y final para comprobar si un modelo cierra la boca donde toca.</p>
{code(P3,3)}
</div></section>

<section id="imagenes"><div class="w">
<h2>Imágenes generadas hoy</h2>
<p>Canva generate-image volvió a fallar (novena vez seguida, error del conector). Las dos imágenes salieron de Cloudinary, plan gratis, con Nano Banana 2.1: 10 créditos de 50, y quedan 24 este mes.</p>
<div class="g3">
<div class="c"><h3>Fotograma «a»</h3><p>Primer plano, boca abierta en la a, luz cálida de faros por la derecha.</p><p><a href="https://res.cloudinary.com/nxk5oowx/image/upload/v1798320586/ia-visual/s18-dialogo-a.jpg">Abrir en Cloudinary</a></p></div>
<div class="c"><h3>Fotograma «m»</h3><p>Edición del anterior: solo cambia la boca, que se cierra como en la m.</p><p><a href="https://res.cloudinary.com/nxk5oowx/image/upload/v1798320622/ia-visual/s18-dialogo-m.jpg">Abrir en Cloudinary</a></p></div>
<div class="c"><h3>Sin revisar</h3><p>El entorno de trabajo no puede abrir Cloudinary y esta página no carga imágenes de fuera, así que no las he visto. Al abrirlas, mira:</p><ul class="l"><li>Boca: dientes de arriba en la «a»; labios juntos y sin dientes en la «m».</li><li>Deriva: entre las dos solo debe cambiar la boca (ojos, pelo, luz y encuadre iguales).</li><li>Ojos: brillo de los faros en el lado derecho.</li><li>Texto: ninguno. Piel: con poros y grano, no de plástico.</li></ul></div>
</div>
</div></section>

<section id="ejercicio"><div class="w">
<h2>Ejercicio</h2>
<ol class="pasos">
<li>Juega arriba con sonido y sin mirar las medidas. El de la voz antes es el que más se escapa: escúchalo dos veces.</li>
<li>Cuenta las sílabas de una frase tuya para Natural Life RP (con sinalefas) y calcula si cabe en 4 s a 4,5 sílabas por segundo. Si no cabe, recórtala hasta que quepa.</li>
<li>Abre los fotogramas «a» y «m» y compáralos con la lista de arriba. Si algo más que la boca ha cambiado, corrígelo con «Change / Preserve».</li>
<li>Genera el prompt 1 en Flow con el fotograma «a» y pásale el medidor: <code>python3 s18-labios.py medir clip.mp4</code>. Si el desfase sale fuera de la ventana, mueve la voz en fotogramas enteros y vuelve a medir.</li>
</ol>
</div></section>

<section id="cierre"><div class="w">
<h2>Aprendizajes</h2>
<ul class="l">
<li>Las m mandan. Es la prueba más rápida y la que más falla: una boca que sigue el volumen tiene buen ritmo y aun así se nota rara, porque no junta nunca los labios.</li>
<li>El sonido adelantado se nota antes que el retrasado. Al montar, si dudas, mejor que la voz llegue un pelo tarde que pronto.</li>
<li>Medir el desfase con los cambios sílaba a sílaba engaña: las sílabas se repiten cada 0,2 s y el medidor se iba al pico de al lado (salía +270 ms en el clip bueno). Con los niveles, que llevan la pausa entre frases, acierta los cinco.</li>
<li>Para encontrar la boca hay que ignorar los parpadeos: la primera versión del medidor se fue a los ojos.</li>
<li>En el clip rápido, Vera asentía en mitad de la frase y el medidor dio +210 ms de desfase falso: al mover la cabeza se mueve la mancha oscura de la boca. Se arregló dejando el gesto fuera de la frase, que además es la regla de dirección. Un medidor serio tendría que seguir la cara, no una zona fija.</li>
</ul>
<h2 style="margin-top:30px">Qué mejorar</h2>
<ul class="l">
<li>Pendiente de la 17, hecho a medias: la cara ya tiene su prueba (boca y parpadeo). Falta la mano en la carta de ajuste; pasa a la 19, donde un gancho de 1 s suele empezar con una mano.</li>
<li>El contador de sílabas se equivoca en una arriba o abajo (las vocales seguidas, como «res-a», se juntan o se parten). Vale para avisar de prisas, no para contar.</li>
<li>El medidor usa una zona de boca fija: en clips de IA con la cabeza moviéndose habrá que seguir la cara (OpenCV o MediaPipe) antes de medir.</li>
<li>Seguir buscando cómo ver las imágenes de Cloudinary antes de publicar: es la segunda sesión sin poder revisarlas.</li>
<li>La sesión 19 (Reel 9:16) toca vidIQ y Orshot: mirar sus saldos al empezar.</li>
</ul>
<p style="margin-top:24px"><b>Estudio: lidera IA visual</b> (prompts-video y estudio-ia-visual, con Blender como plató, un sintetizador de formantes como voz y OpenCV como medidor), con Creativo y Calidad. Creativo propuso un doblaje comparado, una partitura de visemas o un juego con sonido; ganó el juego, como en la 17, porque el oído se entrena oyendo. Calidad no dejó publicar hasta que el medidor acertara los cinco casos (falló a la primera por la boca y a la segunda por el desfase) y obligó a decir que las imágenes de IA están sin revisar.</p>
<p><b>Propuesta del sábado:</b> mejora de prompts-video con una sección nueva, «Diálogo y labios»: voz primero, sintaxis por modelo, una boca por plano, ventana de sincronía, boca un fotograma por delante, prueba de las m, b y p, qué hacer si el modelo no sincroniza y el medidor. Queda guardada como propuesta en el repositorio.</p>
<p><b>Vídeo de Canva sin lanzar:</b> el plan está listo con el prompt 1 y el fotograma «a». Di «genera el vídeo de la sesión 18» y lo lanzo.</p>
</div></section>

<section id="fuentes"><div class="w">
<h2>Fuentes</h2>
<ul class="l">{"".join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in FUENTES)}</ul>
</div></section>
<footer class="w">IA Visual · Fotos y vídeo · Sesión 18 de 24. Escena, personaje, voz y medidas de elaboración propia; sin personas reales, voces clonadas, marcas ni logos.</footer>
<script>
{{
const D={json.dumps(clips, ensure_ascii=False)};
const C={json.dumps(curvas)};
const OPC=["Bien","Sonido tarde","Sonido antes","Boca de muñeco","Atropellado"];
const v=document.getElementById('v'),lista=document.getElementById('lista'),resp=document.getElementById('resp'),res=document.getElementById('res'),tt=document.getElementById('tt'),pts=document.getElementById('pts');
let cur=0;const hecho={{}};
D.forEach(d=>d.url=URL.createObjectURL(new Blob([Uint8Array.from(atob(d.v),c=>c.charCodeAt(0))],{{type:'video/mp4'}})));
lista.innerHTML=D.map((d,i)=>`<button data-i="${{i}}">Versión ${{i+1}}</button>`).join('');
resp.innerHTML=OPC.map(o=>`<button data-o="${{o}}">${{o}}</button>`).join('');
function marcador(){{const n=Object.keys(hecho).length,ok=Object.values(hecho).filter(x=>x).length;pts.textContent=n?`Aciertos: ${{ok}} de ${{n}} (de 5).`:'';}}
function ver(i){{cur=i;v.src=D[i].url;tt.textContent='Versión '+(i+1);
 lista.querySelectorAll('button').forEach((b,j)=>b.classList.toggle('on',j===i));
 resp.querySelectorAll('button').forEach(b=>b.classList.remove('on'));res.innerHTML='';
 if(i in hecho)contar(i,null);}}
function contar(i,o){{const d=D[i],m=d.m;
 const ok=o===null?hecho[i]:(o===d.t);if(o!==null&&!(i in hecho))hecho[i]=ok;
 res.innerHTML=`<p class="v ${{ok?'ok':'ko'}}">${{ok?'Bien visto':'Era otro'}}: ${{d.t}}</p><p>${{d.d}}</p><p class="nota">Medidor: desfase ${{m.desfase_ms>0?'+':''}}${{m.desfase_ms}} ms · cierres ${{m.cierres_en_habla}} · ${{String(m.silabas_s).replace('.',',')}} sílabas/s · ${{m.veredicto}}</p>`;marcador();}}
lista.addEventListener('click',e=>{{const b=e.target.closest('button');if(b)ver(+b.dataset.i)}});
resp.addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;resp.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));contar(cur,b.dataset.o)}});
ver(0);
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.c).textContent);b.textContent='Copiado'}}catch(e){{b.textContent='Selecciona y copia'}}setTimeout(()=>b.textContent='Copiar',1600)}}));
// Visemas
const VIS=[['a','abierta, dientes de arriba',1,1],['e','media, estirada',.6,1.1],['i','poco abierta, ancha',.32,1.2],['o','redonda',.7,.7],['m b p','labios juntos',0,1]];
document.getElementById('vis').innerHTML=VIS.map(([l,t,a,w])=>{{const rx=26*w,h=2+a*16;return `<div><svg viewBox="0 0 80 50"><ellipse cx="40" cy="25" rx="${{rx}}" ry="${{h}}" fill="#3A0E0C"/>${{a>.5?`<rect x="${{40-rx*.6}}" y="${{25-h+1}}" width="${{rx*1.2}}" height="4" rx="2" fill="#E8E2D6"/>`:''}}<path d="M${{40-rx-3}} 25 Q40 ${{25-h-7}} ${{40+rx+3}} 25" stroke="#A9584A" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M${{40-rx-3}} 25 Q40 ${{25+h+8}} ${{40+rx+3}} 25" stroke="#A9584A" stroke-width="6" fill="none" stroke-linecap="round"/></svg><b>${{l}}</b><div class="nota">${{t}}</div></div>`}}).join('');
// Gráfica
const svg=document.getElementById('graf');let modo='bien';
function draw(){{const W=svg.clientWidth,H=240,p=28,c=C[modo],n=c.boca.length;svg.setAttribute('viewBox',`0 0 ${{W}} ${{H}}`);
 const X=i=>p+i/(n-1)*(W-2*p),Y=v=>H-p-v*(H-2*p);
 const lin=(a,col,wd)=>`<polyline fill="none" stroke="${{col}}" stroke-width="${{wd}}" points="${{a.map((v,i)=>X(i).toFixed(1)+','+Y(Math.min(v,1.1)).toFixed(1)).join(' ')}}"/>`;
 let s='';for(let t=0;t<=4;t++){{const x=p+t/4.5*(W-2*p);s+=`<line x1="${{x}}" x2="${{x}}" y1="${{p-10}}" y2="${{H-p}}" stroke="currentColor" opacity=".12"/><text x="${{x}}" y="${{H-8}}" font-size="12" fill="currentColor" opacity=".6" text-anchor="middle">${{t}} s</text>`}}
 C.m.forEach(t=>{{const x=p+t/4.5*(W-2*p);s+=`<line x1="${{x}}" x2="${{x}}" y1="${{p-6}}" y2="${{H-p}}" stroke="var(--ko)" stroke-dasharray="3 3"/><text x="${{x}}" y="${{p-12}}" font-size="12" fill="var(--ko)" text-anchor="middle">m</text>`}});
 svg.innerHTML=s+lin(c.voz,'var(--cy)',2)+lin(c.boca,'var(--a)',2.5);}}
const ro=new ResizeObserver(draw);ro.observe(svg);
document.querySelectorAll('.tabs button').forEach(b=>b.addEventListener('click',()=>{{modo=b.dataset.g;document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x===b));draw()}}));
}}
</script>
</body>
</html>'''
open(OUT, 'w').write(page)
print('OK', OUT, round(len(page) / 1024), 'KB')
