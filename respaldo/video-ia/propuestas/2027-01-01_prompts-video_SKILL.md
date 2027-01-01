---
name: "prompts-video"
description: "Director, guionista y montador para vídeo con IA (Veo, Kling, Seedance, Runway, Canva): dramaturgia, plano a plano, continuidad, diálogo en castellano medido en sílabas, sonido y montaje, anuncios de producto, ganchos de 1 s y bucles, auditoría de prompts y generación con Canva si se aprueba."
---

<!-- Basada en la skill «video» de Serge Shima (github.com/smixs/visual-skills, CC BY 4.0, atribución obligatoria). Adaptada al español y a esta app. Versión con las reglas del Laboratorio de Vídeo IA, sesiones 11 a 21, y de IA Visual, sesiones 12 a 15. -->

# Prompts de vídeo

Un plano bonito sin dramaturgia es papel pintado. Primero se dirige (qué cambia en la escena), luego se escribe el prompt. Respuesta en español; el prompt, en inglés (el diálogo, en su idioma).

## 0. Traer las referencias completas
```
git clone --depth 1 https://github.com/smixs/visual-skills /tmp/visual-skills
```
Leer siempre `video/references/dramaturgy.md` y `universal-rules.md`; después **un** archivo de modelo (`veo.md`, `kling.md`, `seedance.md` o `seedance-25.md`); y según la tarea `role-modes.md`, `animatic-keyframes.md`, `patterns-and-genres.md`, `fixes-and-skeletons.md`, `camera-lighting-vocabulary.md` o `retention.md` (piezas de más de 15 s o de varios clips). Si no se puede clonar, seguir lo de abajo y decirlo.

## 1. Elegir modelo (tabla del 25-12-2026: comprobar en la web si ha cambiado)
Orden: 1) qué admite (segundos, fotograma final, fotos de referencia, vídeo de referencia); 2) coste por clip **bueno** = precio × segundos × intentos; 3) la clasificación, solo para desempatar y mirando el margen.

| Necesidad | Modelo |
|---|---|
| Probar gratis, 3–10 s, primer y último fotograma, hasta 6 imágenes | Gemini Omni Flash 1.2 en Google Flow (50 créditos al día; 1 crédito/s a 360p, 3 a 720p) |
| Gratis con fotograma inicial y final, 4/6/8 s | Veo 3.1 Lite en Flow (10 créditos por clip) |
| Generarlo aquí con su cuenta de Canva | MiniMax H3 Max (5–15 s, 768p, hasta 5 planos). Seedance pide plan de pago en su cuenta |
| Varios planos en una generación (3–30 s), referencias de producto, diálogo en español, 4K | Kling 4.0 (de pago) |
| Toma larga (3–45 s) o primer y último fotograma; sin imágenes de referencia | Kling 4.5 Preview (1080p de pago; borrador a 480p gratis para todos según FutureTweets, 24-12-2026: comprobar) |
| Imagen a vídeo de 4–30 s con referencias, 720p–4K o Flash barato | Seedance 2.6 (salió el 16-12-2026; de pago) |
| Muchos planos seguidos (hasta 60 s en beta, 40 planos) | PixVerse V7 (de pago, el más barato por minuto en la comparativa) |
| Muchas referencias, copiar cámara de un vídeo, editar o extender | Seedance 2.5, HappyWan o Muse Video 2 (de pago) |
| Anuncios y control fino | Runway |

Ya no contar con: Sora (API cerrada el 24-9-2026) ni Veo 3.1 Fast y Quality en Flow (retirados el 5-12-2026). Omni no edita ni alarga material subido por el usuario en el Espacio Económico Europeo (dato de Morphic, revisar).

**Carta de ajuste**: antes de comprometerse con un modelo, la misma prueba en todos, 3 intentos cada uno, 1 punto por comprobación: permanencia (algo se tapa y reaparece igual), física, texto, cuenta de objetos, cámara (quieta, se mueve, para) y sonido. Fotogramas y prompts en `respaldo/ia-visual/img/s15-*` del repo N23GR045/cl.

## 2. Dirigir la escena
- **Fórmula**: quién quiere qué, qué se lo impide, qué cambia al final, imagen final.
- **Tres detalles por plano**: presión del entorno + microacción física + motivo de sonido o visual.
- **Cámara que responde**: primero se ve el cambio, 0,25 s después se mueve la cámara, y acaba quieta.
- **Cámara motivada**: se mueve porque algo la empuja (seguir, revelar, acercarse a la emoción). Un movimiento por plano.
- **Duración honesta**: 1 acción por cada 2–3 s.
- **Diálogo en castellano**: se mide en sílabas que suenan, con sinalefas («rro‿es» es un golpe): 4–4,5 síl/s si es calmado o mayor, 5,5 normal, 6,5 discusión. Si no cabe, se corta la línea; nunca se pide «más rápido». Primero el gesto, luego la frase. Variedad con nombre: «Castilian Spanish from Spain, peninsular accent». Una boca por plano; revisar la vocal tónica y la primera p, b o m.
- **Ancla de identidad**: el bloque de personaje, vestuario, luz y estilo se repite literal en cada clip.

## 3. Esqueleto del prompt
`[plano y lente] + [sujeto con ancla] + [acción con inicio y final] + [movimiento de cámara] + [luz con fuente] + [sonido] + [estilo y grano]`. Lo importante, al principio. Nada de «cinematic masterpiece». Sintaxis de audio del modelo: Veo `Audio:` `SFX:` `Says:`; Seedance 2.5 música en `( )`, efectos en `< >`, diálogo en `{ }`; Kling 4.0 frase final `Stereo: …` y voces con `[Personaje: voz]: "…"`.

## 4. Sonido y montaje
- **Si hay voz, la voz manda**: se genera y se mide antes de montar (duración real de cada frase), y cada bloque dura un número entero de tiempos que la contiene con 0,25 s de aire. La frase entra 4–6 fotogramas después del cambio visual. Nunca se estira la imagen a ojo.
- **Silencio con nombre antes del cierre o del título**: 1,3–2 tiempos sin nada (ni cama); el golpe siguiente suena más fuerte sin subir el volumen.
- **Una cama por escena**: un solo ambiente que pasa por debajo de todos los clips; el ambiente nativo de cada clip, bajo o fuera. Pegar clips con su audio nativo hace que se oigan los cortes.
- **Del audio nativo, solo lo pegado a la imagen**: voz, golpes, pasos. La música va en montaje.
- **«no background music, no subtitles»** siempre. En Kling no basta (devuelve audio y a veces música igual): separar o quitar la pista.
- **Colas de 0,5 s** delante y detrás de cada plano para poder hacer J-cut (la voz entra antes que la cara) y L-cut (sigue sobre el plano siguiente).
- **Arco sonoro por bloque** (`retention.md` §6): sentimiento, diegético o no, al menos un evento, y un cambio en la frontera. Prueba: intercambiar el sonido de dos bloques vecinos; si no se rompe nada, no hay contraste.
- **Rejilla de tempo que case con los fps**: 60/BPM × fps debe dar fotogramas enteros (24 fps: 60, 72, 80, 90, 96, 120 BPM…); si no, cortar en tiempos pares. Mejor si el tempo sale de un sonido del mundo (un goteo, un intermitente).
- **El ritmo pesa el 10 %** (Murch): primero emoción e historia, luego el compás.
- **Golpes después del corte**: un impacto suena unos fotogramas después de entrar el plano, no en el corte exacto.
- **Mezcla**: música 8–10 dB por debajo de la voz con rampas cortas; entrega a −16 LUFS y −1,5 dBTP; revisar con espectrograma.
- **Música con licencia clara**: nada de canciones en tendencia ni descargas gratuitas sin derecho comercial; mejor música propia o generada con licencia.
- **Estéreo coherente con el eje**: lo que suena a la izquierda está a la izquierda en todos los planos.

## 5. Producto, transformaciones, gancho y bucle
- **Transformación con frente**: un borde que avanza y deja detrás el material nuevo. Se describe el recorrido (de dónde a dónde), nunca «transforms into».
- **Producto**: el plano 1 crea una falta y el producto la resuelve dentro del mismo cuadro. Referencias: frontal, lateral y detalle, cada una con un papel y una exclusión.
- **Objeto oscuro sobre fondo oscuro**: luces de canto o una luz propia para el objeto, antes que subir la exposición.
- **Texto, lema, marca y datos**: en el montaje. Solo se genera un rótulo si está en el fotograma inicial y en el final. En el prompt: «no text, no subtitles, no letters».
- **Zona segura 9:16** (lienzo de 1280 de alto): libres los 200 px de arriba y los 380 de abajo; título arriba de la franja central, subtítulos justo encima de los 380 de abajo, y el aviso de IA dentro de la franja, no debajo.
- **Recreación, dicha en pantalla**: si se enseña algo que no existe (juego, servidor, producto, avería) se escribe «Recreación en 3D» o «Imagen generada»; nada de juego falso ni promesas que el producto no cumple.
- **Un plano intercambiable**: en toda pieza de marca se deja un plano de 3–4 s que se puede cambiar por material real del usuario sin tocar el resto (mismo encuadre, misma duración, mismo sonido).
- **Gancho orgánico**: el fotograma 0 enseña algo que ya se mueve y abre una pregunta que se puede decir en una frase. Objeto protagonista con un 40 % del ancho o más. Sin logo, saludo ni plano de situación en el primer segundo. Nunca la respuesta como gancho.
- **Primer sonido antes de 0,1 s**, pegado a un golpe visible y uno o dos fotogramas después del corte.
- **Texto del gancho**: una línea de 7 palabras como máximo, en voz de persona («otra vez se me ha caído»), desde el fotograma 0 y fuera del objeto.
- **Comparar ganchos**: mismo cuerpo, misma acción y misma luz; solo cambia la cámara. Se miran 1 s a tamaño móvil y se pregunta qué ha pasado.
- **Bucle**: esconder la costura en un corte con la acción a medias (algo cae en el último plano y sigue cayendo en el primero). El movimiento debe ir a la misma velocidad a ambos lados y sin fotograma repetido. El sonido se escribe en circular: las colas del final entran en el principio.
- **Planos de menos de 3 s**: generar 3 s o más y recortar. Tirar los primeros 0,3–0,5 s si el modelo arranca despacio.

## 5 bis. Explicativos (sesión 18)
- **Una pregunta que el espectador ya se hace** como gancho (≤ 7 palabras), y la respuesta en forma de comparación: **mismo encuadre, misma luz, misma duración; solo cambia la variable** (el color del humo, el sonido, el testigo).
- **Veredicto en semáforo** por caso: verde «normal», ámbar «revísalo pronto», rojo «para / al taller ya». Pastilla con color y palabra (no solo color, por daltonismo).
- **Datos con fuente** y sin cifras que las fuentes no dan; aviso de seguridad en pantalla cuando el caso lo pide.
- **Hacer dos cortes**: el completo (20–30 s) y uno de 10–15 s, un caso cada 2–3 s. En los Shorts en español que más superan su media, los explicativos de averías duran 11–31 s.
- **Presentador sin boca** (mascota con ojos): voz en off, nunca labios; expresa con ojos, saltos y giros.

## 6. Flujo de producción
1. Fotogramas clave con prompts-imagen (barato) y aprobarlos.
   Del panel al clip: usar el panel como fotograma inicial (o dos seguidos como inicio y final) y escribir solo el movimiento que los une; no volver a describir con palabras lo que ya enseña la imagen.
2. Animatic con previs (Blender) y sonido guía medido antes de generar.
3. Animar el que funcione (imagen a vídeo), primero en calidad de borrador.
4. Montar los clips (Picsart Media Studio: concat y export), cama de sonido, música y textos.
5. Revisar primer, medio y último fotograma, manos, caras, texto, audio y costuras de sonido en los cortes. Si es un bucle, ver tres vueltas seguidas.
6. Auditar el clip antes de entregarlo (sección 6 bis).

## 6 bis. Auditar el clip generado (sesión 21)
Medir, mirar, arreglar y volver a medir. La máquina encuentra; el ojo decide si es fallo, contenido o intención, y lo aceptado se apunta (`--aceptar`) para no volver a tocarlo.
- **Auditor gratis** (`respaldo/video-ia/media/s21_auditor.py` del repo N23GR045/cl: ffmpeg + OpenCV + numpy, a 180×320): parpadeo (brillo menos su mediana móvil de 9 > 3 niveles), congelado (≥ 3 imágenes iguales en un plano que se movía) + salto, inventado (imagen entre dos vecinas muy distintas: fundido o derretido), negro, escalón de color sin corte (a*/b* en Lab > 3), cadencia falsa (distintas/s < 70 % del fps), audio (LUFS, pico real y recortes **canal a canal**: mezclar a mono inventa recortes) y costura de bucle.
- **A ojo** (el auditor no lo ve): deriva de identidad (principio, mitad y final contra la referencia), texto y logotipos inventados, manos, música colada.
- **Arreglo dirigido, solo en los fotogramas señalados** (`s21_arreglar.py`), en este orden: audio y negros → congelados e inventados → color → parpadeo. Audio: adeclip + loudnorm −14 LUFS + limitador con pico ≤ −1,5 dBTP. Negro y congelado: intermedias por flujo óptico, con máscara de lo que no se mueve para no deformar rótulos. Inventado: repetir la imagen buena del mismo plano. Color: igualar media y contraste en Lab al plano sano de antes y de después. Parpadeo: ganancia por canal hasta las vecinas sanas. Nunca un filtro a todo el vídeo: aplasta lo que es contenido (el humo que respira).
- **Lo perdido no se recupera**: un congelado tapado con flujo óptico se ve fluido, pero no es el original (27,6 dB en el banco). Para entregar, se regenera el tramo con primer y último fotograma (Veo 3.1 Lite en Flow, gratis; Kling 4.5 Preview).
- **Cláusulas antifallo** en el prompt: «continuous motion for the whole shot, no pauses», «constant exposure, one steady light source, no flicker», «constant color», colores en hex, «hard cut» cuando cambia el plano (nunca «turns blue and then black» en el mismo plano), «no background music» repetido al final. Campo negativo de Kling: freeze frame, stutter, flicker, brightness pulsing, color shift, frame blending, ghosting, morphing, camera drift.
- La sonoridad es un fallo invisible: entregar a unos −14 LUFS para redes.

## 7. Generar con Canva (solo con aprobación)
`get-video-production-guide` (guía `generic`, motor `h3max`, que es el disponible en su plan; si `generate-image` falla, hacer los fotogramas en Blender; el 01-01-2027 volvió a funcionar y devuelve una vista pequeña: el original se abre en Canva) → `create-video` con brief, storyboard por milisegundos, referencias y audio. Antes de la primera generación de la conversación se avisa de que puede gastar gran parte del límite de IA del mes y se espera un sí explícito; cada vídeo nuevo necesita su propio sí. En tareas programadas se deja el storyboard listo y no se genera.

## Formatos de salida
A) prompt único · B) varios clips con bloque de continuidad · C) storyboard en tabla (tiempo, plano, función, acción, cámara, luz, sonido, emoción, tipo de corte) · D) auditoría de un prompt (qué funciona, qué rompe, qué falta, riesgos, sintaxis del modelo, dónde se va el espectador, versión mejor) · H) informe de auditoría del clip (aviso, fotograma, qué es al mirarlo, veredicto, arreglo) · E) tratamiento de director · F) JSON para Veo · G) tabla de arco sonoro por bloque.

## Límites
Nada de personas reales, voces clonadas de nadie, personajes o marcas ajenas, ni contenido sexual o violento gráfico. Se etiqueta como IA donde la ley o la plataforma lo piden y se apunta en créditos.