from difflib import SequenceMatcher

from agents.texto import normalizar


# Parecido mínimo (de 0 a 1) para creer que una palabra está mal escrita.
PARECIDO_MINIMO = 0.8

# Palabras correctas que se parecen a una orden pero no son un error.
# Ejemplo: "me llama la atención" no quiere decir "me llamo".
PALABRAS_CORRECTAS = {"llama"}


def _parecido(palabra, esperada):
    if palabra == esperada:
        return 1.0
    if palabra in PALABRAS_CORRECTAS:
        return 0.0
    return SequenceMatcher(None, palabra, esperada).ratio()


def corregir_orden(mensaje, ordenes):
    """Devuelve el mensaje con la orden bien escrita, o None.

    Compara el inicio del mensaje, palabra por palabra, con cada orden.
    Una orden que termina en "..." acepta más texto después; las demás
    deben ocupar el mensaje completo.
    """
    palabras = mensaje.split()
    mejor = None
    mejor_puntaje = 0

    for orden in ordenes:
        acepta_mas = orden.endswith("...")
        esperadas = orden.removesuffix("...").split()
        cantidad = len(esperadas)

        if len(palabras) < cantidad:
            continue
        if len(palabras) > cantidad and not acepta_mas:
            continue

        parecidos = [
            _parecido(normalizar(palabra), normalizar(esperada))
            for palabra, esperada in zip(palabras, esperadas)
        ]
        puntaje = sum(parecidos) / cantidad

        # Puntaje 1 significa que ya estaba bien escrita: nada que corregir.
        if min(parecidos) < PARECIDO_MINIMO or puntaje == 1:
            continue
        if puntaje > mejor_puntaje:
            mejor = " ".join(esperadas + palabras[cantidad:])
            mejor_puntaje = puntaje

    return mejor
