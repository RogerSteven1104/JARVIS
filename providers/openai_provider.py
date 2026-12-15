from config.settings import (
    INSTRUCCIONES_SISTEMA,
    OPENAI_MAX_TOKENS_RESPUESTA,
    OPENAI_MODELO,
)
from providers.base_provider import BaseProvider

# JARVIS guarda los roles en español; OpenAI los espera en inglés.
ROLES_OPENAI = {
    "usuario": "user",
    "jarvis": "assistant",
}


class OpenAIProvider(BaseProvider):
    """Cerebro real de JARVIS usando la API de OpenAI."""

    def __init__(self, api_key, modelo=OPENAI_MODELO, cliente=None):
        if not api_key:
            raise ValueError("Falta la clave de OpenAI (OPENAI_API_KEY).")

        self.modelo = modelo

        if cliente is None:
            # Se importa aquí para que JARVIS funcione sin la librería
            # openai mientras se use MockProvider.
            from openai import OpenAI
            cliente = OpenAI(api_key=api_key)

        self.cliente = cliente

    def responder(self, historial):
        mensajes = self._convertir_historial(historial)

        if not mensajes:
            return "Aún no he recibido ningún mensaje."

        respuesta = self.cliente.responses.create(
            model=self.modelo,
            instructions=INSTRUCCIONES_SISTEMA,
            input=mensajes,
            max_output_tokens=OPENAI_MAX_TOKENS_RESPUESTA,
        )

        return respuesta.output_text.strip()

    def _convertir_historial(self, historial):
        mensajes = []

        for mensaje in historial:
            rol = ROLES_OPENAI.get(mensaje["rol"])
            if rol is None:
                continue  # rol desconocido: no se envía
            mensajes.append({"role": rol, "content": mensaje["contenido"]})

        return mensajes
