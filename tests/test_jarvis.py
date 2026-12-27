import logging

from agents.base_agent import BaseAgent
from core.conversation import Conversation
from core.jarvis import Jarvis
from core.memoria_hechos import MemoriaHechos
from core.registro_proyectos import RegistroProyectos
from providers.base_provider import BaseProvider
from providers.mock_provider import MockProvider


class ProveedorQueFalla(BaseProvider):
    def responder(self, historial):
        raise RuntimeError("fallo simulado")


def crear_jarvis(tmp_path, provider=None):
    return Jarvis(
        provider or MockProvider(),
        conversacion=Conversation(archivo_memoria=tmp_path / "memory.json"),
        memoria=MemoriaHechos(archivo_hechos=tmp_path / "hechos.json"),
        proyectos=RegistroProyectos(archivo_proyectos=tmp_path / "proyectos.json"),
    )


def test_error_del_proveedor_se_registra(tmp_path, caplog):
    jarvis = crear_jarvis(tmp_path, ProveedorQueFalla())

    with caplog.at_level(logging.ERROR):
        respuesta = jarvis.procesar("Hola")

    assert respuesta == "Lo siento, ocurrió un error al procesar tu solicitud."
    assert "fallo simulado" in caplog.text


def test_recuerda_el_nombre(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    respuesta = jarvis.procesar("Hola, me llamo Roger")

    assert respuesta == "Encantado, Roger. Lo recordaré."
    assert jarvis.memoria.obtener("nombre") == "Roger"


def test_responde_el_nombre_guardado(tmp_path):
    jarvis = crear_jarvis(tmp_path)
    jarvis.procesar("Mi nombre es Roger Steven")

    respuesta = jarvis.procesar("¿Cómo me llamo?")

    assert respuesta == "Te llamas Roger Steven."


def test_nombre_desconocido(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    respuesta = jarvis.procesar("¿Cuál es mi nombre?")

    assert respuesta == "Aún no sé tu nombre. Puedes decirme: me llamo ..."


def test_nombre_persiste_entre_sesiones(tmp_path):
    crear_jarvis(tmp_path).procesar("me llamo Roger")

    respuesta = crear_jarvis(tmp_path).procesar("como me llamo")

    assert respuesta == "Te llamas Roger."


def test_otros_mensajes_van_al_proveedor(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    respuesta = jarvis.procesar("¿Qué hora es?")

    assert respuesta == "[SIMULACIÓN] Recibí tu mensaje: ¿Qué hora es?"


def test_nombre_se_detiene_en_y(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    jarvis.procesar("Me llamo Roger y trabajo en un banco")

    assert jarvis.memoria.obtener("nombre") == "Roger"


def test_router_envia_proyectos_al_agente(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    jarvis.procesar("nuevo proyecto JARVIS")

    assert jarvis.procesar("mis proyectos") == "Tus proyectos:\n- JARVIS (activo)"


def test_ayuda_lista_todos_los_agentes(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    respuesta = jarvis.procesar("ayuda")

    assert "- nombre:" in respuesta
    assert "- proyectos:" in respuesta
    assert "- ayuda:" in respuesta


class AgenteQueFalla(BaseAgent):
    nombre = "roto"
    descripcion = "Siempre falla."

    def puede_manejar(self, mensaje):
        return mensaje == "rompe"

    def ejecutar(self, mensaje):
        raise RuntimeError("agente roto")


def test_error_de_un_agente_no_cierra_jarvis(tmp_path, caplog):
    jarvis = crear_jarvis(tmp_path)
    jarvis.router.registrar(AgenteQueFalla())

    with caplog.at_level(logging.ERROR):
        respuesta = jarvis.procesar("rompe")

    assert respuesta == "Lo siento, ocurrió un error al procesar tu solicitud."
    assert "agente roto" in caplog.text


class ProveedorEspia(BaseProvider):
    """Guarda el historial que recibe para poder revisarlo en el test."""

    def __init__(self):
        self.historial_recibido = None

    def responder(self, historial):
        self.historial_recibido = historial
        return "ok"


def test_ia_recibe_solo_los_ultimos_mensajes(tmp_path, monkeypatch):
    monkeypatch.setattr("core.jarvis.MAX_MENSAJES_CONTEXTO", 3)
    espia = ProveedorEspia()
    jarvis = crear_jarvis(tmp_path, espia)

    for numero in range(4):
        jarvis.procesar(f"pregunta {numero}")

    assert len(espia.historial_recibido) == 3
    assert espia.historial_recibido[-1]["contenido"] == "pregunta 3"
    assert len(jarvis.conversacion.obtener_mensajes()) == 8


def test_orden_mal_escrita_se_confirma_con_si(tmp_path):
    jarvis = crear_jarvis(tmp_path)

    assert jarvis.procesar("nuevo proyeto Prueba") == (
        "¿Quisiste decir: nuevo proyecto Prueba? Responde sí o no."
    )
    assert jarvis.proyectos.listar() == []

    assert jarvis.procesar("Sí") == "Proyecto 'Prueba' registrado."


def test_orden_mal_escrita_se_rechaza_con_no(tmp_path):
    jarvis = crear_jarvis(tmp_path)
    jarvis.procesar("nuevo proyeto Prueba")

    assert "no hice nada" in jarvis.procesar("no")
    assert "[SIMULACIÓN]" in jarvis.procesar("sí")
    assert jarvis.proyectos.listar() == []


def test_sugerencia_se_olvida_con_otra_orden(tmp_path):
    jarvis = crear_jarvis(tmp_path)
    jarvis.procesar("nuevo proyeto Prueba")
    jarvis.procesar("mis proyectos")

    assert "[SIMULACIÓN]" in jarvis.procesar("sí")
    assert jarvis.proyectos.listar() == []


def test_todas_las_ordenes_mal_escritas_llegan_a_un_agente(tmp_path):
    jarvis = crear_jarvis(tmp_path)
    jarvis.procesar("nuevo proyecto JARVIS")
    router = jarvis.router

    for agente in router.agentes:
        for orden in agente.ordenes:
            palabras = orden.replace("...", "JARVIS").split()
            # Quita la penúltima letra de la palabra más larga de la orden.
            larga = max((p for p in palabras if p != "JARVIS"), key=len)
            palabras[palabras.index(larga)] = larga[:-2] + larga[-1]
            assert router.sugerir(" ".join(palabras)) is not None, orden


def test_tarea_con_me_llamo_no_cambia_el_nombre(tmp_path):
    jarvis = crear_jarvis(tmp_path)
    jarvis.procesar("nuevo proyecto Web")

    jarvis.procesar("nueva tarea en Web: escribir me llamo Pedro")

    assert jarvis.memoria.obtener("nombre") is None
