JARVIS_NAME = "JARVIS"
JARVIS_VERSION = "0.1"
JARVIS_ENV = "development"

# Cuántos mensajes del historial se envían a la IA en cada respuesta.
# Limitarlo evita que el costo crezca con cada conversación.
MAX_MENSAJES_CONTEXTO = 20

# --- Cerebro de IA (OpenAI) ---
# La clave NUNCA va aquí: se lee de la variable de entorno OPENAI_API_KEY.
# Si no hay clave, JARVIS usa MockProvider (simulación, sin costo).
OPENAI_MODELO = "gpt-6-luna"  # el más barato: 0.10 USD / 0.50 USD por millón de tokens

# Tope de largo de cada respuesta (en tokens) para controlar el costo.
OPENAI_MAX_TOKENS_RESPUESTA = 500

# Instrucciones fijas que recibe la IA antes de la conversación.
INSTRUCCIONES_SISTEMA = (
    "Eres JARVIS, el asistente personal de Ro. "
    "Responde siempre en español, de forma clara y breve."
)
