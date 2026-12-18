#!/usr/bin/env python3
"""Hoja de cálculo con fechas -> informe semanal en Markdown. No modifica la hoja ni usa la red."""
import argparse, csv, datetime as dt, re, statistics as st, sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

def leer(ruta, hoja=None):
    ext = Path(ruta).suffix.lower()
    if ext in (".csv", ".tsv", ".txt"):
        crudo = Path(ruta).read_bytes()
        try: txt = crudo.decode("utf-8-sig")
        except UnicodeDecodeError: txt = crudo.decode("cp1252")
        cab = txt.split("\n", 1)[0]
        sep = max(";\t,", key=cab.count)
        filas = list(csv.reader(txt.splitlines(), delimiter=sep))
    elif ext in (".xlsx", ".xlsm"):
        import openpyxl
        wb = openpyxl.load_workbook(ruta, data_only=True, read_only=True)
        if hoja and hoja not in wb.sheetnames: sys.exit(f"No existe la pestaña «{hoja}». Hay: {', '.join(wb.sheetnames)}")
        filas = [list(f) for f in (wb[hoja] if hoja else wb.worksheets[0]).iter_rows(values_only=True)]
    else: sys.exit("Formato no admitido: usa .xlsx, .csv o .tsv")
    filas = [f for f in filas if any(c not in (None, "") for c in f)]
    if len(filas) < 2: sys.exit("La hoja no tiene datos.")
    cab = [str(c).strip() if c is not None else "" for c in filas[0]]
    return cab, [dict(zip(cab, list(f) + [None] * (len(cab) - len(f)))) for f in filas[1:]]

def numero(v, decimal="coma"):
    if v is None or isinstance(v, bool): return None
    if isinstance(v, (int, float, Decimal)): return Decimal(str(v))
    s = re.sub(r"[\s\u00a0€$%]", "", str(v)).replace("−", "-")
    if not s: return None
    mil, dec = (".", ",") if decimal == "coma" else (",", ".")
    # separador de miles solo si agrupa de tres en tres; si no, el dato es ambiguo
    if not re.fullmatch(rf"-?(?:\d+|\d{{1,3}}(?:\{mil}\d{{3}})+)(?:\{dec}\d+)?", s): return None
    try: return Decimal(s.replace(mil, "").replace(dec, "."))
    except InvalidOperation: return None

def fecha(v):
    if isinstance(v, dt.datetime): return v.date()
    if isinstance(v, dt.date): return v
    s = str(v or "").strip()[:10]
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d/%m/%y"):
        try: return dt.datetime.strptime(s, f).date()
        except ValueError: pass

def limpio(v, n=60):
    """Celda -> texto seguro en Markdown: sin enlaces, imágenes, HTML ni saltos que rompan la tabla."""
    s = " ".join(str("" if v is None else v).split())
    s = re.sub(r"(?:https?://|www\.)\S+", "[enlace quitado]", s, flags=re.I)
    s = "".join(c for c in s if c.isprintable())
    s = s[:n] + ("…" if len(s) > n else "")
    return re.sub(r"([\\`*_\[\]<>|!#])", r"\\\1", s) or "(vacío)"

def es(x, dec=None):
    x = Decimal(x)
    if dec is None: dec = 0 if x == x.to_integral_value() else 2
    x = x.quantize(Decimal(1).scaleb(-dec), ROUND_HALF_UP)
    return f"{x:,.{dec}f}".replace(",", "·").replace(".", ",").replace("·", ".")

def pct(a, b):
    if a is None or b is None or b == 0: return None
    return (a - b) / abs(b) * 100
def spct(p): return "sin comparación" if p is None else f"{'+' if p > 0 else ''}{es(p, 1)} %"

def construir(cab, filas, o):
    sumas, medias = o.suma, o.media
    for c in [o.fecha, *sumas, *medias, *([o.por] if o.por else [])]:
        if c not in cab: sys.exit(f"No encuentro la columna «{c}». Hay: {', '.join(c for c in cab if c)}")
    if not sumas + medias: sys.exit("Indica al menos una métrica con --suma o --media.")
    lunes = lambda d: d - dt.timedelta(days=d.weekday())
    ini = lunes(o.hoy) - dt.timedelta(days=7); avisos = []
    sem = defaultdict(list); malas = futuras = curso = 0; raros = defaultdict(int); vistas = defaultdict(int)
    for f in filas:
        d = fecha(f[o.fecha])
        if d is None: malas += 1; continue
        if d > o.hoy: futuras += 1; continue
        if d >= ini + dt.timedelta(days=7): curso += 1; continue
        vistas[tuple(str(x) for x in f.values())] += 1
        r = {"d": d, "por": f.get(o.por) if o.por else None}
        for m in sumas + medias:
            r[m] = numero(f[m], o.decimal)
            if r[m] is None and lunes(d) == ini: raros[m] += 1
        sem[lunes(d)].append(r)
    if not sem[ini]: sys.exit(f"Sin filas en la semana del {ini:%d/%m/%Y}: no se genera informe.")
    prev = ini - dt.timedelta(days=7)
    def val(w, m, sub=None):
        x = [r[m] for r in sem.get(w, []) if r[m] is not None and (sub is None or r["por"] == sub)]
        if not x: return None
        return sum(x) if m in sumas else sum(x) / len(x)
    if malas: avisos.append(f"{malas} filas sin fecha reconocible, fuera del cálculo.")
    if futuras: avisos.append(f"{futuras} filas con fecha posterior a hoy, fuera del cálculo.")
    if curso: avisos.append(f"{curso} filas de la semana en curso, fuera hasta que termine.")
    for m, n in raros.items(): avisos.append(f"«{limpio(m)}»: {n} celdas de la semana vacías o no numéricas, sin contar.")
    dup = sum(n - 1 for n in vistas.values() if n > 1)
    if dup: avisos.append(f"{dup} filas idénticas repetidas. Se han contado; revisa si sobran.")
    dias = len({r["d"] for r in sem[ini]}); dprev = len({r["d"] for r in sem.get(prev, [])})
    if dprev and dias < dprev: avisos.append(f"La semana tiene datos de {dias} días y la anterior de {dprev}: la comparación puede engañar.")
    kpis = []
    for m in sumas + medias:
        a, b = val(ini, m), val(prev, m)
        hist = [v for k in range(1, 5) if (v := val(ini - dt.timedelta(days=7 * k), m)) is not None]
        med = sum(hist) / len(hist) if hist else None; p = pct(a, b)
        if p is None or len(hist) < 3: lec = "sin historial suficiente"
        else:
            margen = max(2 * st.stdev(map(float, hist)), abs(float(med)) * .03)
            x = float(a - med)
            lec = "estable" if abs(x) <= margen else ("mejor" if (x > 0) != (m in o.menos) else "peor") + " de lo habitual"
        kpis.append((m, a, b, p, med, len(hist), lec))
    m0, a0, b0, p0, *_ , lec0 = kpis[0]
    L = [f"# Informe semanal · {ini:%d/%m/%Y} – {ini + dt.timedelta(days=6):%d/%m/%Y}", ""]
    if a0 is None: L += [f"**{limpio(m0)}: sin datos numéricos esta semana.**", ""]
    else: L += [f"**{limpio(m0)}: {es(a0)}{'' if p0 is None else f', {spct(p0)} frente a la semana anterior'} ({lec0}).**", ""]
    L += ["## Cifras clave", "", "| Métrica | Semana | Anterior | Cambio | Media previa | Lectura |", "|---|--:|--:|--:|--:|---|"]
    for m, a, b, p, med, n, lec in kpis:
        L.append(f"| {limpio(m)}{' (media)' if m in medias else ''} | {'—' if a is None else es(a)} | {'—' if b is None else es(b)} | {spct(p)} | {'—' if med is None else es(med) + f' ({n} sem.)'} | {lec} |")
    if o.por and m0 in sumas and b0 is not None and a0 is not None:
        gr = {r["por"] for w in (ini, prev) for r in sem[w]}
        z = Decimal(0)
        t = sorted(((g, val(ini, m0, g) or z, val(prev, m0, g) or z) for g in gr), key=lambda x: (-abs(x[1] - x[2]), str(x[0])))
        assert sum(x[1] - x[2] for x in t) == a0 - b0
        L += ["", f"## Dónde está el cambio de {limpio(m0)}", "", f"| {limpio(o.por)} | Semana | Anterior | Diferencia |", "|---|--:|--:|--:|"]
        sg = lambda x: ("+" if x > 0 else "") + es(x)
        for g, x, y in t[:5]: L.append(f"| {limpio(g)} | {es(x)} | {es(y)} | {sg(x - y)} |")
        if len(t) > 5:
            x, y = sum(q[1] for q in t[5:]), sum(q[2] for q in t[5:]); L.append(f"| Otros ({len(t) - 5}) | {es(x)} | {es(y)} | {sg(x - y)} |")
        L.append(f"| **Total** | {es(a0)} | {es(b0)} | {sg(a0 - b0)} |")
    L += ["", "## Siguiente paso", "", "_Por redactar: una acción que salga de estas cifras._", "", "## Avisos sobre los datos", ""]
    L += [f"- {x}" for x in avisos] or ["- Ninguno."]
    return "\n".join(L) + "\n"

def main(argv=None):
    lista = lambda s: [x.strip() for x in s.split(",") if x.strip()]
    a = argparse.ArgumentParser(); a.add_argument("archivo"); a.add_argument("--fecha", required=True)
    a.add_argument("--suma", type=lista, default=[]); a.add_argument("--media", type=lista, default=[]); a.add_argument("--por"); a.add_argument("--hoja")
    a.add_argument("--menos-es-mejor", dest="menos", type=lista, default=[]); a.add_argument("--decimal", choices=["coma", "punto"], default="coma")
    a.add_argument("--hoy", type=dt.date.fromisoformat, default=dt.date.today()); o = a.parse_args(argv)
    sys.stdout.write(construir(*leer(o.archivo, o.hoja), o))
if __name__ == "__main__": main()
