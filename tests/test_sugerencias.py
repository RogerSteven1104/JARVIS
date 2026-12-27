import pytest

from core.sugerencias import corregir_orden


ORDENES = ("nuevo proyecto ...", "mis proyectos", "terminé el proyecto ...", "me llamo ...", "ayuda")


@pytest.mark.parametrize("mensaje, esperado", [
    ("nuevo proyeto de prueba", "nuevo proyecto de prueba"),
    ("Nueo Proyecot App Web", "nuevo proyecto App Web"),
    ("mis proyetos", "mis proyectos"),
    ("termine el proyeto JARVIS", "terminé el proyecto JARVIS"),
    ("ayuad", "ayuda"),
    ("me lamo Ro", "me llamo Ro"),
])
def test_corrige_errores(mensaje, esperado):
    assert corregir_orden(mensaje, ORDENES) == esperado


@pytest.mark.parametrize("mensaje", [
    "", "hola", "¿Qué hora es?", "me llama la atención", "mis productos",
    "ayudar a mi familia", "nuevo proyecto",
])
def test_no_inventa_sugerencias(mensaje):
    assert corregir_orden(mensaje, ORDENES) is None
