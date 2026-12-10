import logging

from core.conversation import Conversation
from core.jarvis import Jarvis
from providers.base_provider import BaseProvider


class ProveedorQueFalla(BaseProvider):
    def responder(self, historial):
        raise RuntimeError("fallo simulado")


def test_error_del_proveedor_se_registra(tmp_path, caplog):
    conversacion = Conversation(archivo_memoria=tmp_path / "memory.json")
    jarvis = Jarvis(ProveedorQueFalla(), conversacion=conversacion)

    with caplog.at_level(logging.ERROR):
        respuesta = jarvis.procesar("Hola")

    assert respuesta == "Lo siento, ocurrió un error al procesar tu solicitud."
    assert "fallo simulado" in caplog.text
