import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


ARCHIVO_REGISTRO = "logs/jarvis.log"


def configurar_logging(archivo=ARCHIVO_REGISTRO):
    """Envía los registros técnicos a un archivo, no a la pantalla.

    Al llegar a 1 MB empieza un archivo nuevo y conserva los 3 anteriores,
    para que los registros no llenen el disco.
    """
    try:
        Path(archivo).parent.mkdir(parents=True, exist_ok=True)
        destino = RotatingFileHandler(
            archivo, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
        )
    except OSError:
        # Sin permiso o sin espacio: JARVIS debe funcionar igual.
        destino = logging.NullHandler()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[destino],
    )
