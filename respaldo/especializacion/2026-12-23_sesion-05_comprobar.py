"""Comprueba con ejecución real cada afirmación de los revisores (S5)."""
import io, contextlib, sys
sys.path.insert(0, '.')
import importlib.util as u,os
s=u.spec_from_file_location("r",os.path.join(os.path.dirname(__file__),"2026-12-23_sesion-05_reparto_ficticio.py"));r=u.module_from_spec(s);s.loader.exec_module(r)
res = []
def ok(nombre, cond): res.append((nombre, bool(cond))); print(("SÍ " if cond else "NO ") + nombre)
ok("F1 eval ejecuta código", isinstance(r.cargar_gasto("__import__('os').getcwd()"), str))
ok("F2 0.1 x10 != 1.0", r.saldo_total([{"importe":0.1}]*10) != 1.0)
ok("F2 0.1 x3 = 0.30000000000000004", r.saldo_total([{"importe":0.1}]*3) == 0.30000000000000004)
d = r.repartir({"importe":10,"pagador":"Zoe","participantes":["Ana","Luis","Eva"]}); ok("F3 10/3 suma 9.99", round(sum(d.values()),2)==9.99)
d = r.repartir({"importe":20,"pagador":"Zoe","participantes":["Ana","Luis","Eva"]}); ok("F3 20/3 suma 20.01", round(sum(d.values()),2)==20.01)
d = r.repartir({"importe":10,"pagador":"P","participantes":["P","a","b","c","d","e"]}); ok("F3 seis: pagador queda 1.65", round(10-sum(d.values()),2)==1.65)
try: r.repartir({"importe":10,"pagador":"Ana","participantes":[]}); ok("F4 vacío da ZeroDivisionError", False)
except ZeroDivisionError: ok("F4 vacío da ZeroDivisionError", True)
ok("F5 importe -10 aceptado", r.repartir({"importe":-10,"pagador":"A","participantes":["A","B"]})=={"B":-5.0})
d = r.repartir({"importe":30,"pagador":"Ana","participantes":["Ana","Luis","Luis"]}); ok("F6 Luis debe 20 de 30", d=={"Luis":20.0})
buf = io.StringIO()
with contextlib.redirect_stdout(buf): r.repartir({"importe":10,"pagador":"Ana","participantes":["Ana","Luis"]})
ok("F7 print saca nombres", "Luis" in buf.getvalue())
ok("Extra: texto se reparte por letras", r.repartir({"importe":10,"pagador":"A","participantes":"Luis"}).keys()=={"L","u","i","s"})
ok("Extra: saldo_total con NaN da nan", str(r.saldo_total([{"importe":10},{"importe":float("nan")}]))=="nan")
import json
try: json.loads("{'importe': 10}"); ok("Choque: json.loads acepta comillas simples", True)
except json.JSONDecodeError: ok("Choque: json.loads acepta comillas simples", False)
print(sum(c for _,c in res), "/", len(res))
