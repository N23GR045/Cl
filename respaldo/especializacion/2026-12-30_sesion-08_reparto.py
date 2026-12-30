"""Repartir un gasto en céntimos con redondeo justo (Reparto de Deudas · Especialización S8, datos ficticios).

Método del resto mayor (Hamilton) con aritmética entera. Ver spec.md (CA1–CA11).
"""
import hashlib
import unicodedata

TOPE_CENT = 10**11      # 1.000 M€: seguro para JSON/JavaScript (< 2^53)
TOPE_PESOS = 10**6      # total·w llega a 10^17 > 2^53: en Python los int son exactos; en la app JS hay que usar BigInt


def _normal(nombre):
    """Portable a JS: NFC + trim + toLowerCase (sin casefold, que JS no tiene)."""
    return unicodedata.normalize("NFC", nombre).strip().lower()


_PERMITIDOS = {"\u200c", "\u200d"}  # ZWNJ (persa) y ZWJ (emojis compuestos): iguales en Python y JS


def _texto_limpio(t, que):
    # Cc control, Cf formato, Cs surrogates, Cn sin asignar, Co uso privado (Cn cambia entre versiones de Unicode)
    if any(unicodedata.category(c) in ("Cc", "Cf", "Cs", "Cn", "Co") and c not in _PERMITIDOS for c in t):
        raise ValueError(f"{que} con caracteres de control o invisibles: {t!r}")


def _validar_nombres(nombres):
    vistos = {}
    for n in nombres:
        if not isinstance(n, str):
            raise TypeError(f"nombre no válido: {n!r}")
        _texto_limpio(n, "nombre")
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
    _validar_gasto_id(gasto_id)
    if historial is not None:
        if not isinstance(historial, dict):
            raise TypeError("historial debe ser un dict o None")
        _validar_nombres(historial)
        for p, v in historial.items():
            if type(v) is not int:
                raise TypeError(f"historial de {p} no es entero")
            if abs(v) > TOPE_CENT:
                raise ValueError(f"historial de {p} fuera de rango")


def _validar_gasto_id(gasto_id):
    if not isinstance(gasto_id, str):
        raise TypeError("gasto_id debe ser texto")
    if not gasto_id.strip():
        raise ValueError("gasto_id vacío")
    _texto_limpio(gasto_id, "gasto_id")


def _sorteo(gasto_id, persona):
    """Orden pseudoaleatorio fijo: cambia con cada gasto, igual en cada ejecución."""
    return hashlib.sha256(f"{gasto_id}\x00{_normal(persona)}".encode()).hexdigest()


def repartir(total, pesos, gasto_id, historial=None):
    """{persona: céntimos} que suman exactamente `total`."""
    _validar(total, pesos, gasto_id, historial)
    h = {_normal(k): v for k, v in (historial or {}).items()}
    if total < 0:
        # Reembolso: el céntimo de más que se devuelve va a quien MÁS extras lleva (historial invertido).
        return {p: -v for p, v in _hamilton(-total, pesos, gasto_id, {k: -v for k, v in h.items()}).items()}
    return _hamilton(total, pesos, gasto_id, h)


def _hamilton(total, pesos, gasto_id, h):
    W = sum(pesos.values())
    partes, restos = {}, {}
    for p, w in pesos.items():
        partes[p], restos[p] = divmod(total * w, W)
    faltan = total - sum(partes.values())
    orden = sorted(pesos, key=lambda p: (-restos[p], h.get(_normal(p), 0), _sorteo(gasto_id, p)))
    for p in orden[:faltan]:
        partes[p] += 1
    return partes


def repartir_iguales(total, personas, gasto_id, historial=None):
    if not isinstance(personas, (list, tuple)):
        raise TypeError("personas debe ser una lista")
    _validar_nombres(personas)
    return repartir(total, {p: 1 for p in personas}, gasto_id, historial)


def extras(total, pesos, partes):
    """Céntimos extra con signo de un reparto: parte − truncar(total·w/W). Suma al historial."""
    W = sum(pesos.values())
    signo = -1 if total < 0 else 1
    return {p: partes[p] - signo * (abs(total) * w // W) for p, w in pesos.items()}


def repartir_por_importes(total, importes):
    _entero(total, "el total")
    if abs(total) > TOPE_CENT:
        raise ValueError("total fuera de rango")
    if not isinstance(importes, dict):
        raise TypeError("importes debe ser un dict {persona: céntimos}")
    if not importes:
        raise ValueError("hace falta al menos una persona")
    _validar_nombres(importes)
    for p, v in importes.items():
        _entero(v, f"el importe de {p}")
        if v * total < 0 or (total == 0 and v != 0):
            raise ValueError(f"el importe de {p} tiene distinto signo que el total")
    dif = total - sum(importes.values())
    if dif:
        n = abs(dif)
        raise ValueError(f"los importes no cuadran: {'faltan' if dif > 0 else 'sobran'} {n} céntimo{'s' if n != 1 else ''}")
    return dict(importes)


def saldos_de_partes(gastos):
    """gastos: [(gasto_id, pagador, total, partes)] con el reparto YA guardado → {persona: saldo}."""
    s, mostrar = {}, {}

    def sumar(nombre, v):
        k = _normal(nombre)
        mostrar.setdefault(k, nombre)
        s[k] = s.get(k, 0) + v

    ids = set()
    for gasto_id, pagador, total, partes in gastos:
        _validar_gasto_id(gasto_id)
        if _normal(gasto_id) in ids:
            raise ValueError(f"gasto repetido: {gasto_id!r}")
        ids.add(_normal(gasto_id))
        _entero(total, "el total")
        if abs(total) > TOPE_CENT:
            raise ValueError(f"total del gasto {gasto_id!r} fuera de rango")
        if not isinstance(partes, dict) or not partes:
            raise TypeError("partes debe ser un dict no vacío")
        _validar_nombres([pagador])   # el pagador puede estar también entre las partes
        _validar_nombres(partes)
        for p, v in partes.items():
            _entero(v, f"la parte de {p}")
            if v * total < 0 or abs(v) > abs(total):
                raise ValueError(f"parte de {p} incoherente con el total del gasto {gasto_id!r}")
        if sum(partes.values()) != total:
            raise ValueError(f"el gasto {gasto_id!r} no cuadra con sus partes")
        for p, v in partes.items():
            sumar(p, -v)
        sumar(pagador, total)
    for k, v in s.items():
        if abs(v) > TOPE_CENT:
            raise ValueError(f"saldo acumulado de {mostrar[k]} fuera de rango")
    return {mostrar[k]: v for k, v in s.items()}


def saldos(gastos):
    """Atajo sin historial: gastos [(gasto_id, pagador, total, pesos)] → {persona: saldo}; suma 0."""
    return saldos_de_partes([(g, pag, t, repartir(t, pesos, g)) for g, pag, t, pesos in gastos])
