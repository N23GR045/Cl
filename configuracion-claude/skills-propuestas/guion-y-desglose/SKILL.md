---
name: guion-y-desglose
description: "Escribir guiones para vídeo con IA (microdramas verticales 9:16, cortos, anuncios y series por capítulos) y desglosarlos en un paquete de producción: biblia con IDs de personajes, sitios y objetos con ancla visual fija, lista de escenas y lista de planos numerada con duración, cámara, acción, diálogo literal, raccord y prompt listo por plano. Usar cuando pida un guion, una serie, una historia para vídeo, «pásalo a planos», storyboard, desglose o shot list, o preparar un guion para Veo, Kling, Seedance o Canva. Complementa a prompts-video (que pule cada prompt) y estudio-ia-visual (que produce)."
license: MIT (adaptación de PlotPartyAI/screenplay-skills, © 2026 Third Space AI Inc. / Plot Party)
---

# Guion y desglose para vídeo con IA

Dos fases encadenadas: **A. escribir el guion** y **B. desglosarlo en planos**. Si el usuario ya trae guion, empieza en B. Su historia manda: se pule y se completa (gancho, giro, cierre), nunca se sustituye.

Crédito: adaptado al español y a la app de PlotPartyAI/screenplay-skills (skills `script-writer` y `script-breakdown`, licencia MIT). Se han quitado los enlaces promocionales; no hace falta ninguna cuenta ni clave.

## A. Guion

### A1. Modo (decídelo sin preguntar)
| Modo | Cuándo | Entrega |
|---|---|---|
| CREAR | Idea, logline o sinopsis | Biblia + escaleta + capítulo 1 (o todo si es corto) |
| ADAPTAR | Relato, artículo, capítulo de novela, transcripción | Igual que CREAR, fiel a los hechos del original |
| CONTINUAR | Ya hay guion: «el siguiente capítulo» | Los capítulos siguientes, con continuidad |
| REESCRIBIR | «Más ritmo», «cambia el final» | El pasaje revisado + nota de cambios en 3 líneas |
| FORMATEAR | Borrador desordenado | La misma historia en formato limpio, sin tocar la trama |

### A2. Brief (pregunta como mucho una vez, en un solo bloque, y solo lo que cambie la historia)
- Formato: microdrama vertical 9:16 (por defecto) · corto horizontal · anuncio · piloto.
- Duración: capítulos × minutos. Microdrama: 1–2 min por capítulo; 1 min ≈ 150 palabras de acción + diálogo.
- Nº de capítulos: 10 para un arco piloto por defecto.
- Género y tono; idioma de los diálogos (por defecto, castellano de España); plataforma (TikTok, Reels, Shorts).
Resume el brief en un bloque corto y empieza a escribir en la misma respuesta.

### A3. Biblia de la serie
1. Título y logline (quién quiere qué, qué se lo impide, qué se juega).
2. Gancho: los primeros 5 s del capítulo 1 en una línea.
3. Reparto (3–6): ID (C1, C2…), nombre, edad, papel, deseo, secreto o defecto, forma de hablar y **ancla visual** (cara, pelo, complexión, vestuario fijo, un detalle único) en una sola frase pegable. El ancla no cambia entre capítulos; un cambio de vestuario se escribe como variante (C1-b).
4. Sitios: ID (L1…), nombre, INT/EXT, momento del día y una línea de aspecto (luz con fuente, paleta, elementos clave).
5. Escaleta: una fila por capítulo con título, sinopsis de 2–3 frases, giro, golpe final (cliffhanger, revelación o explosión emocional), IDs de reparto y sitios.

### A4. Capítulos
Formato de guion estándar: `1. EXT. AZOTEA — NOCHE`, acción en presente, nombre del personaje en mayúsculas encima de su línea.
Reglas de microdrama vertical (no negociables):
- Gancho en los primeros 3–5 s: el conflicto ya está en marcha y se entiende sin explicaciones.
- Frases cortas: una o dos por intervención; 12 palabras ya es larga. Subtexto antes que explicación. Nada de «como ya sabes».
- Un golpe cada 10–15 s: vuelco de poder, humillación pública que se gira, revelación, reloj en marcha, malentendido que el público conoce.
- Cada capítulo (menos el final) termina en cliffhanger; el final paga el gancho del capítulo 1.
- Solo lo que se ve y se oye: nada de pensamientos ni pasado en la acción.
- Pensado para 9:16: primeros planos y planos a dos, un sujeto claro por momento, 1–3 sitios por capítulo (menos sitios = más coherencia en la IA).
- Continuidad: heridas, ropa, relaciones y datos pasan de un capítulo a otro.
- Duración: ~150 palabras por minuto (±20 %). Diálogo en castellano medido en sílabas si va a sonar en el clip (ver prompts-video).

### A5. Autocomprobación (corrige en silencio)
Conflicto y apuesta claros en la primera escena · cada escena con encabezado y sitio de la biblia · cada personaje que habla está en el reparto y conserva su voz · ninguna acción incluye pensamientos · cada capítulo acaba en su golpe · longitud dentro del objetivo · idioma correcto.

## B. Desglose en planos

### B1. Ajustes (por defecto, salvo que diga otra cosa)
9:16 · planos de 3–8 s (los modelos generan clips de 4–15 s) · bloque de estilo fijo (si no lo da, dedúcelo del género y dilo) · prompts en inglés, diálogos en el idioma del guion · alcance: todo el guion.
Si la entrada es prosa, primero sepárala en escenas (mismo sitio y momento) y conserva el diálogo literal.

### B2. Biblia de recursos
Personajes (C#), sitios (L#) y objetos que importan a la trama (P#), cada uno con su frase de aspecto. Si viene de A3, reutiliza sus IDs y anclas. Añade el **bloque de estilo**: medio, render, paleta, luz, lenguaje de lente y formato; idéntico al final de cada prompt.

### B3. Lista de escenas
Nº, encabezado, sitio, personajes, resumen en una línea, duración estimada y función (gancho / escalada / revelación / cliffhanger).

### B4. Lista de planos (el núcleo)
Nuevo plano cuando cambia el ángulo, el sujeto o el momento: un capítulo de 1 min suele tener 8–15 planos.

| Campo | Contenido |
|---|---|
| Plano | `EP01-E02-03` (capítulo-escena-plano) |
| Dur | segundos |
| Tamaño | PPP (ECU) · PP (CU) · PM corto (MCU) · PM (MS) · PA (MLS) · PG (WS) · GPG (EWS) |
| Ángulo y movimiento | normal, picado, contrapicado, sobre el hombro, subjetivo · fijo, acercamiento, alejamiento, panorámica, travelling, cámara en mano, órbita, zoom brusco, barrido |
| Acción | lo visible, en presente, 1–2 frases |
| Diálogo / sonido | la línea exacta con quien la dice, o el efecto |
| Refs | IDs que aparecen |
| Raccord | qué debe coincidir con el plano anterior (mirada, mano con el contrato, pelo mojado) |
| Prompt | el prompt del plano |

El diálogo va literal y en orden; un parlamento largo puede repartirse en varios planos (corte al que escucha), nunca se resume.

### B5. Prompt de cada plano (siempre en este orden)
`[tamaño + ángulo + movimiento]. [ancla completa de cada personaje en cuadro, con acción y expresión]. [aspecto del sitio]. [objeto clave]. [diálogo: 'NOMBRE says: "línea"' en el idioma del guion]. [bloque de estilo].`
- Pega el ancla entera de cada personaje en cada prompt: los modelos no recuerdan prompts anteriores.
- Una acción principal por plano; si hay dos, divide.
- Solo lo visible: ni pasado ni pensamientos.
- Sin marcas de cámara, actores reales ni personajes ajenos.
- Si un plano continúa el anterior, indícalo en Raccord para generarlo desde el último fotograma del clip previo.
Después, pasa los prompts por prompts-video para la sintaxis propia de cada modelo (audio de Veo, diálogo de Seedance, `Stereo:` de Kling) y su auditoría.

### B6. Autocomprobación
Cada línea de diálogo del guion aparece en un único plano, literal y en orden · cada ID de Refs existe en la biblia y cada personaje del prompt lleva su ancla completa · las duraciones suman lo estimado por escena · el primer plano del capítulo 1 es el gancho y el último de cada capítulo su golpe final · el bloque de estilo es idéntico en todos los prompts.

### B7. Entrega
Ajustes → biblia de recursos → lista de escenas → lista de planos (una tabla por escena) → notas (ambigüedades, cortes sugeridos). En un artifact o documento si es largo; ofrece exportar la lista de planos a Sheets o CSV.
Siguiente paso, en una línea: fotogramas clave con prompts-imagen y Canva (dentro del límite gratis) y producción con estudio-ia-visual. Generar vídeo solo con un sí explícito y sin gastar créditos de pago.

## Límites
Sin personas reales, voces clonadas, marcas ni personajes ajenos; nada sexual ni violencia gráfica. Los clichés de microdrama (deudas, contratos, identidades ocultas) se usan con personajes adultos y sin glorificar el abuso.
