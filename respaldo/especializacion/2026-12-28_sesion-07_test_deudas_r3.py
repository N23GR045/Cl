import pytest
from deudas import simplificar_deudas

def test_ca9_mensaje_claro_nombre_no_str():
    # el mutante superviviente lanzaba TypeError igualmente, pero desde unicodedata y con mensaje opaco
    with pytest.raises(TypeError, match="nombre no válido"):
        simplificar_deudas({None: -100, "b": 100})
