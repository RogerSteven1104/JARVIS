import logging

from agents.agente_ayuda import AgenteAyuda
from agents.agente_nombre import AgenteNombre
from agents.agente_proyectos import AgenteProyectos
from config.settings import JARVIS_NAME, JARVIS_VERSION, MAX_MENSAJES_CONTEXTO
from core.conversation import Conversation
from core.memoria_hechos import MemoriaHechos
from core.registro_proyectos import RegistroProyectos
from core.router import Router


class Jarvis:
    def __init__(self, provider, conversacion=None, memoria=None, proyectos=None):
        self.provider = provider
        self.name = JARVIS_NAME
        self.version = JARVIS_VERSION
        if conversacion is None:
            conversacion = Conversation()
        if memoria is None:
            memoria = MemoriaHechos()
        if proyectos is None:
            proyectos = RegistroProyectos()
        self.conversacion = conversacion
        self.memoria = memoria
        self.proyectos = proyectos
        self.router = Router([
            AgenteNombre(self.memoria),
            AgenteProyectos(self.proyectos),
        ])
        self.router.registrar(AgenteAyuda(self.router))

    def procesar(self, mensaje):
        self.conversacion.agregar("usuario", mensaje)
        logging.info("JARVIS recibió un mensaje.")

        agente = self.router.elegir(mensaje)

        if agente is not None:
            respuesta = self._ejecutar_agente(agente, mensaje)
        else:
            respuesta = self._responder_con_ia()

        self.conversacion.agregar("jarvis", respuesta)

        return respuesta

    def _ejecutar_agente(self, agente, mensaje):
        try:
            return agente.ejecutar(mensaje)

        except Exception:
            logging.exception("Error en el agente '%s'.", agente.nombre)
            return "Lo siento, ocurrió un error al procesar tu solicitud."

    def _responder_con_ia(self):
        try:
            historial = self.conversacion.obtener_ultimos_mensajes(MAX_MENSAJES_CONTEXTO)
            return self.provider.responder(historial)

        except Exception:
            logging.exception("Error del proveedor al generar la respuesta.")
            return "Lo siento, ocurrió un error al procesar tu solicitud."
