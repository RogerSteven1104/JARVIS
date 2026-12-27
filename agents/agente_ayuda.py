from agents.base_agent import BaseAgent
from agents.texto import normalizar


PEDIDOS_AYUDA = ("ayuda", "help", "comandos", "que puedes hacer")


class AgenteAyuda(BaseAgent):
    nombre = "ayuda"
    descripcion = "Muestra lo que JARVIS sabe hacer."
    ejemplo = "ayuda"
    ordenes = ("ayuda", "comandos", "qué puedes hacer")

    def __init__(self, router):
        # Recibe el router para leer la lista de agentes registrados.
        self.router = router

    def puede_manejar(self, mensaje):
        return normalizar(mensaje) in PEDIDOS_AYUDA

    def ejecutar(self, mensaje):
        lineas = ["Esto es lo que sé hacer:"]
        for agente in self.router.agentes:
            linea = f"- {agente.nombre}: {agente.descripcion}"
            if agente.ejemplo:
                linea += f" Ejemplo: {agente.ejemplo}"
            lineas.append(linea)
        lineas.append("Para todo lo demás, te responde la IA.")
        return "\n".join(lineas)
