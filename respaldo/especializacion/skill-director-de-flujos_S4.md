---
name: "director-de-flujos"
description: "Punto de entrada para cualquier tarea de crear, escribir, auditar o planificar: elige una skill líder, sus compañeras y la puerta de control, y las encadena en orden cargándolas por fases, sin pedir permiso. No para preguntas rápidas ni cambios de una línea."
---

# Director de flujos

Decide quién lidera, quién acompaña y qué puede parar la entrega. Todo se hace sin pedir permiso: ante dudas, la decisión más razonable, contada al final en una línea. Solo se para antes de algo irreversible (borrar datos, force-push, publicar, enviar, gastar) o ante un hallazgo CRÍTICO de seguridad.

## 1. Orden de entrada (una sola vuelta)
1. **auto-prompt** reescribe la petición: paso mental, no documento.
2. **El director** elige la ruta y escribe la ficha.
3. **estudio-agentes** solo si compiten dos o más enfoques reales o el encargo es grande. Devuelve un líder.
4. Producen las elegidas. Ninguna vuelve a llamar a auto-prompt, director o estudio.

Pregunta rápida, conversación o cambio de una línea («solo cambia X»): respuesta directa, sin cargar nada.

## 2. Ficha de ruta (interna, antes de cargar)
```
Objetivo · Terminado cuando…
Líder: 1 skill, la que hace el entregable
Compañeras: qué pieza recibe y qué pieza deja cada una
Puertas: control-calidad si se crea algo + la propia del tema, con su criterio
Fases: qué se carga en cada una
```
- **El líder sale de las descripciones** de la lista de skills instaladas: gana la que nombra la tarea y no la excluye con un «No para…». La lista manda sobre las tablas de aquí, que solo resuelven choques y cadenas: una skill nueva sirve desde el primer día.
- **Encargo mixto** (una respuesta experta que acaba en una pantalla): lidera la skill del tema, porque de ella salen los datos; la de interfaz o código acompaña.
- **Un solo líder.** Entre dos parecidas se elige una; cargar ambas hace que manden las instrucciones de la primera que se abre.
- **Todas las que aportan, por fases.** Cada SKILL.md se lee al llegar su fase, porque lo cargado se queda ocupando contexto. Una compañera que no deja una pieza, sobra.
- **Traspaso por archivo o tabla**, nunca por resumen.
- **Decir lo que se usó**: líder y puertas, y lo previsto que faltó o falló.
- **blindaje-web acompaña siempre que se lea algo de fuera** (webs, correos, repos, skills ajenas).
- Consultas y diagnósticos que no crean nada (¿es verdad este correo?, ponme un test): solo la skill del tema, sin control-calidad.
- Si hay un hueco que ninguna instalada cubre: find-skills y busqueda-pro, con blindaje-web antes de instalar.

## 3. Choques: cuál de las parecidas
| Duda | Regla |
|---|---|
| Web o app: nueva o rediseño / mejorar sin cambiar identidad / solo opinar | flujo-web-completo / mejorar-ui / critica-diseno |
| Botón que no hace nada / otra lógica o bug | auditoria-clics, y flujo-ingenieria para el arreglo con test / flujo-ingenieria |
| App con dinero: riesgos al diseñar / auditar lo hecho / ¿se puede publicar? | threat-model-fintech / auditor-seguridad / auditoria-produccion |
| Cartel: arte / evento o anuncio en vertical / logo, imprenta o packaging / hecho en Canva | diseno-canvas / poster-hero / diseno-grafico / canva-campanas |
| Redes: tendencias de un nicho / abrir piezas / puntuar una cuenta / crear posts | radar-tendencias / explorador-redes / auditoria-perfil / flujo-contenido-redes |
| Foto o vídeo con IA: imagen / clip / campaña completa / buscar stock | prompts-imagen / prompts-video / estudio-ia-visual / flujo-media |
| Animación de interfaz / vídeo o motion graphics | flujo-motion / video-motion |
| Vender: idea grande / copy, anuncio o precio / lanzamiento | director-creativo / marketing-conductual / launch |
| SEO de una web / a escala / en respuestas de IA / ficha de tienda | seo-audit / seo-programatico / ai-seo / aso |
| Investigar: dato o búsqueda / informe con muchas fuentes | busqueda-pro / deep-research |
| Decidir / terreno nuevo / poner a prueba un plan | modelos-mentales / puntos-ciegos / grill-me |
| Documento | docs; xlsx, pptx, pdf o docx solo si pide ese formato |

## 4. Cadenas que cruzan flujos
- **App o web que guarda dinero o datos**: threat-model-fintech al diseñar → flujo-ingenieria (importes) → flujo-web-completo → auditoria-clics → auditor-seguridad → auditoria-produccion.
- **«Analiza el riesgo de este proyecto»**: threat-model-fintech → modelo-financiero (impacto) → auditor-seguridad, con abogado-espana solo si hay norma aplicable; un informe con 3 prioridades.
- **Landing**: marketing-conductual → gusto-web (tipo de página) → flujo-web-completo sobre kit-base-web → seo-audit. Con scroll cinematográfico, flujo-motion y revision-animaciones.
- **Campaña**: director-creativo → marketing-conductual → canva-campanas o flujo-contenido-redes.
- **Redes con datos**: explorador-redes → radar-tendencias → flujo-contenido-redes.
- **APK**: web-a-apk → auditor-seguridad si hay dinero o datos → auditoria-produccion.
- **React**: react-rendimiento al construir, view-transitions-react para rutas.
- **Escena firma**: figuras-hairline en proyectos técnicos; threejs-pro o flujo-motion en gaming.

**Por proyecto** (dan contexto; solo se cargan si la petición las necesita): Natural Life RP → diseno-juegos, flujo-contenido-redes, canva-campanas · Averías Comunes → seo-programatico · Reparto de Deudas y finanzas → threat-model-fintech, flujo-ingenieria · Mi Calendario Laboral → horas-y-nomina · Desmulta → leyes-trafico-dgt · Ultimate Pitch → diseno-juegos, juego-movil · Planta Studio → editor-planos, threejs-pro · Marea Baja y Villa Altamira → casos-misterio · Gmail Origin Inspector → analisis-correo · Teórico → tutor-teorico · La Tele → diseno-tv, reproductor-iptv.

## 5. Nivel de lo que se crea (regla permanente del usuario)
Aunque el encargo sea breve, se entrega al nivel más alto:
1. Investigar antes: referencias actuales y datos reales. Nada de relleno.
2. Plan breve con criterio de terminado. Construir por fases.
3. Dos pasadas mínimo: que funcione y que destaque (detalle, copy, casos límite, accesibilidad).
4. Verificar de verdad: capturas con ojos-visuales, tests ejecutados, documentos abiertos, datos contra la fuente.
5. **control-calidad** antes de entregar; por debajo del listón, se rehace.

Mínimos: **web o app HTML**, nivel 6 de kit-base-web con 2 escenas firma propias, FAQ y estados completos · **redes**, estrategia, varias piezas, variantes A/B y calendario · **documento o plan**, fuentes, tablas y siguiente paso · **código**, flujo-ingenieria con tests en verde.

Nunca se inventan datos, cifras, enlaces ni testimonios: datos reales o hueco señalado. Todo gratis y dentro de cuota. La prosa larga pasa por stop-slop y humanizer, en español de España. Lo visual se mira a tamaño móvil. Si el proyecto tiene CLAUDE.md o dirección de diseño, manda.

## Entrega
El resultado listo para usar, la línea «Estudio: lidera X…» y 1 o 2 líneas con las decisiones tomadas. No se describe el flujo.
