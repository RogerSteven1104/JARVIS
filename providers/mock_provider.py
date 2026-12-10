from providers.base_provider import BaseProvider


class MockProvider(BaseProvider):

    def responder(self, historial):
        mensajes_usuario = [
            mensaje for mensaje in historial
            if mensaje["rol"] == "usuario"
        ]

        if not mensajes_usuario:
            return "[SIMULACIÓN] Aún no he recibido ningún mensaje."

        if len(mensajes_usuario) > 1:
            mensaje_anterior = mensajes_usuario[-2]["contenido"]
            return f"[SIMULACIÓN] Recuerdo tu mensaje anterior: {mensaje_anterior}"

        ultimo_mensaje = mensajes_usuario[-1]["contenido"]

        return f"[SIMULACIÓN] Recibí tu mensaje: {ultimo_mensaje}"
