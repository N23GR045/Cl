---
name: "flujo-motion"
description: "Flujo para animación y motion: scroll cinematográfico, intros, microinteracciones, transiciones, 3D o vídeo con Remotion, a 60 fps y con reduced-motion diseñado."
---

# Flujo de motion

Se usa cuando la animación es parte importante del encargo: una landing con scroll cinematográfico, una intro, transiciones entre pantallas, microinteracciones, una escena 3D o un vídeo con Remotion. Si es una web o app normal con alguna animación, manda flujo-web-completo y esta skill solo aporta las reglas de motion. Todo se hace sin pedir permiso y las decisiones se cuentan al final.

## Estándar mínimo de motion (siempre, aunque sea algo muy sencillo)
El usuario quiere que cinemáticas, animaciones, transiciones y efectos salgan pulidos y listos para usar en TODO lo que se cree, incluso en una página o app mínima. Nunca se entrega movimiento "de prueba", a medias o por defecto. Kit base que lleva cualquier entregable visual:
- **Tokens de movimiento** en variables CSS: `--ease-out: cubic-bezier(0.23,1,0.32,1)`, `--ease-in-out: cubic-bezier(0.77,0,0.175,1)`, `--ease-drawer: cubic-bezier(0.32,0.72,0,1)`, duraciones `--dur-press: 140ms`, `--dur-ui: 200ms`, `--dur-panel: 320ms`, `--dur-scene: 600ms`.
- **Entrada de la página orquestada** con coreografia-motion: un protagonista, apoyo con desfases irregulares, decoración solo con fundido, total ≤ 700 ms y nunca bloqueando la interacción.
- **Feedback de pulsación** en todo lo pulsable (`scale(0.97)` en `:active`), hover solo en `(hover: hover) and (pointer: fine)`.
- **Overlays con origen correcto**: popovers y menús desde su disparador, modales centrados, sheets desde abajo con la curva drawer; salida más rápida que la entrada.
- **Cambios de vista o estado con transición**: View Transitions (o crossfade con 8 px de desplazamiento y blur ligero) entre pantallas; listas que se reordenan sin saltos; estados de carga con skeleton y aparición suave del contenido.
- **Revelado al hacer scroll** con IntersectionObserver o `animation-timeline: view()` (dentro de `@supports`), una sola vez y sutil.
- **reduced-motion diseñado**: fundidos cortos, sin desplazamientos, todo visible.
- **60 fps**: solo transform y opacity, will-change temporal, nada de eventos de scroll.

Lo frecuente o de teclado no se "decora": su pulido es la respuesta inmediata y nítida (feedback instantáneo, sin animación de apertura), no más efectos. Antes de entregar, siempre: revision-animaciones con veredicto Aprobar y capturas en varios momentos de la animación con ojos-visuales.

## Doctrina (no negociable)
- Primero la jerarquía estática: la página tiene que funcionar quieta. Solo se anima para aclarar un estado o contar algo.
- La versión con reduced-motion se diseña, no se apaga: fundidos cortos, sin desplazamientos ni parallax, y todo el contenido visible.
- 60 fps en móvil o no está terminado.
- Una sola idea de movimiento por sección. Nada de mezclar efectos sin control.

## 1. Brief
Qué historia cuenta la escena, en una frase. Si no se puede decir en una frase, la animación todavía no tiene sentido.

## 2. Dirección
- Escribir un guion de beats antes del código: momento, qué se mueve, duración y qué elemento lidera.
- Definir el **elemento firma** del movimiento: el gesto que se repite y hace reconocible la pieza.
- Usar frontend-design y ui-ux-pro-max (incluye presets de GSAP) para la dirección visual.
- Antes de animar nada, pasar el marco de decisión de **emil-design-eng**: ¿cuántas veces se verá?, ¿para qué sirve?, ¿qué easing y qué duración? Lo frecuente o de teclado no se anima.
- Si se mueven varios elementos a la vez, usar **coreografia-motion**: reparto de papeles (protagonista, apoyo, decoración, estático), relación entre cada par y la tabla de línea de tiempo antes del código.

## 3. Elegir la capa
| Caso | Herramienta |
|---|---|
| HTML suelto o landing | CSS para lo simple; GSAP + ScrollTrigger + Lenis para el scroll cinematográfico |
| React o Next.js | Motion (antes Framer Motion): layoutId, AnimatePresence, useScroll; transiciones entre rutas o estados con **view-transitions-react** |
| Arrastres, swipes, sheets o drawers | **gestos** (seguir 1:1 con el dedo, soltar con spring según la velocidad; Vaul para bottom sheets) |
| 3D | Three.js o React Three Fiber, con fallback estático |
| Vídeo | Remotion: cargar video-making y remotion-best-practices; video si es producción con IA |

## 4. Construir con reglas anti-genéricas
- Nunca usar `power3.out` + 0,6 s + stagger de 0,08 s como valor por defecto para todo.
- La duración depende de la distancia y del peso: 150–250 ms para un elemento pequeño y 400–700 ms para cambios de pantalla.
- Un elemento lidera y el resto reacciona con desfases irregulares.
- Casi todo el texto entra con un corte o un fundido. La máquina de escribir se reserva para lo que de verdad se teclea.
- Las pausas no se congelan: la cámara deriva un poco y el plano nunca se queda muerto.
- Solo se animan `transform` y `opacity`. `will-change` solo mientras dura la animación. Nada de animar width, height, top o left.
- Scroll: nada de scroll-jacking que impida leer o volver atrás. El contenido es legible aunque el JS falle.
- Pulir las microinteracciones con make-interfaces-feel-better y emil-design-eng (curvas `cubic-bezier(0.23, 1, 0.32, 1)` para entradas, `cubic-bezier(0.77, 0, 0.175, 1)` para movimiento en pantalla, transitions o springs en lo interrumpible, salida más rápida que la entrada).

## 5. Verificar
- ojos-visuales: capturas a 390 (iPhone), 768 y 1440 px en varios momentos de la animación (inicio, mitad y final del scroll), y también con reduced-motion activado.
- Revisar la consola y que no haya saltos de layout (CLS) al cargar.

## 6. Auditar
- **revision-animaciones**: tabla Antes/Después/Por qué y veredicto Bloquear o Aprobar. No se entrega con «Bloquear».
- **ui-pulido** (módulo de rendimiento de animación): nada de animar desde eventos de scroll, blur ≤ 8 px, will-change temporal, mediciones agrupadas (FLIP).
- 60 fps: solo transform y opacity, sin lecturas de layout dentro de los bucles y con requestAnimationFrame o el ticker de GSAP.
- Accesibilidad: la ruta con `prefers-reduced-motion` diseñada y probada, nada que parpadee más de 3 veces por segundo, foco visible y contraste AA durante y después de la animación.
- Peso: librerías cargadas solo donde hacen falta y modelos 3D comprimidos.

## 7. Revisión final
¿Los primeros 3 segundos pararian tu propio pulgar en el scroll? Si no, se refuerza el primer beat antes de entregar.

## Recetario probado (CINEMA//MOTION LAB)
Antes de inventar una técnica, se parte de estas recetas, que ya están probadas en navegador real:
- Profundidad: parallax con lerp y IntersectionObserver; scroll-driven animations nativas (`animation-timeline: view()` dentro de `@supports`); dolly zoom cambiando `perspective` con el sujeto fijo.
- Foco: desenfoque del resto con `:has()` y también con `:focus-visible`.
- Física: easings con nombre (seda, resorte, piedra, látigo y gelatina con `linear()`), anticipación con WAAPI y arrastre con inercia, fricción por milisegundo y teclado.
- Montaje: match cut con FLIP, whip pan con blur solo a mitad del barrido, wipe e iris con `clip-path`, View Transitions pasando el `view-transition-name` de un elemento a otro y morph SVG con las mismas instrucciones en las dos rutas.
- Materiales: vidrio con `backdrop-filter`, grano SVG con `steps()`, texto líquido con `feDisplacementMap` y partículas en canvas retina que se pausan fuera de pantalla.
- Coreografía: timeline maestra de GSAP con desfases distintos, onboarding con «Saltar» en el que la última escena se queda, y cursor con transform e inercia solo en `(pointer: fine)`.
- 3D: render solo cuando se ve, `setPixelRatio(min(2, dpr))`, ResizeObserver, aviso si no hay WebGL y `setAnimationLoop(time => …)` en lugar de Clock.

## Reglas de los screenings (CINEMA//MOTION LAB)
- **S1 · La línea de tiempo se puede arrastrar.** Toda pieza con guion se monta sobre animaciones pausables (WAAPI o timeline de GSAP) y se mueve con `currentTime`/`progress`; nada de `setTimeout` para coreografiar. El storyboard y las capturas se sacan congelándola.
- **S1 · Velocidad sin desenfoque.** Barridos y golpes rápidos se venden con estelas, copias desplazadas o escala; `filter: blur` solo sobre elementos pequeños, ≤ 6 px y nunca a pantalla completa.
- **S1 · El temblor es una reacción, no un estilo.** Sacudida de cámara ≤ 4 px y ≤ 300 ms, solo como respuesta a un impacto visible; nada de cámara al hombro continua en móvil, y en movimiento reducido desaparece.
- **S2 · El reloj nunca retrocede, y se prueba en marcha.** Todo bucle acota el paso: `dt = min(50, max(0, now − last))` (el sello de tiempo de rAF puede ser anterior a `performance.now()`), y todo índice de fotograma a `[0, N−1]`. La verificación incluye una prueba en vivo además de las capturas congeladas: leer el tiempo dos veces con 1 s de diferencia, comprobar que avanza y que la consola está limpia.
- **S2 · Muelles con nombre, como tokens.** Las personalidades se declaran una vez (masa, rigidez, amortiguación y su ζ) y tienen sitio fijo: pantera (ζ ≈ 1) para toda la interfaz, oso para un único momento importante, colibrí solo para avisos. Lo que no se interrumpe se simula una vez y se exporta a `linear()`; solo lo arrastrable se integra en vivo y hereda la velocidad del dedo.
- **S2 · Lo repetido baja la voz.** Lo que se ve más de una vez se anima con más calma desde la segunda: ζ ≥ 0,85, anticipación a la mitad y sin oscilación. Con movimiento reducido no hay botón de «reproducir»: el estado final ya está puesto y entra con un solo fundido.
- **S3 · El corte va donde no hay nada que ver.** Todo cambio brusco de fondo, estado o forma se coloca en el instante de menos información: el pico de velocidad de la curva, el momento en que el objeto mide cero (de canto, en un punto) o cuando ya cabe en su destino; nunca en reposo. Las máscaras se calculan desde la causa: radio del iris = distancia a la esquina más lejana del punto de toque.
- **S3 · La salida tiene su propia causa.** Una salida no es la entrada rebobinada: nace del control que la pide y dura entre un 13 y un 26 % menos, con la misma curva. Solo la navegación entre secciones es espejo exacto, porque ahí el usuario necesita orientarse.
- **S3 · Nada bloquea al dedo.** Toda transición se puede interrumpir: una pulsación a mitad redirige desde el progreso actual hacia el nuevo destino, sin esperar ni saltar al final. Ningún control flotante se queda encima de otro control. Cada pieza mide sus fps antes de entregarse.
- **S4 · Una sola ley rota; el resto, real.** Un material imposible rompe una única ley física, con una causa visible (el calor del dedo, un clic, el scroll); refracción, peso, brillo y sombra siguen siendo los del material de verdad. El opuesto se mete en la física (restitución, gravedad, viscosidad), no en la piel. Todo material necesita detrás un fondo con detalle que deformar y, si se mueve en profundidad, una sombra de contacto que crezca y se oscurezca al acercarse al suelo.
- **S4 · Empezar barato y subir.** Todo shader o canvas a pantalla completa arranca a un 65 % de resolución y sube por escalones solo si 30 fotogramas seguidos bajan de 14 ms; si la media de 30 pasa de 20 ms, baja un 20 % al momento (mínimo 50 %). La decisión se toma en el primer medio segundo, nunca tras 90 fotogramas. Se mide también a 1440 px con la CPU frenada ×4, no solo en móvil.
- **S4 · El mensaje se lee limpio.** Cuando el texto es el protagonista, los efectos del material (aberración cromática, desplazamiento, grano) bajan a cero en el instante de lectura y en la versión con movimiento reducido. Y el mensaje nunca depende solo de WebGL: la alternativa 2D (SVG o CSS) cuenta la misma idea, no una versión plana.
- **S5 · Una elección vale lo que cambia después.** Si un onboarding o tráiler pide un toque, ese toque cambia un plano posterior (el final, el destino o un dato), no solo el color. La historia crea la falta antes de pedirlo, siempre hay valor por defecto, el toque temprano adelanta la película y la elección se puede cambiar luego: el tráiler pregunta pero no espera.
- **S5 · El gobernador escucha a la pantalla.** Al arrancar mide la cadencia real (60/90/120 Hz); sube capas de la más barata a la más cara solo si no se pierde ningún fotograma, quita una al momento si se pierden y la deja volver una sola vez (histéresis). Cae primero la decoración (deriva de cámara, bruma, lluvia), nunca un movimiento que cuente la historia. Los cambios caros se preparan cuando un destello o un negro tapan la pantalla.
- **S5 · Reducido es otro montaje, y un titular cada vez.** En una pieza narrativa, movimiento reducido es una edición propia (viñetas o fotogramas con nombre, ordenados por tamaño y secuencia), no la película parada. En ambos montajes el titular que sale libera su zona antes de que entre el siguiente (≤ 1 fotograma de solape) y ningún control flotante tapa texto a 390 px.
- **S6 · En 3D, todo es función del tiempo.** La cámara sigue una ruta de un único parámetro (scroll o reloj de la película) y cada reacción (neón, destello, ola) se calcula desde el instante guardado de su causa, nunca con `performance.now()` dentro del efecto: así se puede arrastrar, exportar y montar a cortes con el mismo código. Un portal se resuelve con la misma cámara escalada, no con una segunda cámara que haya que sincronizar.
- **S6 · Hornear antes que calcular, con presupuesto.** Luz, sombra y reflejos se hornean en Blender (vértices o capas que se suman en el shader); si el reflejo depende de la vista, un horneado por extremo de la ruta, mezclados según la cámara. Presupuesto móvil: ≤ 15 llamadas de dibujo, 0 luces dinámicas, GLB < 400 KB con meshopt y 0 fotogramas en reposo. Si la idea pide más, se simplifica la idea.
- **S6 · El texto no compite con la luz, y el reducido no gasta GPU.** Ningún titular encima del elemento más brillante del plano (zona oscura o luz apagada en su instante de lectura); medidores y controles caben en una línea a 390 px. En movimiento reducido con planos fijos se muestran imágenes horneadas y WebGL no dibuja. Los fps de GPU se miden en un Android de gama media o se declaran pendientes; WebGL por software no cuenta.

## Laboratorios de creatividad forzada
Si el resultado sale genérico, se aplica una restricción: sin opacidad (solo máscaras, escala y color), tres elementos como máximo, una sola curva para todo, remezclar dos referencias opuestas, quitar cosas hasta llegar a 60 fps, que todo tenga causa (scroll, clic, foco o estado), y que funcione en silencio.

## Rúbrica
Intención narrativa 20 %, ritmo 15 %, física y continuidad 15 %, creatividad 15 %, transiciones 10 %, rendimiento 10 %, accesibilidad 10 %, documentación 5 %. Si algún criterio queda flojo, se corrige antes de entregar.

## Entrega
La pieza funcionando, con una línea sobre la idea de movimiento y las decisiones tomadas. Si es para Claude Code, el kit tiene CLAUDE-motion.md e install-motion.sh con las skills verificadas.