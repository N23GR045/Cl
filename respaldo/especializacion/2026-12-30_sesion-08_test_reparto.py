import collections, copy, pytest
from hypothesis import given, settings, strategies as st, HealthCheck
from reparto import repartir, repartir_iguales, repartir_por_importes, saldos, TOPE_CENT
from deudas import simplificar_deudas

settings.register_profile("fijo", derandomize=True, max_examples=300, suppress_health_check=[HealthCheck.too_slow])
settings.load_profile("fijo")

NOMBRES = ["Ana", "Bea", "Carlos", "Dani", "Eva", "Íker", "Lúa"]
pesos_st = st.dictionaries(st.sampled_from(NOMBRES), st.integers(1, 50), min_size=1, max_size=7)
total_st = st.integers(-10**9, 10**9)

def exacta(total, pesos, p):
    W = sum(pesos.values()); return total * pesos[p], W

# --- CA1, CA2
@given(total_st, pesos_st)
def test_suma_exacta_y_cuota(total, pesos):
    r = repartir(total, pesos, "g1")
    assert sum(r.values()) == total and set(r) == set(pesos)
    for p in pesos:
        num, W = exacta(total, pesos, p)
        assert num // W <= r[p] <= -(-num // W)

def test_ejemplos_concretos():
    assert repartir_iguales(9000, ["Ana", "Bea", "Carlos"], "cena") == {"Ana": 3000, "Bea": 3000, "Carlos": 3000}
    r = repartir_iguales(1000, ["Ana", "Bea", "Carlos"], "taxi")
    assert sorted(r.values()) == [333, 333, 334]
    assert repartir(1001, {"Ana": 1, "Bea": 1}, "x") in ({"Ana": 501, "Bea": 500}, {"Ana": 500, "Bea": 501})

# --- CA3
def test_resto_mayor_gana():
    # 100 con pesos 1,2: exactas 33,33 y 66,66 → el resto mayor (Bea) se lleva el céntimo
    assert repartir(100, {"Ana": 1, "Bea": 2}, "g") == {"Ana": 33, "Bea": 67}
    # pesos 3/3/4 de 101: 30,3 / 30,3 / 40,4 → sobra 1, restos 0,3/0,3/0,4 → Carlos
    assert repartir(101, {"Ana": 3, "Bea": 3, "Carlos": 4}, "g") == {"Ana": 30, "Bea": 30, "Carlos": 41}

def test_resto_mayor_gana_al_historial():
    h = {"Ana": 0, "Bea": 50}
    assert repartir(100, {"Ana": 1, "Bea": 2}, "g", h) == {"Ana": 33, "Bea": 67}

# --- CA4
@given(total_st, pesos_st, st.randoms(use_true_random=False))
def test_determinista_y_sin_orden(total, pesos, rnd):
    items = list(pesos.items()); rnd.shuffle(items)
    assert repartir(total, dict(items), "g7") == repartir(total, pesos, "g7")

# --- CA5
def test_empates_rotan_sin_historial():
    extra = collections.Counter()
    for i in range(300):
        r = repartir_iguales(100, ["Ana", "Bea", "Carlos"], f"gasto-{i:04d}")
        extra[max(r, key=r.get)] += 1
    assert all(70 <= extra[p] <= 130 for p in ["Ana", "Bea", "Carlos"]), extra

def test_empate_no_depende_de_posicion():
    ganadores = {max((r := repartir_iguales(100, ["Ana", "Bea", "Carlos"], f"id{i}")), key=r.get) for i in range(30)}
    assert len(ganadores) == 3

# --- CA6
@given(st.lists(st.integers(1, 10**6), min_size=1, max_size=60), st.lists(st.sampled_from(NOMBRES), min_size=2, max_size=7, unique=True))
def test_historial_justo(totales, personas):
    h = {p: 0 for p in personas}
    for i, t in enumerate(totales):
        r = repartir_iguales(t, personas, f"g{i}", h)
        base = t // len(personas)
        for p in personas: h[p] += r[p] - base
    assert max(h.values()) - min(h.values()) <= 1

def test_historial_prioriza_al_que_menos_lleva():
    r = repartir_iguales(100, ["Ana", "Bea", "Carlos"], "g", {"Ana": 5, "Bea": 2, "Carlos": 5})
    assert r == {"Ana": 33, "Bea": 34, "Carlos": 33}

def test_historial_parcial_cuenta_como_cero():
    r = repartir_iguales(100, ["Ana", "Bea", "Carlos"], "g", {"Ana": 1, "Bea": 1})
    assert r["Carlos"] == 34

# --- CA7
@given(total_st, pesos_st)
def test_simetria(total, pesos):
    a, b = repartir(-total, pesos, "s"), repartir(total, pesos, "s")
    assert a == {p: -v for p, v in b.items()}

def test_cero():
    assert repartir(0, {"Ana": 1, "Bea": 3}, "z") == {"Ana": 0, "Bea": 0}

# --- CA8
@pytest.mark.parametrize("total", [1.0, "100", True, None])
def test_total_no_int(total):
    with pytest.raises(TypeError): repartir(total, {"Ana": 1}, "g")

def test_total_tope():
    repartir(TOPE_CENT, {"Ana": 1}, "g")
    with pytest.raises(ValueError): repartir(TOPE_CENT + 1, {"Ana": 1}, "g")
    with pytest.raises(ValueError): repartir(-TOPE_CENT - 1, {"Ana": 1}, "g")

@pytest.mark.parametrize("pesos,err", [
    ({}, ValueError), ({"Ana": 0}, ValueError), ({"Ana": -1}, ValueError), ({"Ana": True}, TypeError),
    ({"Ana": 1.5}, TypeError), ({"Ana": 1, "ana ": 1}, ValueError), ({"": 1}, ValueError), ({3: 1}, TypeError),
    ({"Ana": 10**6, "Bea": 1}, ValueError), ([("Ana", 1)], TypeError)])
def test_pesos_invalidos(pesos, err):
    with pytest.raises(err): repartir(100, pesos, "g")

def test_suma_pesos_en_el_tope():
    repartir(100, {"Ana": 10**6 - 1, "Bea": 1}, "g")

@pytest.mark.parametrize("gid,err", [("", ValueError), ("  ", ValueError), (7, TypeError), (None, TypeError)])
def test_gasto_id(gid, err):
    with pytest.raises(err): repartir(100, {"Ana": 1}, gid)

# Ronda 2: retirado ({"Ana": -1}, ValueError) porque CA14 admite historial negativo.
@pytest.mark.parametrize("h,err", [([], TypeError), ({"Ana": 1.0}, TypeError), ({"Ana": True}, TypeError)])
def test_historial_invalido(h, err):
    with pytest.raises(err): repartir(100, {"Ana": 1, "Bea": 1}, "g", h)

def test_no_modifica_entrada():
    p, h = {"Ana": 1, "Bea": 2}, {"Ana": 0}
    cp, ch = copy.deepcopy(p), copy.deepcopy(h)
    repartir(100, p, "g", h)
    assert p == cp and h == ch

def test_iguales_valida_lista():
    with pytest.raises(TypeError): repartir_iguales(100, "Ana", "g")
    with pytest.raises(ValueError): repartir_iguales(100, ["Ana", "Ana"], "g")

# --- CA9
def test_importes():
    assert repartir_por_importes(1000, {"Ana": 600, "Bea": 400}) == {"Ana": 600, "Bea": 400}
    with pytest.raises(ValueError, match="1 céntimo"): repartir_por_importes(1000, {"Ana": 600, "Bea": 399})
    with pytest.raises(ValueError): repartir_por_importes(1000, {"Ana": 1100, "Bea": -100})
    with pytest.raises(TypeError): repartir_por_importes(1000, {"Ana": 600.0, "Bea": 400})

# --- CA10
gasto_st = st.tuples(st.text("abc", min_size=1, max_size=4), st.sampled_from(NOMBRES), st.integers(-10**6, 10**7), pesos_st)

# Ronda 3: ids únicos (CA20 rechaza gastos repetidos; antes el generador podía repetir «a»).
@given(st.lists(gasto_st, max_size=12, unique_by=lambda g: g[0]))
def test_integracion_con_simplificar(gastos):
    s = saldos(gastos)
    assert sum(s.values()) == 0
    for d, a, c in simplificar_deudas(s):
        s[d] += c; s[a] -= c
    assert all(v == 0 for v in s.values())

def test_saldos_ejemplo():
    g = [("cena", "Ana", 9000, {"Ana": 1, "Bea": 1, "Carlos": 1})]
    assert saldos(g) == {"Ana": 6000, "Bea": -3000, "Carlos": -3000}

# --- CA11
@given(st.integers(0, 10**7), pesos_st)
def test_alabama_acotada(total, pesos):
    a, b = repartir(total, pesos, "g"), repartir(total + 1, pesos, "g")
    assert all(b[p] >= a[p] - 1 for p in pesos)

def test_alabama_existe():
    # Documenta que el método SÍ puede bajar una parte al subir el total.
    hallado = False
    for t in range(1, 400):
        pesos = {"Ana": 3, "Bea": 5, "Carlos": 9}
        a, b = repartir(t, pesos, "g"), repartir(t + 1, pesos, "g")
        if any(b[p] < a[p] for p in pesos): hallado = True; break
    assert hallado
