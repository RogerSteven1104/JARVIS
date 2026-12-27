import logging
from contextlib import contextmanager

from config.logging_config import configurar_logging


@contextmanager
def logging_limpio():
    """Quita los destinos que pone pytest y los devuelve al terminar."""
    raiz = logging.getLogger()
    destinos, nivel = raiz.handlers[:], raiz.level
    raiz.handlers[:] = []
    try:
        yield
    finally:
        for destino in raiz.handlers:
            destino.close()
        raiz.handlers[:] = destinos
        raiz.setLevel(nivel)


def test_registros_van_al_archivo_y_no_a_la_pantalla(tmp_path, capfd):
    archivo = tmp_path / "logs" / "jarvis.log"

    with logging_limpio():
        configurar_logging(archivo)
        logging.info("mensaje técnico")

    assert "INFO | mensaje técnico" in archivo.read_text(encoding="utf-8")
    pantalla = capfd.readouterr()
    assert pantalla.out == "" and pantalla.err == ""


def test_si_no_puede_crear_el_archivo_no_falla(tmp_path, capfd):
    (tmp_path / "logs").write_text("esto no es una carpeta")

    with logging_limpio():
        configurar_logging(tmp_path / "logs" / "jarvis.log")
        logging.info("mensaje técnico")

    assert capfd.readouterr().err == ""
