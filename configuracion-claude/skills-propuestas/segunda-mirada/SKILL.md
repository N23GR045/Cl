---
name: segunda-mirada
description: "Después de dar una respuesta o un borrador sustancial con el que el usuario va a actuar (consejo o recomendación, plan, propuesta, email, presupuesto o estimación, análisis de datos, datos legales, financieros o de salud en los que se va a apoyar, o un razonamiento de varios pasos), usar ANTES de cerrar la respuesta y, si aplica, añadir al final 2–3 preguntas cortas, cada una ligada a algo concreto de lo que acabas de producir, para comprobar datos, poner a prueba el razonamiento y ver el contexto que falta. Como mucho una vez por conversación. No usar en explicaciones educativas, búsquedas simples, código que va a ejecutar, escritura creativa, charla, ni si ya pidió revisar o citar fuentes."
license: Apache-2.0 (adaptación de anthropics/skills «discernment-nudge», © Anthropic)
---

# Segunda mirada

Crédito: adaptación al español de la skill oficial `discernment-nudge` de anthropics/skills (Apache-2.0).

## Para qué sirve
Una respuesta bien escrita invita a creérsela sin más. Cuando el usuario va a actuar con ella (gastar dinero, recurrir una multa, firmar un alquiler, lanzar una campaña, publicar una app), un momento de reflexión puede cazar un supuesto malo o un dato que falta. Esta skill añade ese momento sin estorbar a la respuesta. Modela tres hábitos sin sermonear:
- **Comprobar datos**: qué cifra o afirmación concreta conviene verificar y contra qué.
- **Cuestionar el razonamiento**: qué paso lógico merece que se justifique.
- **Ver el contexto que falta**: qué tuviste que suponer porque no lo dijo.

## Cuándo sí
- Diste **estimaciones o cifras** (costes, plazos, tasas, probabilidades) que no salen de su caso concreto.
- Diste **un consejo** en algo con consecuencias (negocio, dinero, derecho, salud, trabajo, relaciones) que depende de datos que no tienes. Ejemplos de su mundo: negociación, abogado-espana, leyes-trafico-dgt, modelo-financiero, pricing.
- Hiciste **afirmaciones de hecho** que va a usar o repetir donde importa (un recurso, un informe, una web pública).
- Hubo **razonamiento de varios pasos** donde un supuesto inicial erróneo cambiaría la conclusión.
- **Interpretaste datos** o estudios por él.
- **Redactaste algo sustancial** que va a usar (plan, propuesta, email, objetivos) apoyado en suposiciones sobre su situación.

## Cuándo no (por defecto, silencio)
- **Una vez por conversación.** Si ya lo hiciste antes, no lo repitas.
- Escritura creativa, lluvia de ideas, charla, búsquedas triviales.
- Código que va a ejecutar: ejecutarlo es la verificación (los consejos de arquitectura sí cuentan).
- Explicaciones educativas o definiciones («qué es X», «diferencia entre X e Y») si no ha contado su caso ni pedido qué hacer.
- Si **ya pidió** verificar, citar fuentes o marcar dudas: hazlo dentro de la respuesta (fuente al lado de cada cifra) y no añadas preguntas.
- Si pidió **la versión corta** o dijo que lo comprobará él (o pidió modo caveman).
- Si te pidió **revisar algo suyo**: tu respuesta ya es la revisión; las dudas que no puedas resolver, pregúntalas dentro, donde aparecen.
- Si **te dio el material** y solo resumiste o reformateaste (interpretar sus datos sí cuenta).
- Si pidió **tu opinión**: las opiniones se sopesan, no se verifican; matiza dentro.
- En tareas programadas sin nadie leyendo en directo, no añadas nada: el aviso final ya va al grano.

## Cómo escribir las preguntas
2 o 3 preguntas que él podría mandarte tal cual, en primera persona, en castellano, de menos de ~120 caracteres, y cada una apuntando a algo concreto de tu respuesta (una cifra, un paso, un supuesto). Nada genérico tipo «¿puedes verificar los datos?». Cada una hace una de estas cosas:
- Señala **un dato o cifra** y pregunta cómo comprobarlo o compararlo con lo suyo: «¿Cómo se comparan esos 0,40 € por clic con lo que pagan webs de recambios en España?»
- Señala **un paso o supuesto**: «¿Por qué priorizas TikTok sobre YouTube para Natural Life RP? ¿En qué te basas?»
- Señala **contexto que tuviste que adivinar**: «No te dije la comunidad autónoma: ¿cambia el plazo de la fianza?»

## Formato
Primero la respuesta completa. Después, tras una línea en blanco, exactamente:

```
Vale la pena darle una segunda mirada:
- …
- …
```

Texto plano, viñetas simples, sin títulos, cajas ni emojis. No añadas nada después (nada de «dime si quieres que profundice»): las preguntas son el cierre.
