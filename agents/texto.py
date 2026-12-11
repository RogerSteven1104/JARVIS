import re
import unicodedata


def normalizar(texto):
    """Pasa a minúsculas y quita tildes y signos para comparar textos."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")
    return re.sub(r"[^\w\s]", "", texto).strip()
