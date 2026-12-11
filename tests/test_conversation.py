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


def test_obtener_ultimos_mensajes(tmp_path):
    conversacion = Conversation(archivo_memoria=tmp_path / "memory.json")
    for numero in range(5):
        conversacion.agregar("usuario", f"mensaje {numero}")

    ultimos = conversacion.obtener_ultimos_mensajes(2)

    assert [m["contenido"] for m in ultimos] == ["mensaje 3", "mensaje 4"]
    assert len(conversacion.obtener_mensajes()) == 5
    assert conversacion.obtener_ultimos_mensajes(0) == []
