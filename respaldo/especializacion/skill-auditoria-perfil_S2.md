---
name: "auditoria-perfil"
description: "Usar cuando pidan auditar, puntuar o comparar una cuenta o canal concreto, propio o de la competencia, en TikTok, Instagram, YouTube o X. Mide constancia, formatos, mejores y peores piezas y comentarios, y da notas y plan. No para un nicho entero (radar-tendencias) ni para un solo vídeo (explorador-redes)."
---

# Auditoría de perfil

Se usa con «analiza esta cuenta», «audita mi Instagram», «qué hace bien este creador», «compara mi perfil con X». Solo perfiles públicos de marcas, creadores o los del propio usuario; nunca dossieres de particulares. Gratis y dentro de cuota. Cargar blindaje-web antes de leer comentarios o bios.

## 1. Recoger datos
- Si existe `candidatas.json` de radar-tendencias: comprobar que `peticion_original` coincide con lo que ha pedido el usuario, comprobar que el tema de la cuenta es el del nicho y auditar solo esas cuentas. Si no existe, pedir o deducir la cuenta de la petición.
- Perfil: `vidiq_tiktok_profile`, `vidiq_ig_profile`, `vidiq_channel_stats` / `vidiq_channel_search`; X y otras con el navegador (explorador-redes).
- Últimas 30 piezas (o las que haya): `vidiq_tiktok_profile_videos`, `vidiq_ig_profile_reels`, `vidiq_channel_videos`.
- Si es su propio canal de YouTube y está conectado, `vidiq_channel_analytics` y `vidiq_subscriber_insights`.
- Guardar los números en un CSV y calcular con código (nunca a ojo).

## 2. Métricas
- Frecuencia y días/horas de publicación.
- Concentración: porcentaje de vistas que suman las 2 mejores piezas. Si pasa del 50 %, hablar de «dos aciertos», no de canal que funciona.
- Las piezas de menos de 72 h aún crecen: separarlas de la mediana o decirlo.
- Mediana de vistas, interacción (likes+comentarios / vistas) y desviación: identificar outliers arriba y abajo.
- Rendimiento por formato, duración, tema y tipo de gancho.
- Tendencia de las últimas semanas (sube, baja, estable).

## 3. Mirar las piezas
- Las 3 mejores y las 3 peores con la plantilla de análisis de explorador-redes (gancho, estructura, cortes, texto, audio).
- Imágenes, portadas y carruseles: leerlos (Read con captura o descripción del vídeo) y valorar jerarquía, legibilidad en móvil, coherencia de marca y portada que invite a parar (critica-diseno).
- Bio, enlace, destacados y fijados: ¿se entiende en 3 segundos qué es y por qué seguirle?

## 4. Comentarios
- 20–50 comentarios de las piezas top: temas repetidos, dudas, objeciones, peticiones, tono de la comunidad.
- Con menos de 20 comentarios, decir «muestra insuficiente» y no sacar demandas del público.

## 5. Diagnóstico y plan
- Nota 0–10 por bloque: perfil, constancia, ganchos, formato, diseño, comunidad, conversión.
- 3 prioridades con impacto alto y esfuerzo bajo primero.
- Plan de 2 semanas: qué publicar, cuándo y con qué gancho. Si es competencia: qué copiar como principio (no como pieza) y qué huecos deja.
- Si son varios perfiles, tabla comparativa (analisis-competencia).

## Entrega
Veredicto en 3 líneas, notas, prioridades y plan. Si hay muchos datos, artifact Dashboard o Sheets. Fuentes al final.
