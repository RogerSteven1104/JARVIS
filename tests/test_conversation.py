from core.conversation import Conversation


def test_agregar_mensaje(tmp_path):
    archivo = tmp_path / "memory.json"
    conversacion = Conversation(archivo_memoria=archivo)

    conversacion.agregar("usuario", "Hola JARVIS")

    mensajes = conversacion.obtener_mensajes()

    assert len(mensajes) == 1
    assert mensajes[0]["rol"] == "usuario"
    assert mensajes[0]["contenido"] == "Hola JARVIS"


def test_crea_carpeta_si_no_existe(tmp_path):
    archivo = tmp_path / "data" / "memory.json"
    conversacion = Conversation(archivo_memoria=archivo)

    conversacion.agregar("usuario", "Hola JARVIS")

    assert archivo.exists()
