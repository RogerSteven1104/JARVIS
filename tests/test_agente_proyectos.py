from agents.agente_proyectos import AgenteProyectos
from core.registro_proyectos import RegistroProyectos


def crear_agente(tmp_path):
    return AgenteProyectos(RegistroProyectos(archivo_proyectos=tmp_path / "proyectos.json"))


def test_cumple_el_contrato(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.nombre == "proyectos"
    assert agente.descripcion


def test_reconoce_sus_mensajes(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.puede_manejar("Nuevo proyecto: JARVIS")
    assert agente.puede_manejar("agrega el proyecto App de gastos")
    assert agente.puede_manejar("¿Qué proyectos tengo?")
    assert agente.puede_manejar("terminé el proyecto JARVIS")
    assert not agente.puede_manejar("me llamo Roger")


def test_registrar_y_listar(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.ejecutar("Nuevo proyecto: JARVIS.") == "Proyecto 'JARVIS' registrado."
    agente.ejecutar("agrega el proyecto App de gastos")

    assert agente.ejecutar("mis proyectos") == (
        "Tus proyectos:\n- JARVIS (activo)\n- App de gastos (activo)"
    )


def test_no_duplica(tmp_path):
    agente = crear_agente(tmp_path)
    agente.ejecutar("nuevo proyecto JARVIS")

    assert agente.ejecutar("nuevo proyecto jarvis") == (
        "El proyecto 'jarvis' ya estaba registrado."
    )


def test_completar(tmp_path):
    agente = crear_agente(tmp_path)
    agente.ejecutar("nuevo proyecto JARVIS")

    assert agente.ejecutar("Terminé el proyecto JARVIS") == (
        "¡Bien hecho! Marqué 'JARVIS' como terminado."
    )
    assert agente.ejecutar("terminé el proyecto Otro") == "No encontré el proyecto 'Otro'."


def test_lista_vacia(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.ejecutar("mis proyectos") == (
        "Aún no tienes proyectos. Puedes decirme: nuevo proyecto ..."
    )
