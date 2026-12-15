import pytest

from config.settings import INSTRUCCIONES_SISTEMA, OPENAI_MAX_TOKENS_RESPUESTA
from providers.openai_provider import OpenAIProvider


class RespuestaFalsa:
    def __init__(self, texto):
        self.output_text = texto


class ClienteFalso:
    """Imita al cliente de OpenAI: guarda lo que recibe y no usa internet."""

    def __init__(self, texto="Hola, Ro."):
        self.llamadas = []
        self.responses = self
        self._texto = texto

    def create(self, **kwargs):
        self.llamadas.append(kwargs)
        return RespuestaFalsa(self._texto)


def test_sin_clave_da_error():
    with pytest.raises(ValueError):
        OpenAIProvider("", cliente=ClienteFalso())


def test_envia_historial_con_roles_de_openai():
    cliente = ClienteFalso()
    provider = OpenAIProvider("clave-falsa", modelo="modelo-prueba", cliente=cliente)
    historial = [
        {"rol": "usuario", "contenido": "Hola"},
        {"rol": "jarvis", "contenido": "¿En qué te ayudo?"},
        {"rol": "usuario", "contenido": "Dime algo"},
    ]

    provider.responder(historial)

    llamada = cliente.llamadas[0]
    assert llamada["model"] == "modelo-prueba"
    assert llamada["instructions"] == INSTRUCCIONES_SISTEMA
    assert llamada["max_output_tokens"] == OPENAI_MAX_TOKENS_RESPUESTA
    assert llamada["input"] == [
        {"role": "user", "content": "Hola"},
        {"role": "assistant", "content": "¿En qué te ayudo?"},
        {"role": "user", "content": "Dime algo"},
    ]


def test_devuelve_texto_de_la_respuesta():
    provider = OpenAIProvider("clave-falsa", cliente=ClienteFalso("  Listo.  \n"))

    respuesta = provider.responder([{"rol": "usuario", "contenido": "Hola"}])

    assert respuesta == "Listo."


def test_historial_vacio_no_llama_a_la_api():
    cliente = ClienteFalso()
    provider = OpenAIProvider("clave-falsa", cliente=cliente)

    respuesta = provider.responder([])

    assert respuesta == "Aún no he recibido ningún mensaje."
    assert cliente.llamadas == []


def test_ignora_roles_desconocidos():
    cliente = ClienteFalso()
    provider = OpenAIProvider("clave-falsa", cliente=cliente)

    provider.responder([
        {"rol": "sistema-raro", "contenido": "no enviar"},
        {"rol": "usuario", "contenido": "Hola"},
    ])

    assert cliente.llamadas[0]["input"] == [{"role": "user", "content": "Hola"}]
