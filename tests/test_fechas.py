from datetime import date

import pytest

from core.fechas import interpretar_fecha, mostrar_fecha


HOY = date(2026, 12, 27)  # domingo


@pytest.mark.parametrize("texto, esperada", [
    ("hoy", date(2026, 12, 27)),
    ("Mañana", date(2026, 12, 28)),
    ("pasado mañana", date(2026, 12, 29)),
    ("el miércoles", date(2026, 12, 30)),
    ("domingo", date(2027, 1, 3)),
    ("15/01/2027", date(2027, 1, 15)),
    ("15-1-27", date(2027, 1, 15)),
    ("15/01", date(2027, 1, 15)),
    ("31/12", date(2026, 12, 31)),
    ("15 de enero", date(2027, 1, 15)),
    ("15 de enero de 2028.", date(2028, 1, 15)),
    ("algún día", None),
    ("", None),
])
def test_interpretar_fecha(texto, esperada):
    assert interpretar_fecha(texto, HOY) == esperada


def test_fecha_imposible():
    with pytest.raises(ValueError):
        interpretar_fecha("31/02/2027", HOY)


def test_mostrar_fecha():
    assert mostrar_fecha("2027-01-05") == "05/01/2027"
