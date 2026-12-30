import json, pathlib, pytest
from hypothesis import given, strategies as st
from reparto import repartir, repartir_iguales, repartir_por_importes, saldos, saldos_de_partes, TOPE_CENT, extras
from deudas import simplificar_deudas
P = {"Ana": 1, "Bea": 1, "Carlos": 1}

# CA12
def test_saldos_nombres_equivalentes():
    s = saldos([("cena", "Ana", 900, P), ("taxi", "ana", 300, {"ana ": 1, "Bea": 1, "Carlos": 1})])
    assert set(s) == {"Ana", "Bea", "Carlos"} and sum(s.values()) == 0
    simplificar_deudas(s)

@pytest.mark.parametrize("pag,err", [(None, TypeError), (7, TypeError), ("", ValueError)])
def test_saldos_pagador_invalido(pag, err):
    with pytest.raises(err): saldos([("g", pag, 900, P)])

# CA13
def test_saldos_de_partes_respeta_lo_mostrado():
    h = {"Ana": 0, "Bea": 3, "Carlos": 3}
    partes = repartir(100, P, "g0", h)
    assert partes["Ana"] == 34
    s = saldos_de_partes([("g0", "Bea", 100, partes)])
    assert s == {"Ana": -34, "Bea": 67, "Carlos": -33}

def test_saldos_de_partes_cuadra():
    with pytest.raises(ValueError): saldos_de_partes([("g", "Ana", 100, {"Ana": 50, "Bea": 49})])
    with pytest.raises(TypeError): saldos_de_partes([("g", "Ana", 100, {"Ana": 50.0, "Bea": 50})])

def test_importes_entran_en_saldos():
    imp = repartir_por_importes(3_000_000, {"Ana": 3_000_000, "Bea": 0})
    assert saldos_de_partes([("piso", "Bea", 3_000_000, imp)]) == {"Ana": -3_000_000, "Bea": 3_000_000}

# CA14
def test_extras_con_signo():
    assert extras(100, P, {"Ana": 34, "Bea": 33, "Carlos": 33}) == {"Ana": 1, "Bea": 0, "Carlos": 0}
    assert extras(-100, P, {"Ana": -33, "Bea": -33, "Carlos": -34}) == {"Ana": 0, "Bea": 0, "Carlos": -1}

def test_reembolso_devuelve_el_extra_a_quien_lo_pago():
    h = {"Ana": 1, "Bea": 0, "Carlos": 0}
    r = repartir_iguales(-100, ["Ana", "Bea", "Carlos"], "devolucion", h)
    assert r["Ana"] == -34

@given(st.lists(st.integers(-10**6, 10**6), min_size=1, max_size=60), st.lists(st.sampled_from(["Ana", "Bea", "Carlos", "Dani", "Eva"]), min_size=2, max_size=5, unique=True))
def test_historial_justo_con_signo(totales, personas):
    pesos = {p: 1 for p in personas}; h = {p: 0 for p in personas}
    for i, t in enumerate(totales):
        r = repartir(t, pesos, f"g{i}", h)
        for p, e in extras(t, pesos, r).items(): h[p] += e
    assert max(h.values()) - min(h.values()) <= 1

# CA15
def test_cuota_numeros_grandes():
    pesos = {"Ana": 972159, "Bea": 4116, "Carlos": 23725}
    assert repartir(91285468805, pesos, "g") == {"Ana": 88743990068, "Bea": 375730990, "Carlos": 2165747747}

@given(st.integers(-TOPE_CENT, TOPE_CENT), st.dictionaries(st.sampled_from(["Ana", "Bea", "Carlos"]), st.integers(1, 333_333), min_size=1))
def test_cuota_todo_el_rango(total, pesos):
    r = repartir(total, pesos, "g"); W = sum(pesos.values())
    assert sum(r.values()) == total
    assert all(total * w // W <= r[p] <= -(-total * w // W) for p, w in pesos.items())

# CA16
@pytest.mark.parametrize("nombre", ["Ana\x00", "\ufeffAna", "A\u200bna", "Ana\ud800", "Ana\t"])
def test_nombres_con_caracteres_raros(nombre):
    with pytest.raises(ValueError): repartir(100, {nombre: 1}, "g")

def test_gasto_id_con_control():
    with pytest.raises(ValueError): repartir(100, {"Ana": 1}, "g\x07")

def test_normalizacion_portable_sin_casefold():
    repartir(100, {"Straße": 1, "STRASSE": 1}, "g")  # distintos, como en JS
    with pytest.raises(ValueError): repartir(100, {"ΣΊΣΥΦΟΣ": 1, "σίσυφος": 1}, "g")

def test_vectores_dorados():
    for v in json.loads(pathlib.Path("vectores_dorados.json").read_text()):
        assert repartir(v["total"], v["pesos"], v["gasto_id"]) == v["partes"]

# CA17
def test_historial_duplicado_o_vacio():
    with pytest.raises(ValueError): repartir_iguales(100, ["Ana", "Bea"], "g", {"Ana": 9, "ana": 0})
    with pytest.raises(ValueError): repartir_iguales(100, ["Ana", "Bea"], "g", {"": 0})
    with pytest.raises(TypeError): repartir_iguales(100, ["Ana", "Bea"], "g", {7: 0})

# CA18
def test_importes_tope_signo_vacio():
    with pytest.raises(ValueError): repartir_por_importes(TOPE_CENT + 1, {"Ana": TOPE_CENT + 1})
    assert repartir_por_importes(-1000, {"Ana": -600, "Bea": -400}) == {"Ana": -600, "Bea": -400}
    with pytest.raises(ValueError): repartir_por_importes(-1000, {"Ana": -1100, "Bea": 100})
    with pytest.raises(ValueError): repartir_por_importes(1000, {})
    with pytest.raises(TypeError): repartir_por_importes(1000, [("Ana", 1000)])

# CA19
def test_saldos_tope_acumulado():
    g = [(f"g{i}", "Ana", TOPE_CENT, {"Ana": 1, "Bea": 1}) for i in range(3)]
    with pytest.raises(ValueError, match="acumulado"): saldos(g)
