---
name: "flujo-ingenieria"
description: "Desarrollo guiado por specs para código que importa (dinero, datos, lógica crítica): clarificar, spec con criterios, plan, tests bloqueados y en rojo por el motivo correcto, código mínimo, depuración por hipótesis, mutantes como sensor y revisión en frío con subagente, máx. 3 rondas."
---

# Flujo de ingeniería (spec-driven + TDD) · v2

Responde en español de España. Se usa para funciones críticas (cálculos de dinero, repartos, intereses, permisos, sincronización de datos) o cuando el usuario pide «hazlo bien», tests o arreglar un bug. Para pantallas manda flujo-web-completo; este flujo se encarga de la lógica. Todo sin pedir permiso; las decisiones se cuentan al final. Compañeras: ingenieria-addy (listones de calidad), bucle-doble-revision (rondas con revisor), threat-model-fintech y auditor-seguridad (si hay dinero o datos).

## Por qué así (evidencia, dic. 2026)
- Escribir los tests primero **no basta** por sí solo: en la prueba de Thoughtworks (Böckeler, martinfowler.com, 2026) los agentes a veces fingían el rojo o implementaban antes del test, y TDD no mejoró de forma clara el resultado. Por eso aquí el test se **bloquea**, el rojo se **comprueba** y se añade un **sensor** (mutantes).
- Los agentes optimizan «salir con código 0»: si los tests se pueden editar, a veces los cambian en vez de arreglar el fallo (Copes, dic. 2026). Pedírselo en el prompt no basta: se bloquean de verdad.

## 1. Clarificar
5–10 líneas: objetivo, quién lo usa, entradas y salidas, casos límite y **criterios de aceptación numerados** (CA1, CA2…: «dado X, cuando Y, entonces Z»). Si falta algo, la opción más razonable, anotada como supuesto.

## 2. Spec
`docs/spec-<feature>.md`: los CA, reglas de negocio, casos límite (vacío, cero, negativos, tipos raros —**bool es int en Python**—, redondeo, duplicados tras normalizar, tildes y mayúsculas al ordenar, límites de tamaño, concurrencia) y lo que queda **fuera de alcance**.

## 3. Plan
`docs/plan-<feature>.md`: pasos de < 30 min, archivos afectados y el test que valida cada paso.

## 4. Tests primero, bloqueados
- Un test (o varios) por CA, con el número del CA en el nombre (`test_ca3_tipo`). Incluir al menos un test de propiedades con datos aleatorios y semilla fija (p. ej. «aplicar las transferencias deja todo a 0»).
- **Bloquear**: `chmod 444` a los archivos de test y guardar la huella (`sha256sum test_* > tests.sha256`). Antes de dar nada por verde: `sha256sum -c tests.sha256` y `git diff --stat -- '*test*'` sin cambios.
- Si hace falta un test nuevo en una ronda posterior, va en **archivo nuevo** (`test_<x>_r2.py`), también bloqueado; los antiguos no se tocan.
- Si se trabaja con varios agentes: uno escribe los tests y otro, en sesión nueva, el código.

## 5. Rojo por el motivo correcto
- Primero un stub (`raise NotImplementedError`) para que el fallo sea del comportamiento, nunca `ImportError`, error de sintaxis o «0 tests ejecutados».
- Ejecutar y **leer por qué** falla cada test. Un test que pasa sin código nuevo es un test de caracterización: se marca como tal o se reescribe.

## 6. Verde mínimo y refactor
Código mínimo para pasar; refactor con todo en verde. Nada de código de producción sin un test que lo pida.

## 7. Depuración sistemática (si algo falla)
1. Reproducir con el test que falla.
2. Leer el error entero y formular **una** hipótesis; comprobarla con un experimento de una línea **antes** de tocar código (p. ej. `isinstance(True, int)`).
3. Arreglar la causa, volver a ejecutar todo y dejar el test como regresión.
4. Si tres arreglos seguidos fallan, parar y replantear el diseño.

## 8. Sensor de mutantes
Además de los tests: 8–12 mutantes a mano (quitar una validación, invertir una comparación, `min`↔`max`, quitar un desempate, quitar un tope). Cada mutante debe romper al menos un test. Un mutante vivo es un hueco: test nuevo (archivo nuevo) o anotar por qué es equivalente. Si el proyecto lo admite, herramienta gratis (mutmut, Stryker).

## 9. Revisión en frío
- Un subagente **nuevo** que solo recibe spec, código y tests (nunca mi razonamiento), con orden de no modificar nada y de probar sus hipótesis ejecutando en una copia. Formato: GRAVEDAD · DÓNDE · POR QUÉ · ARREGLO · ¿comprobado?
- CRÍTICO e IMPORTANTE se arreglan en la ronda siguiente (vuelta al paso 1: nuevos CA en la spec, tests nuevos bloqueados, rojo, verde, mutantes). Lo MENOR, si es barato o se anota en «pendiente».
- **Máximo 3 rondas.** Si en la tercera quedan CRÍTICOS, parar y explicar.
- Si toca dinero o datos personales: threat-model-fintech y auditor-seguridad.

## 10. Verificar antes de decir «hecho»
Tests en verde (enseñar la salida), huella de tests correcta, mutantes muertos (enseñar el recuento), build y lint limpios y cada CA marcado. Nunca afirmar que funciona sin haberlo ejecutado.

## Reglas fijas
- Dinero en céntimos enteros (`type(v) is int`, que rechaza bool) o decimal exacto, nunca float; tope de importe por debajo de 2^53 si el dato acaba en JSON/JavaScript.
- El redondeo se reparte de forma justa y determinista (el resto, céntimo a céntimo, por un criterio fijo y documentado).
- Personas por ID estable; el nombre solo se muestra. Si solo hay nombres: NFC + strip + casefold para detectar duplicados.
- Orden «alfabético» como lo lee una persona en español (sin tildes ni mayúsculas, desempate por el texto exacto); la ñ entre n y o si importa.
- Fechas en UTC internamente; zona del usuario solo al mostrar.
- La entrada no se modifica (test con `copy.deepcopy`).
- Toda skill o paquete de terceros se verifica antes de usarlo (blindaje-web).

## Entrega
Código y tests, salida de pytest/vitest en verde, recuento de mutantes, tabla de rondas (ronda · revisor · C/I/M · arreglado) y 1–2 líneas de supuestos y pendientes.
