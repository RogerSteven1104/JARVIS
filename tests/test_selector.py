from providers import selector
from providers.mock_provider import MockProvider
from providers.selector import crear_provider


def test_sin_clave_usa_mock():
    assert isinstance(crear_provider({}), MockProvider)


def test_clave_vacia_usa_mock():
    assert isinstance(crear_provider({"OPENAI_API_KEY": "   "}), MockProvider)


def test_con_clave_usa_openai(monkeypatch):
    creados = []

    class OpenAIFalso:
        def __init__(self, api_key):
            creados.append(api_key)

    monkeypatch.setattr(selector, "OpenAIProvider", OpenAIFalso)

    provider = crear_provider({"OPENAI_API_KEY": "clave-falsa"})

    assert isinstance(provider, OpenAIFalso)
    assert creados == ["clave-falsa"]


def test_sin_libreria_openai_usa_mock(monkeypatch):
    def falla(api_key):
        raise ImportError("no hay openai")

    monkeypatch.setattr(selector, "OpenAIProvider", falla)

    assert isinstance(crear_provider({"OPENAI_API_KEY": "clave-falsa"}), MockProvider)
