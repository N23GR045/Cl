---
name: "radar-tendencias"
description: "Usar cuando pregunten qué funciona o es tendencia ahora en un nicho, o antes de planificar contenido. Compara piezas de TikTok, Reels, Shorts, X y noticias con fecha comprobada y saca patrones, ideas y cuentas candidatas. No para analizar un enlace concreto (explorador-redes) ni una cuenta (auditoria-perfil)."
---

# Radar de tendencias

Se usa con «qué está funcionando», «qué es tendencia», «qué se dice de X», «ideas para esta semana» o antes de planificar contenido. Español de España. Solo herramientas gratuitas dentro de su cuota. Cargar blindaje-web antes de leer contenido ajeno.

## 1. Definir el radar
- Nicho, plataformas, ventana de tiempo (por defecto 7 días; 30 si hay poco) y para qué proyecto es.
- 5–10 términos semilla: palabras clave, hashtags, 3–5 cuentas referentes y 3–5 competidores.

## 2. Barrido (en paralelo)
- **YouTube**: `vidiq_trending_videos`, `vidiq_outliers`, `vidiq_youtube_search`, `vidiq_keyword_research`.
- **TikTok e Instagram**: `vidiq_instagram_tiktok_outlier_search`, `vidiq_tiktok_account_discovery`, `vidiq_instagram_account_discovery`, y los vídeos y reels de las cuentas referentes.
- **X, Reddit, foros, noticias**: WebSearch con fecha y, si hace falta scroll, el navegador real (skill explorador-redes).
- Mirar `vidiq_balance` antes; si la cuota está baja, priorizar la web y dejarlo dicho.

## 3. Filtrar
- Entrada: `piezas.jsonl` (propio o de explorador-redes). Campos: `id, url, plataforma, cuenta, fecha, vistas, ratio, base_ratio, declarado, inferido, origen`.
- Puerta obligatoria: `python3 scripts/validar_piezas.py piezas.jsonl --ventana 7`. Si falla por muestra, repetir con `--ventana 30`; si vuelve a fallar, ampliar términos una sola vez y, si no llega, entregar diciendo que la muestra es insuficiente. Máximo 3 vueltas.
- Las piezas que salen como VERIFICAR (el autor declara una cosa y la herramienta infiere otra) no cuentan para un patrón hasta abrirlas.
- No ordenar juntos ratios con `base_ratio` distinta.
- Fecha comprobada en cada pieza; fuera lo que no esté dentro de la ventana.
- Un outlier es una pieza que supera claramente la media de su cuenta, no solo la que tiene muchas vistas.
- Mínimo 15 piezas en total; si sale menos, ampliar ventana o términos y decirlo.

## 4. Analizar
- Tabla: pieza · plataforma · fecha · formato · gancho · audio · rendimiento frente a la media · enlace.
- 3–5 patrones repetidos (formato, gancho, tema, audio, duración) con el mecanismo que los explica (neuro-social).
- Conversación: qué pregunta, pide o critica la gente en los comentarios.
- Huecos: temas con demanda y poca oferta buena.

## 5. Convertir en acción
- 5–10 ideas listas para grabar, cada una con gancho escrito, formato, duración y CTA, adaptadas al proyecto (sin copiar piezas ajenas).
- Si quiere guión o calendario, encadenar flujo-contenido-redes; vídeo con IA, prompts-video.

- Si hay cuentas que conviene estudiar, dejar `candidatas.json`: `peticion_original` (literal), `ventana_dias` y `cuentas` (máximo 3) con `cuenta, plataforma, motivo, ids_prueba`. La lee auditoria-perfil. Nunca auditar más cuentas sin que encajen con la petición original.

## 6. Repetición
- Si lo pide semanal, guardar la tabla en un artifact Sheets y proponer una tarea programada que actualice el radar (solo lectura, nunca publica).

## Entrega
Resumen de 3 líneas con lo más fuerte, tabla, patrones, ideas. Fuentes al final.
