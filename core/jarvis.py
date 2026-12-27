import logging

from agents.agente_ayuda import AgenteAyuda
from agents.agente_nombre import AgenteNombre
from agents.agente_proyectos import AgenteProyectos
from agents.texto import normalizar
from config.settings import JARVIS_NAME, JARVIS_VERSION, MAX_MENSAJES_CONTEXTO
from core.conversation import Conversation
from core.memoria_hechos import MemoriaHechos
from core.registro_proyectos import RegistroProyectos
from core.router import Router


RESPUESTAS_SI = ("si", "s", "claro", "dale", "ok")
RESPUESTAS_NO = ("no", "n")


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
            # Proyectos va primero: una tarea puede contener "me llamo ...".
            AgenteProyectos(self.proyectos),
            AgenteNombre(self.memoria),
        ])
        self.router.registrar(AgenteAyuda(self.router))
        # Orden corregida que espera un "sí" o un "no" del usuario.
        self.orden_sugerida = None

    def procesar(self, mensaje):
        self.conversacion.agregar("usuario", mensaje)
        logging.info("JARVIS recibió un mensaje.")

        respuesta = self._decidir_respuesta(mensaje)

        self.conversacion.agregar("jarvis", respuesta)

        return respuesta

    def _decidir_respuesta(self, mensaje):
        # La sugerencia solo vale para el mensaje que sigue.
        orden_sugerida, self.orden_sugerida = self.orden_sugerida, None

        if orden_sugerida is not None:
            if normalizar(mensaje) in RESPUESTAS_SI:
                mensaje = orden_sugerida
            elif normalizar(mensaje) in RESPUESTAS_NO:
                return "De acuerdo, no hice nada. Escribe 'ayuda' para ver las órdenes."

        agente = self.router.elegir(mensaje)
        if agente is not None:
            return self._ejecutar_agente(agente, mensaje)

        self.orden_sugerida = self.router.sugerir(mensaje)
        if self.orden_sugerida is not None:
            return f"¿Quisiste decir: {self.orden_sugerida}? Responde sí o no."

        return self._responder_con_ia()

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
