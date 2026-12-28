"""Sensor de mutantes a mano: cada mutante debe romper al menos un test."""
import pathlib, subprocess, sys, shutil
orig = pathlib.Path("deudas.py").read_text()
M = [
 ("quita validación de tipo", "if type(v) is not int:", "if False:"),
 ("acepta bool otra vez", "if type(v) is not int:", "if not isinstance(v, int):"),
 ("quita control de cuadre", "if sum(saldos.values()) != 0:", "if False:"),
 ("menor importe primero", "return min(grupo, key=lambda n: (-grupo[n], _clave_humana(n)))", "return min(grupo, key=lambda n: (grupo[n], _clave_humana(n)))"),
 ("solo por nombre", "return min(grupo, key=lambda n: (-grupo[n], _clave_humana(n)))", "return min(grupo, key=_clave_humana)"),
 ("orden por código Unicode", "return (sin_tildes.casefold(),", "return (nombre,"),
 ("transfiere el máximo", "c = min(deudores[d], acreedores[a])", "c = max(deudores[d], acreedores[a])"),
 ("incluye saldo 0 como deudor", "if v < 0}", "if v <= 0}"),
 ("sin casar parejas", "if iguales:", "if False:"),
 ("sin tope", "if abs(v) > TOPE_CENT:", "if False:"),
 ("sin detectar duplicados", "if normal in vistos:", "if False:"),
 ("nombre no str permitido", "if not isinstance(nombre, str):", "if False:"),
]
res = []
for nombre, a, b in M:
    assert a in orig, nombre
    pathlib.Path("deudas.py").write_text(orig.replace(a, b, 1))
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], capture_output=True, text=True, timeout=20)
        muerto = r.returncode != 0
    except subprocess.TimeoutExpired:
        muerto = True
    res.append((nombre, muerto))
pathlib.Path("deudas.py").write_text(orig)
for n, m in res: print(("MUERTO " if m else "VIVO   ") + n)
print(f"{sum(m for _,m in res)}/{len(res)} mutantes muertos")
