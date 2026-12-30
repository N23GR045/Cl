"""Repartir un gasto en céntimos con redondeo justo (Reparto de Deudas · Especialización S8, datos ficticios).

Método del resto mayor (Hamilton) con aritmética entera. Ver spec.md (CA1–CA11).
"""
import hashlib
import unicodedata

TOPE_CENT = 10**11      # 1.000 M€: seguro para JSON/JavaScript (< 2^53)
TOPE_PESOS = 10**6      # total·W < 2^53 no hace falta en Python, pero sí en la app JS: 10^11·10^6 se evita usando BigInt allí


def _normal(nombre):
    return unicodedata.normalize("NFC", nombre).strip().casefold()


def _validar_nombres(nombres):
    vistos = {}
    for n in nombres:
        if not isinstance(n, str):
            raise TypeError(f"nombre no válido: {n!r}")
        k = _normal(n)
        if not k:
            raise ValueError("nombre vacío")
        if k in vistos:
            raise ValueError(f"nombre duplicado: {vistos[k]!r} y {n!r}")
        vistos[k] = n


def _entero(v, que):
    if type(v) is not int:  # bool y float fuera
        raise TypeError(f"{que} debe ser un entero de céntimos")
    return v


def _validar(total, pesos, gasto_id, historial):
    _entero(total, "el total")
    if abs(total) > TOPE_CENT:
        raise ValueError("total fuera de rango")
    if not isinstance(pesos, dict):
        raise TypeError("pesos debe ser un dict {persona: peso}")
    if not pesos:
        raise ValueError("hace falta al menos una persona")
    _validar_nombres(pesos)
    for p, w in pesos.items():
        if type(w) is not int:
            raise TypeError(f"peso de {p} no es entero")
        if w < 1:
            raise ValueError(f"peso de {p} debe ser ≥ 1")
    if sum(pesos.values()) > TOPE_PESOS:
        raise ValueError("la suma de pesos supera el tope")
    if not isinstance(gasto_id, str):
        raise TypeError("gasto_id debe ser texto")
    if not gasto_id.strip():
        raise ValueError("gasto_id vacío")
    if historial is not None:
        if not isinstance(historial, dict):
            raise TypeError("historial debe ser un dict o None")
        for p, v in historial.items():
            if type(v) is not int:
                raise TypeError(f"historial de {p} no es entero")
            if v < 0:
                raise ValueError(f"historial de {p} negativo")


def _sorteo(gasto_id, persona):
    """Orden pseudoaleatorio fijo: cambia con cada gasto, igual en cada ejecución."""
    return hashlib.sha256(f"{gasto_id}\x00{_normal(persona)}".encode()).hexdigest()


def repartir(total, pesos, gasto_id, historial=None):
    """{persona: céntimos} que suman exactamente `total`."""
    _validar(total, pesos, gasto_id, historial)
    if total < 0:
        return {p: -v for p, v in repartir(-total, pesos, gasto_id, historial).items()}
    W = sum(pesos.values())
    partes, restos = {}, {}
    for p, w in pesos.items():
        partes[p], restos[p] = divmod(total * w, W)
    faltan = total - sum(partes.values())
    h = {_normal(k): v for k, v in (historial or {}).items()}
    orden = sorted(pesos, key=lambda p: (-restos[p], h.get(_normal(p), 0), _sorteo(gasto_id, p)))
    for p in orden[:faltan]:
        partes[p] += 1
    return partes


def repartir_iguales(total, personas, gasto_id, historial=None):
    if not isinstance(personas, (list, tuple)):
        raise TypeError("personas debe ser una lista")
    _validar_nombres(personas)
    return repartir(total, {p: 1 for p in personas}, gasto_id, historial)


def repartir_por_importes(total, importes):
    _entero(total, "el total")
    if not isinstance(importes, dict) or not importes:
        raise TypeError("importes debe ser un dict no vacío")
    _validar_nombres(importes)
    for p, v in importes.items():
        _entero(v, f"el importe de {p}")
        if v < 0:
            raise ValueError(f"importe de {p} negativo")
    dif = total - sum(importes.values())
    if dif:
        raise ValueError(f"los importes no cuadran: faltan {dif} céntimo{'s' if abs(dif) != 1 else ''}"
                         if dif > 0 else f"los importes no cuadran: sobran {-dif} céntimo{'s' if abs(dif) != 1 else ''}")
    return dict(importes)


def saldos(gastos):
    """gastos: [(gasto_id, pagador, total, pesos)] → {persona: saldo}; suma 0."""
    s = {}
    for gasto_id, pagador, total, pesos in gastos:
        for p, v in repartir(total, pesos, gasto_id).items():
            s[p] = s.get(p, 0) - v
        s[pagador] = s.get(pagador, 0) + total
    return s
