import pytest
from reparto import repartir_iguales, TOPE_CENT
# Ronda 3: lo encontró el sensor de mutantes (mutante «historial sin tope» vivo).
def test_historial_tope():
    repartir_iguales(100, ["Ana", "Bea"], "g", {"Ana": TOPE_CENT, "Bea": -TOPE_CENT})
    with pytest.raises(ValueError): repartir_iguales(100, ["Ana", "Bea"], "g", {"Ana": TOPE_CENT + 1})

# --- Ronda 3 (segunda revisión en frío)
import json, pathlib
from reparto import repartir, saldos_de_partes

@pytest.mark.parametrize("gastos,err", [
    ([("r", "Ana", 0, {"Ana": 500, "Bea": -500})], ValueError),
    ([("cena", "Ana", 900, {"Bea": 900}), ("cena", "Ana", 900, {"Bea": 900})], ValueError),
    ([("Cena ", "Ana", 900, {"Bea": 900}), ("cena", "Ana", 900, {"Bea": 900})], ValueError),
    ([(None, "Ana", 900, {"Bea": 900})], TypeError),
    ([("g\x00", "Ana", 900, {"Bea": 900})], ValueError),
    ([("g", "Ana", 10**20, {"Bea": 10**20})], ValueError),
    ([("g", "Ana", 100, {"Ana": 150, "Bea": -50})], ValueError),
])
def test_saldos_de_partes_valida(gastos, err):
    with pytest.raises(err): saldos_de_partes(gastos)

def test_pesos_distintos_sin_cota_documentado():
    h = {"Ana": 0, "Bea": 0}
    for i in range(60):
        r = repartir(1, {"Ana": 1, "Bea": 4}, f"g{i}", h)
        h["Ana"] += r["Ana"]; h["Bea"] += r["Bea"] - 0
    assert h["Bea"] - h["Ana"] > 1  # el resto mayor manda: Bea se lleva siempre el céntimo

@pytest.mark.parametrize("nombre", ["\ua7cbna", "Ana\ue000"])
def test_rechaza_sin_asignar_o_privado(nombre):
    with pytest.raises(ValueError): repartir(100, {nombre: 1}, "g")

@pytest.mark.parametrize("nombre", ["👩\u200d💻 Ana", "Mohammad\u200cReza", "🇪🇸 Bea"])
def test_acepta_zwj_zwnj(nombre):
    assert repartir(100, {nombre: 1, "Lúa": 1}, "g")[nombre] in (50,)

def test_vectores_dorados_r3():
    for v in json.loads(pathlib.Path("vectores_dorados_r3.json").read_text()):
        assert repartir(v["total"], v["pesos"], v["gasto_id"], v.get("historial")) == v["partes"]
