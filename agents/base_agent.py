from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Contrato común que todo agente de JARVIS debe cumplir.

    - nombre: identificador corto del agente.
    - descripcion: qué hace, en una frase.
    - ejemplo: una frase de ejemplo para el comando "ayuda".
    - ordenes: frases que entiende, para detectar errores de escritura.
      Terminan en "..." las que llevan un dato después.
    - puede_manejar(mensaje): True si el agente sabe atender ese mensaje.
    - ejecutar(mensaje): atiende el mensaje y devuelve la respuesta.
    """

    nombre = "agente"
    descripcion = ""
    ejemplo = ""
    ordenes = ()

    @abstractmethod
    def puede_manejar(self, mensaje):
        pass

    @abstractmethod
    def ejecutar(self, mensaje):
        pass
