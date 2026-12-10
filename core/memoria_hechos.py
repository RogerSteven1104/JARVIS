import json
from pathlib import Path


class MemoriaHechos:
    """Guarda datos concretos sobre el usuario (por ejemplo, su nombre).

    A diferencia de Conversation, que guarda la lista de mensajes,
    esta clase guarda pares clave -> valor fáciles de consultar.
    """

    def __init__(self, archivo_hechos="data/hechos.json"):
        self.archivo_hechos = archivo_hechos
        self.hechos = self._cargar()

    def _cargar(self):
        try:
            with open(self.archivo_hechos, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _guardar(self):
        Path(self.archivo_hechos).parent.mkdir(parents=True, exist_ok=True)
        with open(self.archivo_hechos, "w", encoding="utf-8") as archivo:
            json.dump(self.hechos, archivo, ensure_ascii=False, indent=4)

    def recordar(self, clave, valor):
        self.hechos[clave] = valor
        self._guardar()

    def obtener(self, clave):
        return self.hechos.get(clave)

    def todos(self):
        return self.hechos.copy()
