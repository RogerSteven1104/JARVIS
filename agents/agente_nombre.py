import re
import unicodedata

from agents.base_agent import BaseAgent


PATRON_DECIR_NOMBRE = re.compile(
    # Captura hasta 3 palabras y se detiene en "y" (ej.: "me llamo Roger y ...").
    r"\b(?:me llamo|mi nombre es)\s+([^\W\d_]+(?:\s+(?!y\b)[^\W\d_]+){0,2})",
    re.IGNORECASE,
)

PREGUNTAS_NOMBRE = ("como me llamo", "cual es mi nombre")


def normalizar(texto):
    """Pasa a minúsculas y quita tildes y signos para comparar textos."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")
    return re.sub(r"[^\w\s]", "", texto).strip()


class AgenteNombre(BaseAgent):
    nombre = "nombre"
    descripcion = "Guarda y recuerda el nombre del usuario."

    def __init__(self, memoria):
        self.memoria = memoria

    def _es_pregunta(self, mensaje):
        texto = normalizar(mensaje)
        return any(pregunta in texto for pregunta in PREGUNTAS_NOMBRE)

    def puede_manejar(self, mensaje):
        return self._es_pregunta(mensaje) or bool(PATRON_DECIR_NOMBRE.search(mensaje))

    def ejecutar(self, mensaje):
        if self._es_pregunta(mensaje):
            nombre = self.memoria.obtener("nombre")
            if nombre is None:
                return "Aún no sé tu nombre. Puedes decirme: me llamo ..."
            return f"Te llamas {nombre}."

        nombre = PATRON_DECIR_NOMBRE.search(mensaje).group(1).strip()
        self.memoria.recordar("nombre", nombre)
        return f"Encantado, {nombre}. Lo recordaré."
