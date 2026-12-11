import json
from pathlib import Path


class RegistroProyectos:
    """Guarda la lista de proyectos del usuario en un archivo JSON.

    Cada proyecto es un diccionario: {"nombre": "...", "estado": "activo"}.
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
            if proyecto["nombre"].lower() == nombre.lower():
                return proyecto
        return None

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

    def listar(self):
        return [proyecto.copy() for proyecto in self.proyectos]
