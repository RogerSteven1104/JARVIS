from providers.mock_provider import MockProvider


def test_historial_vacio_no_falla():
    respuesta = MockProvider().responder([])

    assert respuesta == "[SIMULACIÓN] Aún no he recibido ningún mensaje."


def test_primer_mensaje():
    historial = [{"rol": "usuario", "contenido": "Hola"}]

    respuesta = MockProvider().responder(historial)

    assert respuesta == "[SIMULACIÓN] Recibí tu mensaje: Hola"


def test_recuerda_mensaje_anterior():
    historial = [
        {"rol": "usuario", "contenido": "Uno"},
        {"rol": "jarvis", "contenido": "Respuesta"},
        {"rol": "usuario", "contenido": "Dos"},
    ]

    respuesta = MockProvider().responder(historial)

    assert respuesta == "[SIMULACIÓN] Recuerdo tu mensaje anterior: Uno"
