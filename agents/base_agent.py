from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Contrato común que todo agente de JARVIS debe cumplir.

    - nombre: identificador corto del agente.
    - descripcion: qué hace, en una frase.
    - puede_manejar(mensaje): True si el agente sabe atender ese mensaje.
    - ejecutar(mensaje): atiende el mensaje y devuelve la respuesta.
    """

    nombre = "agente"
    descripcion = ""

    @abstractmethod
    def puede_manejar(self, mensaje):
        pass

    @abstractmethod
    def ejecutar(self, mensaje):
        pass
