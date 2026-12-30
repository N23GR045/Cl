---
name: dinero-en-centimos
description: Repartir, sumar o redondear dinero en código sin perder ni inventar céntimos (gastos compartidos, nóminas, facturas, comisiones, propinas, Reparto de Deudas): enteros en céntimos, método del resto mayor, desempate justo con historial, reembolsos simétricos, tests de propiedades y port exacto a JavaScript con BigInt. Usar siempre que un importe se divida entre personas, partidas o plazos.
---

# Dinero en céntimos

Para cualquier código que divida un importe: gastos de grupo, nóminas, cuotas, IVA por línea, propinas. Trabaja con `flujo-ingenieria` (spec → tests → código) y deja que `auditor-seguridad` revise si guarda datos reales.

## Reglas que nadie puede saltarse
1. **Solo enteros de céntimos.** Nunca float. Comprueba el tipo de forma estricta (`type(v) is int`), porque bool y float se cuelan con `isinstance`.
2. **Reparte con el método del resto mayor (Hamilton).** Cada parte es `divmod(total·w, W)`. Los céntimos que faltan van a los restos más grandes. Así se cumplen dos cosas: la suma da exactamente el total y nadie se aparta más de 1 céntimo de su parte exacta.
3. **El desempate nunca es «el primero de la lista».** Con esa regla el céntimo le toca siempre a la misma persona. En su lugar:
   - Si hay historial, el céntimo va a quien menos extras lleva. En repartos a partes iguales, la diferencia entre quien más y quien menos lleva no pasa de 1 céntimo.
   - Si no hay historial, ordena por `SHA-256(id_gasto + nombre normalizado)`. Es determinista pero cambia en cada gasto.
   - Con pesos distintos manda el resto mayor y no hay cota. Dilo en la spec.
4. **Reembolsos simétricos.** `repartir(−t) = −repartir(t)`. El extra lleva signo: en una devolución, el céntimo de más vuelve a quien más extras ha pagado, así que el historial se invierte.
5. **Guarda el reparto ya calculado**, no solo los pesos. Los saldos se calculan con las partes guardadas, para que el balance nunca se aparte de lo que vio el usuario. Al leerlas, valida cada gasto: id único, que las partes sumen el total, el signo y los topes.
6. **Topes y portabilidad.** Usa |importe| ≤ 10^11 céntimos. En JavaScript, `total·peso` pasa de 2^53, así que usa BigInt en divmod y en las sumas, y conviértelo a Number solo al final.
7. **Nombres portables.** Normaliza con NFC, trim y minúsculas (`lower`, no `casefold`, que JS no tiene). Rechaza los caracteres de las categorías Cc, Cf, Cs, Cn y Co, menos ZWJ y ZWNJ. Detecta duplicados con la forma normalizada.

## Tests mínimos
- Propiedades (Hypothesis o fast-check): suma exacta, cuota, determinismo con la entrada en cualquier orden, simetría y justicia del historial con signo mixto.
- Números grandes (total cerca de 10^11 y pesos cerca de 10^6). Así muere el mutante «float».
- **Paradoja de Alabama**: documéntala con un test. Subir el total 1 céntimo puede bajar la parte de alguien en 1 céntimo. Es aceptable, siempre que esté escrito.
- **Vectores dorados** en JSON, generados en un lenguaje y comprobados en el otro, que incluyan historial y reembolsos.
- Sensor de mutantes. El script valida todos los textos **antes** de tocar el archivo y lo restaura en `finally`. Si no, un fallo a medias deja el código mutado. Esto pasó de verdad en la sesión 8.

## Disciplina
- Bloquea los tests con sha256 antes de escribir el código. Un test solo se toca por un cambio de spec, y ese cambio se apunta en la spec.
- Que los tests pasen a la primera no prueba que el código sea correcto: haz siempre una revisión en frío con un revisor sin contexto.
