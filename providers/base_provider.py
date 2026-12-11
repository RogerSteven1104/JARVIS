from abc import ABC, abstractmethod


class BaseProvider(ABC):

    @abstractmethod
    def responder(self, historial):
        """Recibe la lista de mensajes y devuelve la respuesta en texto."""
        pass
