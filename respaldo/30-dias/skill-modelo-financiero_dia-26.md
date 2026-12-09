---
name: "modelo-financiero"
description: "Modelo financiero honesto para apps, webs, servidores o campañas propias (gratis o de pago): coste por usuario y techo del plan gratis, modelo mensual con 3 escenarios, impacto de una brecha y business case con puerta de seguridad, separando datos con fuente de hipótesis. Usar al pedir unit economics, costes, proyección a 12 meses, si sale rentable, cuánto cuesta escalar o si merece la pena una campaña."
---

# Modelo financiero

Se usa cuando haya que poner números a un proyecto propio: cuánto cuesta, cuándo deja de ser gratis, qué pasa si crece, cuánto cuesta un fallo de seguridad y si una campaña compensa. Nace de los días 22–25 del Entrenamiento 30 días (caso Reparto de Deudas). Funciona igual para apps gratuitas que para productos con ingresos.

## Reglas que no se negocian
- **Ni una cifra sin fuente o sin etiqueta.** Cada número es `DATO` (con enlace y fecha de consulta) o `HIPÓTESIS` (con por qué se eligió y el rango razonable). Nunca se mezcla en la misma celda.
- **Las cuentas se hacen con código o con fórmulas**, nunca de cabeza. En Sheets, las fórmulas leen de la hoja Supuestos; ninguna celda de cálculo lleva un número escrito a mano.
- **Precios siempre buscados el día del modelo** (Supabase, GitHub Actions, Play Console, PostHog, Sentry, Vercel, Netlify…). Los planes cambian; un precio de memoria es una hipótesis.
- **Gratis primero:** se busca el techo del plan gratuito antes de hablar de planes de pago. Nunca se recomienda comprar ni subir de plan; se dice en qué mes haría falta y cuánto costaría.
- **Ética:** sin ingresos inventados, sin conversiones sacadas de la manga, sin escasez falsa. Si no hay datos de precio o conversión, no se modelan ingresos: se dice.

## Elegir la métrica que manda
| Tipo de proyecto | Métrica principal | No usar como principal |
|---|---|---|
| App o web gratis (sin ingresos) | Coste por usuario activo al mes y mes en que se cruza el techo gratis | LTV/CAC, ROI |
| Producto con ingresos | Margen por usuario, LTV/CAC, meses de recuperación del CAC | Solo ingresos totales |
| Campaña sin presupuesto | Horas por usuario conseguido y personas expuestas a riesgo | ROI en euros |
| Servidor o comunidad (p. ej. FiveM) | Coste fijo al mes ÷ jugadores activos, plazas llenas | Ingresos por donaciones sin datos |

## Flujo (5 pasos, en este orden)

### 1. Coste por usuario y techo gratis (unit economics)
- Lista cada servicio con su plan gratis: límite, unidad y fuente.
- Para cada límite calcula cuántos usuarios activos caben: `techo = límite ÷ (consumo por usuario × % de usuarios que lo usan)`.
- **El techo real es el más bajo**, no el más llamativo. Ejemplo comprobado: en Supabase Free manda el egress (5 GB) y no los 50.000 MAU: 5 GB ÷ (5 MB × 30 % con sync) ≈ 3.413 activos.
- Anota el riesgo operativo del plan gratis (p. ej. Supabase Free pausa tras 7 días sin actividad).

### 2. Modelo a 12 meses con 3 escenarios
- Escenarios Conservador / Base / Optimista con descargas iniciales, crecimiento mensual y retención **con fuente** (p. ej. retención día 30 de fintech: mediana 7 %, buenas 10–15 %).
- Mes a mes: instalaciones, activos, uso del techo gratis (%), coste.
- Los tres escenarios se calculan a la vez en una hoja aparte (no solo el elegido en un desplegable) y se marca **el mes en que algo cambia de estado** (gratis → de pago, límite al 80 %).
- Sensibilidad: repite el techo con la variable más dudosa ×4 (5 MB → 20 MB) y di cuánto se mueve.

### 3. Impacto de una brecha
- Personas expuestas por escenario = activos × multiplicador de terceros (en apps de deudas, cada usuario nombra a gente que nunca instaló la app; ej. ×3,5).
- Severidad con la metodología ENISA y obligaciones RGPD (art. 33: AEPD en 72 h; art. 34: comunicar a afectados si el riesgo es alto). Se cita la fuente oficial; para dudas legales, skill abogado-espana.
- Horas de respuesta del dueño y palancas que bajan el impacto (borrar datos de inactivos, guardar menos en servidor). Si los logs del plan gratis duran poco, se cuenta a todos como expuestos.

### 4. Business case de campaña
- Compara 2–3 opciones (orgánica, SEO, pagada…) por coste en euros **y** en horas, usuarios esperados por escenario y personas expuestas.
- El coste de seguridad va **dentro** del caso como puerta previa (qué debe estar cerrado antes de lanzar), no como anexo.
- Puntúa con matriz (estudio-agentes) y, si dos opciones casi empatan, decide con **criterios de parada** por fechas (semana 4, 8, 12) y no por la nota.

### 5. Revisión y entrega
- Tabla final de **cifras sin fuente**: cada hipótesis, su valor, su rango y qué la confirmaría (dato real futuro).
- Control de calidad: recalcula en Python 2–3 cifras clave y compáralas con la hoja; revisa que no haya números escritos a mano en celdas de cálculo.
- Formato: tablas y modelos → Sheets (hojas Modelo, Escenarios, Supuestos, Precios, Notas); business case → Docs; panel final → Dashboard.
- Cierra con veredicto de una línea, 3 aprendizajes y la siguiente decisión con su fecha.

## Comprobación rápida (Python)
```python
def techo(limite_gb, mb_por_usuario, pct_uso):
    return limite_gb * 1024 / (mb_por_usuario * pct_uso)

assert round(techo(5, 5, 0.30)) == 3413   # día 23: techo de Supabase Free
assert round(techo(5, 20, 0.30)) == 853   # sensibilidad ×4
```

## Errores que este flujo evita
- Usar LTV/CAC en una app que no cobra.
- Tomar el límite más vistoso (MAU) en vez del más estrecho (egress).
- Proyectar solo totales anuales y no ver el mes en que se paga.
- Contar solo a los usuarios en una brecha y olvidar a los terceros nombrados.
- Meter el coste de seguridad como anexo en vez de como puerta.
- Mezclar hipótesis con datos en la misma tabla.

## Skills con las que se encadena
estudio-agentes (matriz), busqueda-pro y blindaje-web (precios y fuentes externas), auditor-seguridad y threat-model-fintech (brecha), abogado-espana (obligaciones), dataviz (gráficos), control-calidad (revisión final).
