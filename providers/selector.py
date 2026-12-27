import logging
import os

from providers.mock_provider import MockProvider
from providers.openai_provider import OpenAIProvider


def crear_provider(entorno=None):
    """Elige el cerebro de JARVIS.

    Con OPENAI_API_KEY definida usa OpenAI; si no, usa MockProvider.
    """
    if entorno is None:
        entorno = os.environ

    api_key = entorno.get("OPENAI_API_KEY", "").strip()

    if not api_key:
        logging.info("Sin OPENAI_API_KEY: se usa MockProvider (simulación).")
        return MockProvider()

    try:
        return OpenAIProvider(api_key)
    except ImportError:
        logging.warning("Falta la librería 'openai': se usa MockProvider.")
        return MockProvider()
