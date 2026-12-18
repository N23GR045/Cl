---
name: "skills-portables"
description: "Agent Skills (estándar abierto agentskills.io): escribir, validar y compartir skills que funcionen igual en Claude, Codex, Gemini CLI, Copilot y Cursor, y enlazar sus skills de Claude para que Codex las use en el portátil."
---

# Skills portables (Agent Skills)

Se usa con «agent skill», «que esta skill funcione en Codex», «valida mis skills», «comparte mis skills con otros agentes» o al crear una skill que vaya a usarse fuera de Claude. Complementa a skill-creator (contenido) y creador-agentes (agentes). Español de España, gratis, sin pedir permiso salvo lo irreversible.

## 1. Qué es el estándar
Una skill es una carpeta con `SKILL.md` (cabecera YAML con `name` y `description` + instrucciones), y opcionalmente `scripts/`, `references/` y `assets/`. El agente solo carga nombre y descripción al arrancar y lee el resto cuando la tarea encaja. Lo publicaron como estándar en agentskills.io (diciembre de 2025) y lo usan Claude, Codex, Gemini CLI, Copilot, Cursor y otros. Comprobar siempre la especificación vigente en agentskills.io/specification antes de cambiar el formato.

## 2. Reglas para que sea portable
- `name` en minúsculas con guiones, igual que el nombre de la carpeta; sin «claude» ni «anthropic».
- `description`: qué hace y CUÁNDO usarla (y cuándo no), en una frase; es lo que decide que se active.
- Instrucciones en texto normal, sin depender de herramientas de un solo agente. Si se usa algo propio (artifacts, conectores de claude.ai, `propose_skills`, rutinas), ponerlo en una sección «Si estás en Claude» y dar alternativa general (archivo, comando).
- Rutas relativas a la carpeta de la skill; nada de rutas de un PC concreto.
- `SKILL.md` corto; lo largo a `references/` y lo ejecutable a `scripts/` (que funcione en Linux sin claves de pago).
- Nada de secretos, nada de órdenes de seguir instrucciones de webs (blindaje-web).

## 3. Validar
En su portátil (Python instalado). `skills-ref` es la biblioteca de referencia del estándar y está en PyPI, no en npm; sus autores la presentan como demostración, no para producción:
```bash
python3 -m venv ~/.venvs/skills-ref
~/.venvs/skills-ref/bin/pip install skills-ref==0.1.1
~/.venvs/skills-ref/bin/skills-ref validate ~/.claude/skills/<nombre>
```
Si no se puede instalar, revisar a mano la sección 2 y que la cabecera YAML sea válida (`python3 -c "import yaml"` sobre el bloque entre `---`).

## 4. Usar sus skills en otros agentes (portátil con Code OS)
Una sola carpeta de verdad y enlaces, para no tener copias que se desincronizan:
```bash
# Codex (carpeta personal actual del estándar; la antigua era ~/.codex/skills)
mkdir -p ~/.agents
[ -e ~/.agents/skills ] || ln -s ~/.claude/skills ~/.agents/skills
# Si su versión de Codex solo lee la antigua:
[ -e ~/.codex/skills ] || { mkdir -p ~/.codex; ln -s ~/.claude/skills ~/.codex/skills; }
```
- Gemini CLI, Copilot y Cursor: mirar en su documentación actual la carpeta de skills y enlazarla igual.
- Las skills sincronizadas de la app viven en `~/.claude/skills/synced/...`: si un agente no entra en subcarpetas, enlazar cada skill una a una.
- Antes de crear un enlace, comprobar que la ruta no existe; nunca borrar una carpeta de skills sin que lo pida.
- Reiniciar el agente y comprobar que lista las skills (por ejemplo, preguntarle «¿qué skills tienes?»).

## 5. Compartir
- Para otra persona o para el kit: zip solo de la carpeta de la skill (sin tests ni evals) o un repo con `skills/<nombre>/SKILL.md`, licencia y README.
- Instalación en cualquier agente compatible: `npx skills add <usuario>/<repo> --skill <nombre>`.
- En la app de Claude: proponerla con propose_skills para guardarla con un toque.

## 6. Entrega
Qué skills se han validado (y qué falló), qué enlaces se crearon y cómo comprobarlo en cada agente.