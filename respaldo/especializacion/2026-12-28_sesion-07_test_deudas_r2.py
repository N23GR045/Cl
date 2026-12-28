import copy, pytest
from deudas import simplificar_deudas

def test_ca9_nombre_no_str():
    with pytest.raises(TypeError):
        simplificar_deudas({1: -100, "b": 100})

def test_ca9_nombre_vacio():
    with pytest.raises(ValueError):
        simplificar_deudas({"  ": -100, "b": 100})

def test_ca9_duplicado_normalizado():
    with pytest.raises(ValueError, match="duplicado"):
        simplificar_deudas({"Ana": -100, "ana ": -100, "Luis": 200})

def test_ca10_alfabetico_humano():
    assert simplificar_deudas({"Zoe": -100, "álvaro": -100, "Bea": -100, "Luis": 300}) == [
        ("álvaro", "Luis", 100), ("Bea", "Luis", 100), ("Zoe", "Luis", 100)]

def test_ca10_empate_acreedores():
    assert simplificar_deudas({"Luis": -200, "Zoe": 100, "Ana": 100}) == [("Luis", "Ana", 100), ("Luis", "Zoe", 100)]

def test_ca11_tope():
    with pytest.raises(ValueError):
        simplificar_deudas({"A": -(10**11 + 1), "B": 10**11 + 1})
    assert simplificar_deudas({"A": -10**11, "B": 10**11}) == [("A", "B", 10**11)]

def test_ca12_casa_importes_iguales():
    s = {"P0": -7, "P1": -9, "P2": -7, "P3": -8, "P4": 9, "P5": -9, "P6": 31}
    t = simplificar_deudas(s)
    assert len(t) == 5 and ("P1", "P4", 9) in t

def test_orden_por_importe():
    assert simplificar_deudas({"Ana": -100, "Bea": -300, "Luis": 250, "Zoe": 150}) == [
        ("Bea", "Luis", 250), ("Ana", "Zoe", 100), ("Bea", "Zoe", 50)]

def test_ca13_no_muta_y_tipo():
    s = {"Ana": -100, "Bea": 100}; antes = copy.deepcopy(s)
    simplificar_deudas(s); assert s == antes
    with pytest.raises(TypeError):
        simplificar_deudas([("Ana", 1)])

def test_ca2_descuadre_negativo():
    with pytest.raises(ValueError, match="no cuadran"):
        simplificar_deudas({"Ana": -500, "Bea": 499})
