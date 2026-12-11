import json
from pathlib import Path


class Conversation:
    def __init__(self, archivo_memoria="data/memory.json"):
        self.archivo_memoria = archivo_memoria
        self.mensajes = self._cargar_memoria()

    def _cargar_memoria(self):
        try:
            with open(self.archivo_memoria, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def agregar(self, rol, contenido):
        self.mensajes.append({
            "rol": rol,
            "contenido": contenido
        })

        self._guardar_memoria()

    def _guardar_memoria(self):
        Path(self.archivo_memoria).parent.mkdir(parents=True, exist_ok=True)
        with open(self.archivo_memoria, "w", encoding="utf-8") as archivo:
            json.dump(self.mensajes, archivo, ensure_ascii=False, indent=4)

    def obtener_mensajes(self):
        return self.mensajes.copy()

    def obtener_ultimos_mensajes(self, cantidad):
        """Devuelve solo los últimos `cantidad` mensajes del historial."""
        if cantidad <= 0:
            return []
        return self.mensajes[-cantidad:]

    def obtener_ultimos_mensajes_usuario(self, cantidad=1):
        mensajes_usuario = [
            mensaje for mensaje in self.mensajes
            if mensaje["rol"] == "usuario"
        ]
        return mensajes_usuario[-cantidad:]

