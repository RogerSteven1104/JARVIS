import json
from copy import deepcopy
from pathlib import Path

from agents.texto import aplanar, componer


def _igualar(texto):
    return aplanar(componer(texto))


def proximo_paso(proyecto):
    """Devuelve la tarea pendiente que toca hacer ahora, o None.

    Primero va la que el usuario eligió como próximo paso; si no eligió
    ninguna, la de fecha más cercana; y si no hay fechas, la más antigua.
    """
    pendientes = [t for t in proyecto.get("tareas", []) if not t["hecha"]]
    return min(
        pendientes,
        key=lambda t: (not t.get("prioritaria"), t.get("fecha") or "9999"),
        default=None,
    )


class RegistroProyectos:
    """Guarda los proyectos del usuario en un archivo JSON.

    Cada proyecto es un diccionario: {"nombre": "...", "estado": "activo"}.
    Si los tiene, también lleva "fecha" (AAAA-MM-DD) y "tareas". Los
    proyectos guardados antes de que existieran esos datos siguen sirviendo.
    """

    def __init__(self, archivo_proyectos="data/proyectos.json"):
        self.archivo_proyectos = archivo_proyectos
        self.proyectos = self._cargar()

    def _cargar(self):
        try:
            with open(self.archivo_proyectos, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _guardar(self):
        Path(self.archivo_proyectos).parent.mkdir(parents=True, exist_ok=True)
        with open(self.archivo_proyectos, "w", encoding="utf-8") as archivo:
            json.dump(self.proyectos, archivo, ensure_ascii=False, indent=4)

    def _buscar(self, nombre):
        for proyecto in self.proyectos:
            if _igualar(proyecto["nombre"]) == _igualar(nombre):
                return proyecto
        return None

    def obtener(self, nombre):
        """Devuelve una copia del proyecto, o None si no existe."""
        return deepcopy(self._buscar(nombre))

    def agregar(self, nombre):
        """Agrega un proyecto activo. Devuelve False si ya existía."""
        if self._buscar(nombre) is not None:
            return False
        self.proyectos.append({"nombre": nombre, "estado": "activo"})
        self._guardar()
        return True

    def completar(self, nombre):
        """Marca un proyecto como terminado. Devuelve False si no existe."""
        proyecto = self._buscar(nombre)
        if proyecto is None:
            return False
        proyecto["estado"] = "terminado"
        self._guardar()
        return True

    def poner_fecha(self, nombre, fecha):
        """Guarda la fecha límite. Devuelve False si el proyecto no existe."""
        proyecto = self._buscar(nombre)
        if proyecto is None:
            return False
        proyecto["fecha"] = fecha.isoformat()
        self._guardar()
        return True

    def agregar_tarea(self, nombre, texto, fecha=None):
        """Agrega una tarea y devuelve su número, o None si no hay proyecto.

        Si el proyecto estaba terminado, vuelve a estar activo.
        """
        proyecto = self._buscar(nombre)
        if proyecto is None:
            return None
        tarea = {"texto": texto, "hecha": False}
        if fecha is not None:
            tarea["fecha"] = fecha.isoformat()
        proyecto.setdefault("tareas", []).append(tarea)
        proyecto["estado"] = "activo"
        self._guardar()
        return len(proyecto["tareas"])

    def _buscar_tarea(self, nombre, numero):
        proyecto = self._buscar(nombre)
        tareas = proyecto.get("tareas", []) if proyecto else []
        return tareas[numero - 1] if 1 <= numero <= len(tareas) else None

    def completar_tarea(self, nombre, numero):
        """Marca una tarea como hecha. Devuelve False si no existe."""
        tarea = self._buscar_tarea(nombre, numero)
        if tarea is None:
            return False
        tarea["hecha"] = True
        tarea.pop("prioritaria", None)
        self._guardar()
        return True

    def elegir_proximo_paso(self, nombre, numero):
        """Pone una tarea pendiente como próximo paso. False si no se puede."""
        elegida = self._buscar_tarea(nombre, numero)
        if elegida is None or elegida["hecha"]:
            return False
        for tarea in self._buscar(nombre)["tareas"]:
            tarea.pop("prioritaria", None)
        elegida["prioritaria"] = True
        self._guardar()
        return True

    def listar(self):
        return deepcopy(self.proyectos)
