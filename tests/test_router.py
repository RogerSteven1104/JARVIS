from agents.base_agent import BaseAgent
from core.router import Router


class AgenteSaludo(BaseAgent):
    nombre = "saludo"
    descripcion = "Responde a los saludos."

    def puede_manejar(self, mensaje):
        return mensaje.lower().startswith("hola")

    def ejecutar(self, mensaje):
        return "¡Hola!"


class AgenteTodo(BaseAgent):
    nombre = "todo"
    descripcion = "Acepta cualquier mensaje."

    def puede_manejar(self, mensaje):
        return True

    def ejecutar(self, mensaje):
        return "Lo atiendo yo."


def test_elige_el_agente_que_puede():
    router = Router([AgenteSaludo()])

    agente = router.elegir("Hola JARVIS")

    assert agente.nombre == "saludo"


def test_sin_agente_devuelve_none():
    router = Router([AgenteSaludo()])

    assert router.elegir("¿Qué hora es?") is None


def test_respeta_el_orden_de_registro():
    router = Router()
    router.registrar(AgenteSaludo())
    router.registrar(AgenteTodo())

    assert router.elegir("hola").nombre == "saludo"
    assert router.elegir("otra cosa").nombre == "todo"
