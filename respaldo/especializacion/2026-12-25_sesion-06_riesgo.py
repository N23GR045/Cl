"""Especialización · Sesión 6 · Flujo «analiza el riesgo de este proyecto».
Caso: Reparto de Deudas (supuestos de los días 15-24 del Entrenamiento 30 días;
el repo real no estaba disponible). Sin datos reales: todo son supuestos etiquetados.

Tres ramas con un contrato común (riesgo_id): STRIDE, impacto (FAIR simplificado,
Monte Carlo) y normativa (aplicabilidad RGPD / PSD2 / DORA por escenario).
"""
import random, statistics, json

SEMILLA = 2026
N = 20000
VALOR_HORA = 25  # HIPÓTESIS: coste de oportunidad de una hora tuya (€). Rango razonable 0-40.

# ---------- Rama 3 · Normativa: aplicabilidad por rasgos del proyecto ----------
def aplicabilidad(r):
    """r: dict de rasgos (bool). Devuelve {norma: (estado, motivo)}.
    Estados: 'no aplica', 'aplica', 'vigilar'. Solo criterio de trabajo, no dictamen."""
    out = {}
    # RGPD (Reglamento 2016/679)
    if r["servidor_propio"] or r["analitica"]:
        out["RGPD"] = ("aplica", "Tratas datos de terceros en tu infraestructura: responsable (arts. 5, 25, 32, 33 y 34)")
    else:
        out["RGPD"] = ("no aplica", "Cada usuario apunta en su móvil: actividad doméstica (art. 2.2.c); tú no accedes a los datos")
    # PSD2 (Directiva 2015/2366) y su sustituto PSD3/PSR
    if r["custodia_fondos"] or r["inicia_pagos"] or r["lee_cuentas"]:
        out["PSD2"] = ("aplica", "Servicio de pago del anexo I (incluidos iniciación PIS e información AIS): hace falta autorización y SCA")
    elif r["enlace_pago_terceros"]:
        out["PSD2"] = ("no aplica", "Abres la app de pago de otro (Bizum, banco): el servicio de pago lo presta él; tú no tocas fondos")
    else:
        out["PSD2"] = ("no aplica", "La app solo apunta deudas: no hay operación de pago")
    out["PSD3/PSR"] = ("vigilar", "Adoptados por el Parlamento el 15-12-2026; aplicación prevista hacia finales de 2028")
    # DORA (Reglamento 2022/2554): solo entidades financieras del art. 2.1
    if r["custodia_fondos"] or r["inicia_pagos"] or r["lee_cuentas"]:
        out["DORA"] = ("aplica", "Serías entidad de pago o proveedor AIS (art. 2.1.b y c): marco TIC, incidentes y terceros")
    else:
        out["DORA"] = ("no aplica", "No eres entidad financiera del art. 2.1; Supabase o GitHub no te meten en DORA")
    return out

RASGOS = {
    "E0 · Hoy (local, APK por Releases)": dict(servidor_propio=False, analitica=False, custodia_fondos=False,
                                              inicia_pagos=False, lee_cuentas=False, enlace_pago_terceros=False),
    "E1 · Con sync en Supabase": dict(servidor_propio=True, analitica=False, custodia_fondos=False,
                                      inicia_pagos=False, lee_cuentas=False, enlace_pago_terceros=False),
    "E2 · Botón «Pagar con Bizum»": dict(servidor_propio=True, analitica=False, custodia_fondos=False,
                                         inicia_pagos=False, lee_cuentas=False, enlace_pago_terceros=True),
    "E3 · La app inicia el pago": dict(servidor_propio=True, analitica=False, custodia_fondos=False,
                                       inicia_pagos=True, lee_cuentas=False, enlace_pago_terceros=False),
}

# ---------- Rama 1 · STRIDE + Rama 2 · Impacto ----------
# (min, moda, max). frec = sucesos/año; horas = tu tiempo de respuesta; directo = € que alguien pierde.
# 'desde' = primer escenario donde existe; 'control' = factor sobre la frecuencia tras el control.
RIESGOS = [
    dict(id="R01", stride="S", desde=0, riesgo="APK falso reenviado por chat", frec=(0.02, 0.05, 0.2),
         horas=(8, 11, 20), directo=(0, 0, 0), expuestas=1197, control="Solo Releases + huella SHA-256", f=0.3),
    dict(id="R02", stride="E", desde=0, riesgo="Cuenta de GitHub o workflow comprometido", frec=(0.01, 0.03, 0.1),
         horas=(8, 11, 24), directo=(0, 0, 0), expuestas=1197, control="2FA, acciones por lockfile, main protegida", f=0.3),
    dict(id="R03", stride="I", desde=0, riesgo="Copia JSON en claro filtrada", frec=(0.2, 0.5, 2.0),
         horas=(2, 6, 8), directo=(0, 0, 0), expuestas=6, control="Copia cifrada opcional, nombre sin personas", f=0.5),
    dict(id="R04", stride="T", desde=0, riesgo="Copia importada con importes falsos o XSS", frec=(0.05, 0.1, 0.5),
         horas=(3, 6, 10), directo=(0, 0, 0), expuestas=6, control="Esquema estricto + textContent + CSP", f=0.2),
    dict(id="R05", stride="D", desde=0, riesgo="Verificación de desarrolladores Android (2027) bloquea instalaciones",
         frec=(0.3, 0.7, 1.0), horas=(2, 4, 8), directo=(0, 0, 0), expuestas=0,
         control="Registrar la cuenta gratuita de distribución limitada antes del cambio", f=0.1),
    dict(id="R06", stride="I", desde=1, riesgo="Tablas sin RLS o clave service_role en el APK", frec=(0.05, 0.2, 0.6),
         horas=(12, 18, 30), directo=(0, 0, 0), expuestas=1149, control="RLS en todas las tablas + 10 pruebas en CI", f=0.1),
    dict(id="R07", stride="D", desde=1, riesgo="Supabase Free pausa el proyecto tras 7 días sin uso", frec=(1, 3, 6),
         horas=(0.25, 0.5, 1), directo=(0, 0, 0), expuestas=0, control="Aviso y reactivación; datos siguen en el móvil", f=0.5),
    dict(id="R08", stride="T", desde=2, riesgo="Enlace de pago con destinatario cambiado en una copia", frec=(0.01, 0.05, 0.2),
         horas=(2, 4, 8), directo=(10, 40, 300), expuestas=2, control="El enlace se genera en el móvil del acreedor, nunca se importa", f=0.2),
]
# E3: el coste dominante no es un incidente sino cumplir (autorización, SCA, DORA). HIPÓTESIS en horas/año.
CUMPLIMIENTO_E3_HORAS = (200, 400, 800)

def pert(rng, a, m, b):
    if a == b:
        return a
    alfa = 1 + 4 * (m - a) / (b - a)
    beta = 1 + 4 * (b - m) / (b - a)
    return a + rng.betavariate(alfa, beta) * (b - a)

def poisson(rng, lam):
    # Knuth: suficiente para lam pequeñas
    L, k, p = pow(2.718281828459045, -lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1

def simular(riesgo, residual=False, n=N, semilla=SEMILLA):
    rng = random.Random(f"{semilla}-{riesgo['id']}-{residual}")
    perdidas = []
    for _ in range(n):
        lam = pert(rng, *riesgo["frec"]) * (riesgo["f"] if residual else 1)
        k = poisson(rng, lam)
        total = 0.0
        for _ in range(k):
            total += pert(rng, *riesgo["horas"]) * VALOR_HORA + pert(rng, *riesgo["directo"])
        perdidas.append(total)
    perdidas.sort()
    return dict(media=statistics.fmean(perdidas), p90=perdidas[int(0.9 * n)],
                p99=perdidas[int(0.99 * n)], prob=sum(1 for x in perdidas if x > 0) / n)

def escenario(i, residual=False, n=N):
    """Pérdida anual total del escenario i sumando simulaciones (misma semilla por riesgo)."""
    activos = [r for r in RIESGOS if r["desde"] <= i]
    filas = {r["id"]: simular(r, residual, n) for r in activos}
    media = sum(f["media"] for f in filas.values())
    extra = 0
    if i == 3:
        a, m, b = CUMPLIMIENTO_E3_HORAS
        extra = (a + 4 * m + b) / 6 * VALOR_HORA  # media PERT
    return dict(media=media + extra, cumplimiento=extra, filas=filas,
                personas_max=max([r["expuestas"] for r in activos] + [0]))

if __name__ == "__main__":
    salida = {"valor_hora": VALOR_HORA, "escenarios": {}}
    for i, nombre in enumerate(RASGOS):
        inh, res = escenario(i), escenario(i, residual=True)
        salida["escenarios"][nombre] = dict(
            inherente=round(inh["media"]), residual=round(res["media"]), cumplimiento=round(inh["cumplimiento"]),
            personas_max=inh["personas_max"], normativa=aplicabilidad(RASGOS[nombre]),
            riesgos={k: dict(inh={x: round(y, 3) for x, y in v.items()},
                             res={x: round(y, 3) for x, y in res["filas"][k].items()})
                     for k, v in inh["filas"].items()})
    print(json.dumps(salida, ensure_ascii=False, indent=1))
