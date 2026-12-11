import re

from agents.base_agent import BaseAgent
from agents.texto import normalizar


PATRON_NUEVO = re.compile(
    r"\b(?:nuevo proyecto|agrega(?:r)? (?:el )?proyecto)[:\s]+(.+)$",
    re.IGNORECASE,
)

PATRON_COMPLETAR = re.compile(
    r"\b(?:termin[eé] (?:el )?proyecto|completa(?:r)? (?:el )?proyecto)[:\s]+(.+)$",
    re.IGNORECASE,
)

PEDIDOS_LISTA = ("mis proyectos", "lista de proyectos", "que proyectos tengo")


def limpiar_nombre(texto):
    return texto.strip().strip(".!?¡¿\"'").strip()


class AgenteProyectos(BaseAgent):
    nombre = "proyectos"
    descripcion = "Registra tus proyectos, los lista y marca los terminados."
    ejemplo = "nuevo proyecto JARVIS / mis proyectos / terminé el proyecto JARVIS"

    def __init__(self, registro):
        self.registro = registro

    def _pide_lista(self, mensaje):
        texto = normalizar(mensaje)
        return any(pedido in texto for pedido in PEDIDOS_LISTA)

    def puede_manejar(self, mensaje):
        return (
            bool(PATRON_NUEVO.search(mensaje))
            or bool(PATRON_COMPLETAR.search(mensaje))
            or self._pide_lista(mensaje)
        )

    def ejecutar(self, mensaje):
        coincidencia = PATRON_NUEVO.search(mensaje)
        if coincidencia:
            nombre = limpiar_nombre(coincidencia.group(1))
            if self.registro.agregar(nombre):
                return f"Proyecto '{nombre}' registrado."
            return f"El proyecto '{nombre}' ya estaba registrado."

        coincidencia = PATRON_COMPLETAR.search(mensaje)
        if coincidencia:
            nombre = limpiar_nombre(coincidencia.group(1))
            if self.registro.completar(nombre):
                return f"¡Bien hecho! Marqué '{nombre}' como terminado."
            return f"No encontré el proyecto '{nombre}'."

        return self._listar()

    def _listar(self):
        proyectos = self.registro.listar()
        if not proyectos:
            return "Aún no tienes proyectos. Puedes decirme: nuevo proyecto ..."
        lineas = [f"- {p['nombre']} ({p['estado']})" for p in proyectos]
        return "Tus proyectos:\n" + "\n".join(lineas)
