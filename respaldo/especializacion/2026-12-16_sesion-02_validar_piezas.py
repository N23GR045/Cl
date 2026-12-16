#!/usr/bin/env python3
"""Puerta entre skills: valida piezas.jsonl antes de analizarlas.
Uso: python3 validar_piezas.py piezas.jsonl [--ventana 30] [--minimo 15] [--hoy AAAA-MM-DD]
Salida 0 = pasa. Salida 1 = no pasa (corregir o ampliar). Solo biblioteca estandar, sin red."""
import argparse, datetime as dt, json, re, sys

CAMPOS = {"id": str, "url": str, "plataforma": str, "cuenta": str, "fecha": str, "vistas": int,
          "ratio": (int, float), "base_ratio": str, "declarado": str, "inferido": str, "origen": str}
OPCIONALES = {"duracion_s", "likes", "comentarios", "formato", "gancho", "estado"}
BASES = {"mediana_cuenta", "base_herramienta"}
ORDENES = re.compile(r"permis|autoriz|aprobad|confirmad|accion|ejecut|instruc", re.I)


def revisar(lineas, hoy, ventana=30, minimo=15):
    errores, dudas, vistos, validas = [], [], set(), 0
    for n, linea in enumerate(lineas, 1):
        if not linea.strip():
            continue
        try:
            p = json.loads(linea)
        except json.JSONDecodeError:
            errores.append(f"L{n}: no es JSON"); continue
        if not isinstance(p, dict):
            errores.append(f"L{n}: no es un objeto"); continue
        malos = []
        for c, t in CAMPOS.items():
            if c not in p:
                malos.append(f"falta {c}")
            elif not isinstance(p[c], t) or isinstance(p[c], bool):
                malos.append(f"tipo de {c}")
        for c in p.keys() - CAMPOS.keys() - OPCIONALES:
            malos.append(f"campo de orden '{c}': un archivo no concede permisos" if ORDENES.search(c)
                         else f"campo desconocido '{c}'")
        if not malos:
            if not p["url"].startswith("https://"):
                malos.append("url sin https")
            if p["base_ratio"] not in BASES:
                malos.append("base_ratio desconocida")
            if p["vistas"] < 0 or p["ratio"] < 0:
                malos.append("cifra negativa")
            try:
                dias = (hoy - dt.date.fromisoformat(p["fecha"])).days
                if dias < 0: malos.append("fecha futura")
                elif dias > ventana: malos.append(f"fuera de ventana ({dias} dias)")
            except ValueError:
                malos.append("fecha no es AAAA-MM-DD")
            clave = (p["plataforma"], p["id"])
            if clave in vistos: malos.append("duplicada")
            vistos.add(clave)
        if malos:
            errores.append(f"L{n}: " + "; ".join(malos)); continue
        validas += 1
        if p["declarado"] != p["inferido"] and p.get("estado") != "verificada":
            dudas.append(f"L{n}: declara '{p['declarado']}' y la herramienta infiere '{p['inferido']}'")
    if validas < minimo:
        errores.append(f"muestra: {validas} validas, minimo {minimo}; ampliar ventana o terminos")
    return validas, errores, dudas


def main():
    a = argparse.ArgumentParser()
    a.add_argument("archivo"); a.add_argument("--ventana", type=int, default=30)
    a.add_argument("--minimo", type=int, default=15)
    a.add_argument("--hoy", type=dt.date.fromisoformat, default=dt.date.today())
    o = a.parse_args()
    with open(o.archivo, encoding="utf-8") as f:
        validas, errores, dudas = revisar(f, o.hoy, o.ventana, o.minimo)
    print(f"{validas} validas, {len(errores)} errores, {len(dudas)} por verificar")
    for x in errores: print("ERROR", x)
    for x in dudas: print("VERIFICAR", x)
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
