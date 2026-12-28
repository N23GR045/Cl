import itertools, random, pytest
from deudas import simplificar_deudas

def aplicar(saldos, transf):
    s = dict(saldos)
    for de, a, c in transf:
        s[de] += c; s[a] -= c
    return s

def test_ca1_vacio():
    assert simplificar_deudas({}) == []

def test_ca2_no_cuadra():
    with pytest.raises(ValueError, match="no cuadran"):
        simplificar_deudas({"Ana": 500, "Bea": -499})

@pytest.mark.parametrize("malo", [5.0, "5", True, None])
def test_ca3_tipo(malo):
    with pytest.raises(TypeError):
        simplificar_deudas({"Ana": malo, "Bea": 0})

def test_ca4_ca5_ca7_aleatorio():
    rnd = random.Random(7)
    for _ in range(500):
        n = rnd.randint(2, 9)
        vals = [rnd.randint(-20000, 20000) for _ in range(n - 1)]
        vals.append(-sum(vals))
        saldos = {f"P{i}": v for i, v in enumerate(vals)}
        t = simplificar_deudas(saldos)
        assert all(v == 0 for v in aplicar(saldos, t).values())
        assert len(t) <= max(0, sum(1 for v in vals if v) - 1)
        assert all(c > 0 and de != a for de, a, c in t)

def test_caso_cena_ficticia():
    # Cena ficticia: Ana pagó 90,00 €, a partes iguales entre 3
    saldos = {"Ana": 6000, "Bea": -3000, "Carlos": -3000}
    assert simplificar_deudas(saldos) == [("Bea", "Ana", 3000), ("Carlos", "Ana", 3000)]

def test_ca6_determinista_orden_entrada():
    base = [("Dani", -700), ("Ana", 400), ("Bea", 300), ("Carlos", 0)]
    salidas = {tuple(simplificar_deudas(dict(p))) for p in itertools.permutations(base)}
    assert len(salidas) == 1

def test_ca6_desempate_alfabetico():
    assert simplificar_deudas({"Zoe": -100, "Ana": -100, "Luis": 200}) == [("Ana", "Luis", 100), ("Zoe", "Luis", 100)]

def test_ca8_saldo_cero_no_aparece():
    t = simplificar_deudas({"Ana": 100, "Bea": -100, "Carlos": 0})
    assert all("Carlos" not in (de, a) for de, a, _ in t)
