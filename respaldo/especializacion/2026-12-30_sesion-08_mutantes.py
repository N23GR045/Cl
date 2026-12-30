"""Sensor de mutantes a mano: cada mutante debe romper al menos un test."""
import pathlib, subprocess, sys
F = pathlib.Path("reparto.py"); orig = F.read_text()
M = [
 ("float en vez de enteros", "partes[p], restos[p] = divmod(total * w, W)", "partes[p], restos[p] = int(total * w / W), (total * w) % W"),
 ("sobrante al primero de la lista", "orden = sorted(pesos, key=lambda p: (-restos[p], h.get(_normal(p), 0), _sorteo(gasto_id, p)))", "orden = list(pesos)"),
 ("resto menor primero", "(-restos[p], h.get", "(restos[p], h.get"),
 ("ignora historial", "h.get(_normal(p), 0), _sorteo", "0, _sorteo"),
 ("historial antes que el resto", "(-restos[p], h.get(_normal(p), 0), _sorteo(gasto_id, p))", "(h.get(_normal(p), 0), -restos[p], _sorteo(gasto_id, p))"),
 ("sorteo sin gasto_id", 'f"{gasto_id}\\x00{_normal(persona)}"', 'f"{_normal(persona)}"'),
 ("desempate alfabético", "_sorteo(gasto_id, p)))", "p))"),
 ("sin simetría (floor en negativos)", "if total < 0:", "if False:"),
 ("acepta bool", "if type(v) is not int:  # bool y float fuera", "if not isinstance(v, (int, float)):"),
 ("sin tope de total", 'if abs(total) > TOPE_CENT:\n        raise ValueError("total fuera de rango")\n    if not isinstance(pesos', 'if False:\n        raise ValueError("total fuera de rango")\n    if not isinstance(pesos'),
 ("importes sin tope", 'if abs(total) > TOPE_CENT:\n        raise ValueError("total fuera de rango")\n    if not isinstance(importes', 'if False:\n        raise ValueError("total fuera de rango")\n    if not isinstance(importes'),
 ("peso 0 permitido", "if w < 1:", "if w < 0:"),
 ("sin tope de pesos", "if sum(pesos.values()) > TOPE_PESOS:", "if False:"),
 ("saldos sin ids únicos", "if _normal(gasto_id) in ids:", "if False:"),
 ("partes sin coherencia", "if v * total < 0 or abs(v) > abs(total):", "if False:"),
 ("sin rechazar Cn", '"Cs", "Cn", "Co")', '"Cs", "Co")'),
 ("sin permitir ZWJ", "and c not in _PERMITIDOS", "and True"),
 ("gasto_id vacío permitido", "if not gasto_id.strip():", "if False:"),
 ("historial sin tope", "if abs(v) > TOPE_CENT:\n                raise ValueError(f\"historial de {p} fuera de rango\")", "if False:\n                pass"),
 ("reembolso sin invertir historial", "{k: -v for k, v in h.items()}", "h"),
 ("saldos sin normalizar", "k = _normal(nombre)", "k = nombre"),
 ("saldos sin tope acumulado", "if abs(v) > TOPE_CENT:\n            raise ValueError(f\"saldo acumulado", "if False:\n            raise ValueError(f\"saldo acumulado"),
 ("saldos sin cuadrar partes", "if sum(partes.values()) != total:", "if False:"),
 ("casefold no portable", ".strip().lower()", ".strip().casefold()"),
 ("sin filtro de invisibles", 'in ("Cc", "Cf", "Cs", "Cn", "Co")', 'in ()'),
 ("importes sin signo", "if v * total < 0 or (total == 0 and v != 0):", "if v < 0 and total > 0:"),
 ("extras sin signo", "signo = -1 if total < 0 else 1", "signo = 1"),
 ("importes sin cuadrar", "if dif:", "if False:"),
 ("saldo sin pagador", "sumar(pagador, total)", "sumar(pagador, 0)"),
 ("un céntimo de más", "for p in orden[:faltan]:", "for p in orden[:faltan + 1]:"),
 ("sin duplicados", "if k in vistos:", "if False:"),
]
for nombre, a, b in M:
    assert orig.count(a) == 1, nombre  # se comprueba todo ANTES de tocar el archivo
res = []
try:
    for nombre, a, b in M:
        F.write_text(orig.replace(a, b, 1))
        try:
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], capture_output=True, text=True, timeout=60)
            muerto = r.returncode != 0
        except subprocess.TimeoutExpired:
            muerto = True
        res.append((nombre, muerto))
finally:
    F.write_text(orig)  # pase lo que pase, el código vuelve a su estado
for n, m in res: print(("MUERTO " if m else "VIVO   ") + n)
print(f"{sum(m for _,m in res)}/{len(res)} mutantes muertos")
