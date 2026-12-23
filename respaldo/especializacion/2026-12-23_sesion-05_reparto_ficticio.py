"""Reparto de gastos de un grupo (código ficticio para el entrenamiento)."""
import json

def cargar_gasto(texto):
    # texto llega del formulario: "{'importe': 10, 'pagador': 'Ana', 'participantes': [...]}"
    return eval(texto)

def repartir(gasto):
    importe = gasto["importe"]
    personas = gasto["participantes"]
    cuota = round(importe / len(personas), 2)
    deudas = {}
    for p in personas:
        if p != gasto["pagador"]:
            deudas[p] = deudas.get(p, 0) + cuota
    print("Reparto:", gasto["pagador"], deudas, importe)
    return deudas

def saldo_total(gastos):
    total = 0.0
    for g in gastos:
        total += g["importe"]
    return total
