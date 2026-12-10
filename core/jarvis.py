import logging
from config.settings import JARVIS_NAME, JARVIS_VERSION
from core.conversation import Conversation


class Jarvis:
    def __init__(self, provider, conversacion=None):
        self.provider = provider
        self.name = JARVIS_NAME
        self.version = JARVIS_VERSION
        if conversacion is None:
            conversacion = Conversation()
        self.conversacion = conversacion

    def procesar(self, mensaje):
        self.conversacion.agregar("usuario", mensaje)
        logging.info("JARVIS recibió un mensaje.")
        try:
            historial = self.conversacion.obtener_mensajes()
            respuesta = self.provider.responder(historial)

        except Exception:
            logging.exception("Error del proveedor al generar la respuesta.")
            respuesta = "Lo siento, ocurrió un error al procesar tu solicitud."

        self.conversacion.agregar("jarvis", respuesta)

        return respuesta
