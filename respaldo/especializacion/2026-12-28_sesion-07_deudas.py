"""Simplificar deudas de un grupo (Reparto de Deudas · Especialización S7, datos ficticios).

Importes en céntimos enteros. Ver spec.md (CA1–CA13).
"""
import unicodedata

TOPE_CENT = 10**11  # 1.000 M€: por debajo de 2^53, seguro para JSON/JavaScript


def _clave_humana(nombre):
    """Orden como lo lee una persona en español: sin tildes ni mayúsculas; desempate por el texto exacto."""
    sin_tildes = "".join(ch for ch in unicodedata.normalize("NFD", nombre) if not unicodedata.combining(ch))
    return (sin_tildes.casefold(), unicodedata.normalize("NFC", nombre).casefold(), nombre)


def _validar(saldos):
    if not isinstance(saldos, dict):
        raise TypeError("los saldos deben ser un dict {nombre: céntimos}")
    vistos = {}
    for nombre, v in saldos.items():
        if not isinstance(nombre, str):
            raise TypeError(f"nombre no válido: {nombre!r}")
        normal = unicodedata.normalize("NFC", nombre).strip().casefold()
        if not normal:
            raise ValueError("nombre vacío")
        if normal in vistos:
            raise ValueError(f"nombre duplicado: {vistos[normal]!r} y {nombre!r}")
        vistos[normal] = nombre
        if type(v) is not int:  # bool es subclase de int: se rechaza
            raise TypeError(f"saldo de {nombre} no es un entero de céntimos")
        if abs(v) > TOPE_CENT:
            raise ValueError(f"saldo de {nombre} fuera de rango")
    if sum(saldos.values()) != 0:
        raise ValueError("los saldos no cuadran")


def simplificar_deudas(saldos):
    """Transferencias (deudor, acreedor, céntimos) que dejan todos los saldos a 0."""
    _validar(saldos)
    deudores = {n: -v for n, v in saldos.items() if v < 0}
    acreedores = {n: v for n, v in saldos.items() if v > 0}

    def siguiente(grupo):  # mayor importe; empate: alfabético humano
        return min(grupo, key=lambda n: (-grupo[n], _clave_humana(n)))

    transf = []
    # 1) Parejas con el mismo importe exacto: una transferencia salda a dos personas.
    for d in sorted(deudores, key=lambda n: (-deudores[n], _clave_humana(n))):
        iguales = [a for a in acreedores if acreedores[a] == deudores[d]]
        if iguales:
            a = min(iguales, key=_clave_humana)
            transf.append((d, a, deudores[d]))
            del acreedores[a], deudores[d]
    # 2) Voraz: el mayor deudor paga al mayor acreedor.
    while deudores:
        d, a = siguiente(deudores), siguiente(acreedores)
        c = min(deudores[d], acreedores[a])
        transf.append((d, a, c))
        deudores[d] -= c
        acreedores[a] -= c
        if not deudores[d]:
            del deudores[d]
        if not acreedores[a]:
            del acreedores[a]
    return transf
