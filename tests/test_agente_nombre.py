from agents.agente_nombre import AgenteNombre
from core.memoria_hechos import MemoriaHechos


def crear_agente(tmp_path):
    return AgenteNombre(MemoriaHechos(archivo_hechos=tmp_path / "hechos.json"))


def test_cumple_el_contrato(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.nombre == "nombre"
    assert agente.descripcion


def test_reconoce_sus_mensajes(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.puede_manejar("me llamo Roger")
    assert agente.puede_manejar("¿Cómo me llamo?")
    assert not agente.puede_manejar("¿Qué hora es?")
