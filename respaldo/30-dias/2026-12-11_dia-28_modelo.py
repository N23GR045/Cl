# Día 28 · Dashboard de negocio de Reparto de Deudas
# Reproduce el modelo del día 23 (mismas fórmulas que la hoja Modelo) y junta
# los datos de los días 22-27. DATO = con fuente y fecha; HIPÓTESIS = supuesto.
import json, sys
from datetime import datetime, timezone

ESC = ["Conservador", "Base", "Optimista"]
S = {  # hoja Supuestos del día 23
    "inicio": [10, 10, 10], "nuevas_ene": [5, 20, 100], "crec": [.05, .25, .50],
    "ret": [.07, .12, .15], "circulo": [.7, .7, .7], "mes_sync": [7, 4, 3],
    "pct_sync": [.3, .3, .3], "mb_mes": [5, 5, 5], "kb_usuario": [50, 50, 50]}
P = {"mau": 50000, "db_mb": 500, "egress_gb": 5,  # Supabase Free (DATO)
     "pro": 25, "pro_mau": 100000, "mau_extra": .00325, "pro_gb": 250, "gb_extra": .09}

modelo = []
for i, e in enumerate(ESC):
    inst_prev = None
    for m in range(1, 13):
        nuevas = S["nuevas_ene"][i] * (1 + S["crec"][i]) ** (m - 1)
        inst = (S["inicio"][i] if inst_prev is None else inst_prev) + nuevas
        act = nuevas + S["inicio"][i] * S["circulo"][i]
        if inst_prev is not None:
            act += (inst_prev - S["inicio"][i]) * S["ret"][i]
        sync = act * S["pct_sync"][i] if m >= S["mes_sync"][i] else 0
        gb = sync * S["mb_mes"][i] / 1024
        mb = inst * S["pct_sync"][i] * S["kb_usuario"][i] / 1024 if m >= S["mes_sync"][i] else 0
        uso = max(sync / P["mau"], gb / P["egress_gb"], mb / P["db_mb"])
        plan = "Sin servidor" if sync == 0 else ("Free" if uso <= 1 else "Pro")
        coste = (P["pro"] + max(0, sync - P["pro_mau"]) * P["mau_extra"]
                 + max(0, gb - P["pro_gb"]) * P["gb_extra"]) if plan == "Pro" else 0
        modelo.append({"mes": f"2027-{m:02d}-01", "escenario": e, "nuevas": round(nuevas, 1),
                       "instaladas": round(inst), "activos": round(act), "con_sync": round(sync),
                       "egress_gb": round(gb, 3), "uso_techo": round(uso, 4), "plan": plan,
                       "coste_usd": round(coste, 2)})
        inst_prev = inst

# comprobación contra los días 23 y 24
dic = {r["escenario"]: r for r in modelo if r["mes"] == "2027-12-01"}
assert [dic[e]["activos"] for e in ESC] == [21, 342, 11222], dic
assert [dic[e]["instaladas"] for e in ESC] == [90, 1094, 25759], dic

riesgo = [  # día 24, hoja Impacto (×3,5 terceros nombrados: HIPÓTESIS)
    {"escenario": "Conservador", "expuestas_i1": 95, "expuestas_con_retencion": 22, "afectados_i2": 74},
    {"escenario": "Base", "expuestas_i1": 1149, "expuestas_con_retencion": 359, "afectados_i2": 1197},
    {"escenario": "Optimista", "expuestas_i1": 27047, "expuestas_con_retencion": 11783, "afectados_i2": 39277}]

limites = [
    {"servicio": "Supabase Free", "limite": "Egress", "valor": 5, "unidad": "GB/mes", "tipo": "DATO", "fuente": "supabase.com/pricing", "fecha": "2026-12-10"},
    {"servicio": "Supabase Free", "limite": "Usuarios activos (MAU)", "valor": 50000, "unidad": "MAU", "tipo": "DATO", "fuente": "supabase.com/pricing", "fecha": "2026-12-10"},
    {"servicio": "Supabase Free", "limite": "Base de datos", "valor": 500, "unidad": "MB", "tipo": "DATO", "fuente": "supabase.com/pricing", "fecha": "2026-12-10"},
    {"servicio": "Supabase Free", "limite": "Pausa por inactividad", "valor": 7, "unidad": "días", "tipo": "DATO", "fuente": "supabase.com/pricing", "fecha": "2026-12-10"},
    {"servicio": "Supabase Pro", "limite": "Cuota base", "valor": 25, "unidad": "USD/mes", "tipo": "DATO", "fuente": "supabase.com/pricing", "fecha": "2026-12-10"},
    {"servicio": "Supabase Pro", "limite": "Egress extra", "valor": 0.09, "unidad": "USD/GB", "tipo": "DATO", "fuente": "supabase.com/pricing", "fecha": "2026-12-10"},
    {"servicio": "Android Developer Console", "limite": "Cuenta de distribución completa", "valor": 25, "unidad": "USD", "tipo": "DATO", "fuente": "support.google.com/android-developer-console/answer/16561738", "fecha": "2026-12-10"},
    {"servicio": "Android Developer Console", "limite": "Cuenta limitada (gratis)", "valor": 50, "unidad": "dispositivos", "tipo": "DATO", "fuente": "support.google.com/android-developer-console/answer/16561738", "fecha": "2026-12-10"},
    {"servicio": "Reparto de Deudas", "limite": "Egress por usuario con sync", "valor": 5, "unidad": "MB/mes", "tipo": "HIPÓTESIS", "fuente": "Día 22 (rango 2–20)", "fecha": "2026-12-05"},
    {"servicio": "Reparto de Deudas", "limite": "Usuarios que activan la sync", "valor": 30, "unidad": "%", "tipo": "HIPÓTESIS", "fuente": "Día 22 (rango 10–60)", "fecha": "2026-12-05"},
    {"servicio": "Reparto de Deudas", "limite": "Personas nombradas por usuario (neto)", "valor": 3.5, "unidad": "×", "tipo": "HIPÓTESIS", "fuente": "Día 24 (rango 2–5)", "fecha": "2026-12-07"}]

etica = [
    {"regla": "E01", "texto": "Local por defecto, sin cuenta", "estado": "Por comprobar en código"},
    {"regla": "E02", "texto": "Solo alias e importe por persona", "estado": "Por comprobar en código"},
    {"regla": "E03", "texto": "Sin contactos, ubicación ni llamadas", "estado": "Por comprobar en código"},
    {"regla": "E04", "texto": "Aviso en notas libres", "estado": "Pendiente"},
    {"regla": "E05", "texto": "Resumen compartido mínimo, con vista previa", "estado": "Pendiente"},
    {"regla": "E06", "texto": "Sin ranking de pagadores", "estado": "Cumple por diseño"},
    {"regla": "E07", "texto": "Borrar todo en 2 toques", "estado": "Pendiente"},
    {"regla": "E08", "texto": "Exportar JSON y CSV con aviso", "estado": "Por comprobar en código"},
    {"regla": "E09", "texto": "Borrar inactivos a los 12 meses", "estado": "Aplica al añadir sync"},
    {"regla": "E10", "texto": "Analítica apagada por defecto", "estado": "Aplica al añadir analítica"},
    {"regla": "E11", "texto": "Errores sin datos personales", "estado": "Aplica al añadir Sentry"},
    {"regla": "E12", "texto": "Sin IA de terceros sobre deudas", "estado": "Cumple por diseño"}]

campana = [  # día 25
    {"opcion": "B · Orgánica + puerta de seguridad", "nota": 7.3, "horas": 44.5, "euros": 0},
    {"opcion": "A · No hacer nada", "nota": 7.0, "horas": 0, "euros": 0},
    {"opcion": "C · Google Ads (solo en papel)", "nota": 4.7, "horas": None, "euros": None}]

out = {"modelo": modelo, "riesgo": riesgo, "limites": limites, "etica": etica, "campana": campana,
       "meta": [{"label": "modelo_dia28.py", "value": open(sys.argv[0], encoding="utf-8").read(), "type": "code", "lang": "python"},
                {"label": "Entradas", "value": "Supuestos del día 23; tablas de los días 24, 25 y 27; precios consultados el 10-12-2026"},
                {"label": "Generado", "value": datetime.now(timezone.utc).isoformat(timespec="seconds")}]}
json.dump(out, open("datos_dia28.json", "w", encoding="utf-8"), ensure_ascii=False)
for e in ESC:
    cr = next((r["mes"] for r in modelo if r["escenario"] == e and r["uso_techo"] > 1), None)
    print(e, dic[e]["activos"], dic[e]["instaladas"], "cruce:", cr, "coste:", sum(r["coste_usd"] for r in modelo if r["escenario"] == e),
          "uso dic:", dic[e]["uso_techo"])
