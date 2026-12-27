import re
import unicodedata


def aplanar(texto):
    """Pasa a minúsculas y quita tildes, sin cambiar el largo del texto.

    Como cada letra conserva su posición, se puede buscar en el texto
    aplanado y luego recortar el original con sus mayúsculas y tildes.
    El original debe estar en forma NFC (ver `componer`).
    """
    letras = []
    for letra in texto:
        base = unicodedata.normalize("NFD", letra)[0].lower()
        letras.append(base if len(base) == 1 else letra)
    return "".join(letras)


def componer(texto):
    """Une cada letra con su tilde en un solo carácter (forma NFC)."""
    return unicodedata.normalize("NFC", texto).strip()


def normalizar(texto):
    """Pasa a minúsculas y quita tildes y signos para comparar textos."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")
    return re.sub(r"[^\w\s]", "", texto).strip()
