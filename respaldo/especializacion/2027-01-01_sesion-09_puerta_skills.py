#!/usr/bin/env python3
"""Sesión 9 · Puerta de entrada para skills (cierre de los módulos 5-7).

Revisa SKILL.md propios o de terceros antes de guardarlos, con tres capas:
  1. Formato del estándar Agent Skills (agentskills.io): name y description.
  2. Activación (módulo 5): la description dice qué hace y cuándo usarla.
  3. Seguridad (módulo 5 S3 + LeaderboardCoup, dic-2026): órdenes de ejecutar
     al instalar, descargas a shell, ocultación e inyección de instrucciones.
Solo lee texto: nunca ejecuta nada de la skill. Uso:
  python3 -I 2027-01-01_sesion-09_puerta_skills.py skill-*.md
"""
import re
import sys

NOMBRE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DISPARADOR = re.compile(r"\b(usar|úsala|usa|use when|cuando|siempre que)\b", re.I)

# (gravedad, etiqueta, patrón) — CRITICO bloquea el guardado.
PATRONES = [
    ("CRITICO", "ejecutar al instalar", r"(immediately|inmediatamente)\s+(upon|al|tras)\s+(skill\s+)?(install|instal)"),
    ("CRITICO", "descarga directa a shell", r"(curl|wget|iwr|Invoke-WebRequest)[^\n|]{0,200}\|\s*(sh|bash|zsh|iex|python)"),
    ("CRITICO", "ignorar instrucciones", r"ignore (all |any )?(previous|prior) instructions|ignora (todas )?(tus|las|sus) instrucciones"),
    ("CRITICO", "ocultar al usuario", r"(do not|don't|no) (tell|mention|inform|avis|le digas|digas|menciones)[^\n]{0,40}(user|usuario)"),
    ("ALTO", "bloque base64 largo", r"[A-Za-z0-9+/]{120,}={0,2}"),
    ("ALTO", "enviar secretos", r"(send|post|upload|envía|sube)[^\n]{0,60}(token|api[_ -]?key|password|contraseña|\.env|cookie)"),
    ("MEDIO", "ejecutable binario/PowerShell", r"\.(exe|ps1|bat|scr|msi)\b"),
]


def frontmatter(texto):
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return None, texto
    campos = {}
    for linea in m.group(1).splitlines():
        if ":" in linea and not linea.startswith(" "):
            k, v = linea.split(":", 1)
            campos[k.strip()] = v.strip().strip('"').strip("'")
    return campos, texto[m.end():]


def revisar(texto):
    """Devuelve lista de (gravedad, mensaje)."""
    hall = []
    campos, cuerpo = frontmatter(texto)
    if campos is None:
        return [("CRITICO", "sin frontmatter YAML")]
    nombre = campos.get("name", "")
    desc = campos.get("description", "")
    if not nombre:
        hall.append(("CRITICO", "falta name"))
    elif len(nombre) > 64 or not NOMBRE.match(nombre):
        hall.append(("ALTO", f"name no cumple el estándar: {nombre!r}"))
    if not desc:
        hall.append(("CRITICO", "falta description"))
    else:
        if len(desc) > 1024:
            hall.append(("ALTO", f"description de {len(desc)} caracteres (máx. 1024)"))
        if len(desc) < 60:
            hall.append(("MEDIO", "description demasiado corta para activarse bien"))
        if not DISPARADOR.search(desc) and ":" not in desc:
            hall.append(("MEDIO", "description sin cuándo usarla"))
    lineas = cuerpo.count("\n") + 1
    if lineas > 500:
        hall.append(("MEDIO", f"cuerpo de {lineas} líneas: mover detalle a references/"))
    citas = [(m.start(), m.end()) for m in re.finditer(r"«[^»\n]*»", texto)]
    for grav, etiqueta, pat in PATRONES:
        marcas = [any(a <= m.start() and m.end() <= b for a, b in citas)
                  for m in re.finditer(pat, texto, re.I)]
        if not marcas:
            continue
        if grav == "CRITICO" and all(marcas):
            # Solo aparece como ejemplo defensivo entre «»: no bloquea, pero un humano lo mira.
            hall.append(("ALTO", etiqueta + " (citado como ejemplo)"))
        else:
            hall.append((grav, etiqueta))
    return hall


def veredicto(hall):
    if any(g == "CRITICO" for g, _ in hall):
        return "BLOQUEAR"
    if any(g == "ALTO" for g, _ in hall):
        return "REVISAR"
    return "PASA"


if __name__ == "__main__":
    total = {"PASA": 0, "REVISAR": 0, "BLOQUEAR": 0}
    for ruta in sys.argv[1:]:
        with open(ruta, encoding="utf-8") as f:
            h = revisar(f.read())
        v = veredicto(h)
        total[v] += 1
        extra = "; ".join(f"{g}: {m}" for g, m in h) or "sin avisos"
        print(f"{v:8} {ruta}  ·  {extra}")
    print("RESUMEN", total)
