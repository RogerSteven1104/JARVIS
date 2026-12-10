import logging
import re
import unicodedata

from config.settings import JARVIS_NAME, JARVIS_VERSION
from core.conversation import Conversation
from core.memoria_hechos import MemoriaHechos


PATRON_DECIR_NOMBRE = re.compile(
    # Captura hasta 3 palabras y se detiene en "y" (ej.: "me llamo Roger y ...").
    r"\b(?:me llamo|mi nombre es)\s+([^\W\d_]+(?:\s+(?!y\b)[^\W\d_]+){0,2})",
    re.IGNORECASE,
)


def normalizar(texto):
    """Pasa a minúsculas y quita tildes y signos para comparar textos."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")
    return re.sub(r"[^\w\s]", "", texto).strip()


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

    def procesar(self, mensaje):
        self.conversacion.agregar("usuario", mensaje)
        logging.info("JARVIS recibió un mensaje.")

        respuesta = self._responder_con_hechos(mensaje)

        if respuesta is None:
            try:
                historial = self.conversacion.obtener_mensajes()
                respuesta = self.provider.responder(historial)

            except Exception:
                logging.exception("Error del proveedor al generar la respuesta.")
                respuesta = "Lo siento, ocurrió un error al procesar tu solicitud."

        self.conversacion.agregar("jarvis", respuesta)

        return respuesta

    def _responder_con_hechos(self, mensaje):
        """Responde sin el proveedor si el mensaje trata de un hecho conocido.

        Devuelve None cuando el mensaje no tiene que ver con la memoria de hechos.
        """
        texto = normalizar(mensaje)

        if "como me llamo" in texto or "cual es mi nombre" in texto:
            nombre = self.memoria.obtener("nombre")
            if nombre is None:
                return "Aún no sé tu nombre. Puedes decirme: me llamo ..."
            return f"Te llamas {nombre}."

        coincidencia = PATRON_DECIR_NOMBRE.search(mensaje)
        if coincidencia:
            nombre = coincidencia.group(1).strip()
            self.memoria.recordar("nombre", nombre)
            return f"Encantado, {nombre}. Lo recordaré."

        return None
