import logging


class Router:
    """Decide qué agente atiende cada mensaje.

    Revisa los agentes en orden y elige el primero que diga que puede
    manejar el mensaje. Si ninguno puede, devuelve None y JARVIS usa la IA.
    """

    def __init__(self, agentes=None):
        self.agentes = list(agentes or [])

    def registrar(self, agente):
        self.agentes.append(agente)

    def elegir(self, mensaje):
        for agente in self.agentes:
            if agente.puede_manejar(mensaje):
                logging.info("Router: el agente '%s' atiende el mensaje.", agente.nombre)
                return agente
        return None
