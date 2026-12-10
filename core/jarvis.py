import logging

from agents.agente_nombre import AgenteNombre
from config.settings import JARVIS_NAME, JARVIS_VERSION
from core.conversation import Conversation
from core.memoria_hechos import MemoriaHechos
from core.router import Router


class Jarvis:
    def __init__(self, provider, conversacion=None, memoria=None):
        self.provider = provider
        self.name = JARVIS_NAME
        self.version = JARVIS_VERSION
        if conversacion is None:
            conversacion = Conversation()
        if memoria is None:
            memoria = MemoriaHechos()
        self.conversacion = conversacion
        self.memoria = memoria
        self.router = Router([
            AgenteNombre(self.memoria),
        ])

    def procesar(self, mensaje):
        self.conversacion.agregar("usuario", mensaje)
        logging.info("JARVIS recibió un mensaje.")

        agente = self.router.elegir(mensaje)

        if agente is not None:
            respuesta = agente.ejecutar(mensaje)
        else:
            respuesta = self._responder_con_ia()

        self.conversacion.agregar("jarvis", respuesta)

        return respuesta

    def _responder_con_ia(self):
        try:
            historial = self.conversacion.obtener_mensajes()
            return self.provider.responder(historial)

        except Exception:
            logging.exception("Error del proveedor al generar la respuesta.")
            return "Lo siento, ocurrió un error al procesar tu solicitud."
