from agents.agente_ayuda import AgenteAyuda
from agents.base_agent import BaseAgent
from core.router import Router


class AgenteEco(BaseAgent):
    nombre = "eco"
    descripcion = "Repite lo que dices."
    ejemplo = "eco hola"

    def puede_manejar(self, mensaje):
        return mensaje.startswith("eco")

    def ejecutar(self, mensaje):
        return mensaje


def test_reconoce_pedidos_de_ayuda():
    agente = AgenteAyuda(Router())

    assert agente.puede_manejar("Ayuda")
    assert agente.puede_manejar("¿Qué puedes hacer?")
    assert not agente.puede_manejar("necesito ayuda con mi proyecto")


def test_lista_los_agentes_registrados():
    router = Router([AgenteEco()])
    ayuda = AgenteAyuda(router)
    router.registrar(ayuda)

    respuesta = ayuda.ejecutar("ayuda")

    assert respuesta == (
        "Esto es lo que sé hacer:\n"
        "- eco: Repite lo que dices. Ejemplo: eco hola\n"
        "- ayuda: Muestra lo que JARVIS sabe hacer. Ejemplo: ayuda\n"
        "Para todo lo demás, te responde la IA."
    )
