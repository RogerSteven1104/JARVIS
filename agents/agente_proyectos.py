import re
from datetime import date

from agents.base_agent import BaseAgent
from agents.texto import aplanar, componer, normalizar
from core.fechas import interpretar_fecha, mostrar_fecha
from core.registro_proyectos import proximo_paso


PATRON_NUEVO = re.compile(
    r"\b(?:nuevo proyecto|agrega(?:r)? (?:el )?proyecto)[:\s]+(.+)$",
    re.IGNORECASE,
)

PATRON_COMPLETAR = re.compile(
    r"\b(?:termin[eé] (?:el )?proyecto|completa(?:r)? (?:el )?proyecto)[:\s]+(.+)$",
    re.IGNORECASE,
)

# Estos patrones se buscan en el texto aplanado (minúsculas y sin tildes) y
# solo al inicio, para no confundirlos con el contenido de una tarea.
PATRON_NUEVA_TAREA = re.compile(r"(?:nueva tarea|agregar? (?:una |la )?tarea)\b(.*)$")
PATRON_COMPLETAR_TAREA = re.compile(r"(?:termine|completar?) (?:la )?tarea\b(.*)$")
PATRON_PROXIMO_PASO = re.compile(r"(?:el )?(?:proximo|siguiente) paso\b(.*)$")
PATRON_FECHA = re.compile(r"fecha (del? .+)$")
PATRON_VER = re.compile(r"(?:ver (?:el )?proyecto|(?:ver )?(?:las )?tareas del?)\s+(.+)$")

# "3 de JARVIS": número de tarea y nombre del proyecto.
PATRON_NUMERO_DE_TAREA = re.compile(r"\s*(\d+)\s+(?:del?|en)\s+(.+)$")

# Palabras que pueden ir antes del nombre: "en el proyecto JARVIS".
PATRON_PREPOSICION = re.compile(r"(?:(?:en|del?|al?|para)\s+)?")
PATRON_EL_PROYECTO = re.compile(r"(?:el\s+)?(?:proyecto\s+)?")

PEDIDOS_LISTA = (
    "mis proyectos", "lista de proyectos", "que proyectos tengo", "ver proyectos",
)
PEDIDOS_TAREAS = ("mis tareas", "que tareas tengo", "ver tareas")

# Órdenes escritas sin el dato que necesitan: se explica cómo completarlas.
ORDENES_INCOMPLETAS = {
    "nuevo proyecto": "nuevo proyecto JARVIS",
    "termine el proyecto": "terminé el proyecto JARVIS",
    "ver proyecto": "ver proyecto JARVIS",
    "tareas de": "tareas de JARVIS",
    "fecha de": "fecha de JARVIS: 15/01/2027",
}

USO_NUEVA_TAREA = (
    "Dime el proyecto y la tarea así: nueva tarea en JARVIS: probar el menú para mañana"
)
USO_COMPLETAR_TAREA = "Dime el número de la tarea así: terminé la tarea 1 de JARVIS"
USO_PROXIMO_PASO = "Dime el proyecto así: próximo paso de JARVIS: probar el menú"
USO_FECHA = (
    "No entendí la fecha. Escríbela así: 15/01/2027, 15 de enero, mañana o viernes."
)


def limpiar_nombre(texto):
    return texto.strip().strip(".!?¡¿\"'").strip()


class AgenteProyectos(BaseAgent):
    nombre = "proyectos"
    descripcion = "Organiza tus proyectos con tareas, fechas y próximo paso."
    ejemplo = (
        "\n    nuevo proyecto JARVIS"
        "\n    mis proyectos"
        "\n    ver proyecto JARVIS"
        "\n    fecha de JARVIS: 15/01/2027"
        "\n    nueva tarea en JARVIS: probar el menú para mañana"
        "\n    mis tareas"
        "\n    próximo paso de JARVIS: probar el menú"
        "\n    terminé la tarea 1 de JARVIS"
        "\n    terminé el proyecto JARVIS"
    )
    ordenes = (
        "nuevo proyecto ...",
        "agrega el proyecto ...",
        "mis proyectos",
        "ver proyectos",
        "ver proyecto ...",
        "terminé el proyecto ...",
        "nueva tarea ...",
        "agrega la tarea ...",
        "mis tareas",
        "tareas de ...",
        "terminé la tarea ...",
        "próximo paso de ...",
        "siguiente paso de ...",
        "fecha de ...",
    )

    def __init__(self, registro, obtener_hoy=date.today):
        self.registro = registro
        # Se puede reemplazar en las pruebas para fijar qué día es "hoy".
        self.obtener_hoy = obtener_hoy

    def puede_manejar(self, mensaje):
        return self._interpretar(mensaje) is not None

    def ejecutar(self, mensaje):
        accion, dato = self._interpretar(mensaje)
        return accion(dato)

    def _interpretar(self, mensaje):
        """Devuelve la acción que pide el mensaje y su dato, o None."""
        mensaje = componer(mensaje).lstrip("¿¡ ")
        plano = aplanar(mensaje)
        texto = normalizar(mensaje)

        if texto in ORDENES_INCOMPLETAS:
            return self._explicar_uso, texto

        for patron, accion in (
            (PATRON_NUEVA_TAREA, self._nueva_tarea),
            (PATRON_COMPLETAR_TAREA, self._completar_tarea),
            (PATRON_PROXIMO_PASO, self._proximo_paso),
            (PATRON_FECHA, self._poner_fecha),
            (PATRON_VER, self._ver),
        ):
            coincidencia = patron.match(plano)
            if coincidencia:
                dato = mensaje[coincidencia.start(1):]
                if accion == self._poner_fecha and not self._habla_de_proyecto(dato):
                    # Ejemplo: "fecha de la independencia" no es para este agente.
                    continue
                return accion, dato

        for patron, accion in (
            (PATRON_NUEVO, self._nuevo),
            (PATRON_COMPLETAR, self._completar),
        ):
            coincidencia = patron.search(mensaje)
            if coincidencia:
                return accion, limpiar_nombre(coincidencia.group(1))

        if any(pedido in texto for pedido in PEDIDOS_LISTA):
            return self._listar, None
        if any(pedido in texto for pedido in PEDIDOS_TAREAS):
            return self._listar_tareas, None
        return None

    # --- Encontrar de qué proyecto se habla ---

    def _separar_proyecto(self, texto):
        """Separa "en JARVIS: probar" en el proyecto y lo que sigue ("probar").

        Devuelve (proyecto, resto). El proyecto es None si no está registrado.
        """
        texto = texto.strip(" :")
        sin_preposicion = texto[PATRON_PREPOSICION.match(aplanar(texto)).end():]
        sin_prefijo = sin_preposicion[
            PATRON_EL_PROYECTO.match(aplanar(sin_preposicion)).end():
        ]
        # Primero los nombres más largos: "App web" antes que "App".
        proyectos = sorted(
            self.registro.listar(), key=lambda p: len(p["nombre"]), reverse=True
        )

        # El texto completo va al final: "de Prueba" es el proyecto "Prueba",
        # y solo si no existe se busca uno llamado "de Prueba".
        for candidato in (sin_preposicion, sin_prefijo, texto):
            for proyecto in proyectos:
                nombre = aplanar(componer(proyecto["nombre"]))
                if not aplanar(candidato).startswith(nombre):
                    continue
                resto = candidato[len(nombre):]
                if resto and not (resto[0].isspace() or resto[0] in ":,.!?"):
                    continue
                if not resto.lstrip().startswith(":") and re.search(r":\s", resto):
                    # "App web: ..." no es "App": el nombre llega hasta los ":".
                    continue
                return proyecto, resto.strip(" :,")

        return None, sin_prefijo

    def _habla_de_proyecto(self, texto):
        return ":" in texto or self._separar_proyecto(texto)[0] is not None

    def _obtener(self, texto):
        """Busca un proyecto cuando el texto es solo su nombre."""
        proyecto, resto = self._separar_proyecto(limpiar_nombre(texto))
        return proyecto if not resto else None

    def _no_encontrado(self, nombre):
        respuesta = f"No encontré el proyecto '{limpiar_nombre(nombre)}'."
        nombres = [p["nombre"] for p in self.registro.listar()]
        if nombres:
            respuesta += " Tus proyectos son: " + ", ".join(nombres) + "."
        return respuesta

    # --- Acciones ---

    def _explicar_uso(self, orden):
        return f"Falta un dato. Escríbelo así: {ORDENES_INCOMPLETAS[orden]}"

    def _nuevo(self, nombre):
        if self.registro.agregar(nombre):
            return f"Proyecto '{nombre}' registrado."
        return f"El proyecto '{nombre}' ya estaba registrado."

    def _completar(self, nombre):
        if self.registro.completar(nombre):
            return f"¡Bien hecho! Marqué '{nombre}' como terminado."
        return self._no_encontrado(nombre)

    def _nueva_tarea(self, dato):
        proyecto, texto = self._separar_proyecto(dato)
        if proyecto is None:
            nombre, dos_puntos, _ = texto.partition(":")
            return self._no_encontrado(nombre) if dos_puntos else USO_NUEVA_TAREA
        if not texto:
            return USO_NUEVA_TAREA

        try:
            texto, fecha = self._separar_fecha(texto)
        except ValueError:
            return USO_FECHA

        nombre = proyecto["nombre"]
        numero = self.registro.agregar_tarea(nombre, texto, fecha)
        respuesta = f"Agregué la tarea {numero} a '{nombre}': {texto}"
        if fecha:
            respuesta += f" (para el {mostrar_fecha(fecha.isoformat())})"
        return respuesta + self._aviso_reactivado(proyecto)

    def _separar_fecha(self, texto):
        """Separa "probar el menú para mañana" en la tarea y su fecha.

        Si lo que sigue a "para" no es una fecha, queda dentro de la tarea.
        """
        inicio = aplanar(texto).rfind(" para ")
        if inicio > 0:
            fecha = interpretar_fecha(texto[inicio + len(" para "):], self.obtener_hoy())
            if fecha is not None:
                return texto[:inicio].strip(" ,"), fecha
        return texto, None

    def _aviso_reactivado(self, proyecto):
        if proyecto["estado"] == "terminado":
            return "\nEl proyecto estaba terminado, así que lo puse activo otra vez."
        return ""

    def _completar_tarea(self, dato):
        coincidencia = PATRON_NUMERO_DE_TAREA.match(dato)
        if not coincidencia:
            return USO_COMPLETAR_TAREA
        numero = int(coincidencia.group(1))
        proyecto = self._obtener(coincidencia.group(2))
        if proyecto is None:
            return self._no_encontrado(coincidencia.group(2))

        nombre = proyecto["nombre"]
        if not self.registro.completar_tarea(nombre, numero):
            return f"'{nombre}' no tiene una tarea {numero}."

        actualizado = self.registro.obtener(nombre)
        respuesta = f"¡Bien hecho! Terminaste: {actualizado['tareas'][numero - 1]['texto']}"
        siguiente = proximo_paso(actualizado)
        if siguiente is None:
            return respuesta + f"\nNo quedan tareas pendientes en '{nombre}'."
        return respuesta + f"\nPróximo paso: {self._describir(siguiente)}"

    def _proximo_paso(self, dato):
        if not dato.strip(" :?!."):
            return USO_PROXIMO_PASO
        proyecto, texto = self._separar_proyecto(dato)
        if proyecto is None:
            return self._no_encontrado(texto.partition(":")[0])

        nombre = proyecto["nombre"]
        if not texto.strip("?!. "):
            siguiente = proximo_paso(proyecto)
            if siguiente is None:
                return f"'{nombre}' no tiene tareas pendientes."
            return f"Próximo paso de '{nombre}': {self._describir(siguiente)}"

        if texto.isdecimal():
            numero = int(texto)
            if not self.registro.elegir_proximo_paso(nombre, numero):
                return f"'{nombre}' no tiene una tarea pendiente con el número {numero}."
        else:
            try:
                texto, fecha = self._separar_fecha(texto)
            except ValueError:
                return USO_FECHA
            numero = self.registro.agregar_tarea(nombre, texto, fecha)
            self.registro.elegir_proximo_paso(nombre, numero)

        elegida = self.registro.obtener(nombre)["tareas"][numero - 1]
        return (
            f"Próximo paso de '{nombre}': {self._describir(elegida)} (tarea {numero})"
            + (self._aviso_reactivado(proyecto) if not texto.isdecimal() else "")
        )

    def _poner_fecha(self, dato):
        proyecto, texto = self._separar_proyecto(dato)
        if proyecto is None:
            return self._no_encontrado(texto.partition(":")[0])
        if not texto.strip("?!. "):
            if proyecto.get("fecha"):
                return f"Fecha de '{proyecto['nombre']}': {self._con_fecha(proyecto['fecha'])}"
            return f"'{proyecto['nombre']}' aún no tiene fecha. Ejemplo: {ORDENES_INCOMPLETAS['fecha de']}"
        try:
            fecha = interpretar_fecha(texto, self.obtener_hoy())
        except ValueError:
            fecha = None
        if fecha is None:
            return USO_FECHA
        self.registro.poner_fecha(proyecto["nombre"], fecha)
        return f"Fecha de '{proyecto['nombre']}': {mostrar_fecha(fecha.isoformat())}"

    # --- Mostrar ---

    def _con_fecha(self, fecha_iso):
        vencida = fecha_iso < self.obtener_hoy().isoformat()
        return mostrar_fecha(fecha_iso) + (", vencida" if vencida else "")

    def _describir(self, tarea):
        if tarea.get("fecha"):
            return f"{tarea['texto']} (para el {self._con_fecha(tarea['fecha'])})"
        return tarea["texto"]

    def _resumir(self, proyecto):
        """Líneas con el estado, la fecha, el avance y el próximo paso."""
        partes = [f"{proyecto['nombre']} ({proyecto['estado']})"]
        activo = proyecto["estado"] == "activo"
        if proyecto.get("fecha"):
            fecha = proyecto["fecha"]
            partes.append(
                "fecha: " + (self._con_fecha(fecha) if activo else mostrar_fecha(fecha))
            )
        tareas = proyecto.get("tareas", [])
        if tareas:
            hechas = sum(tarea["hecha"] for tarea in tareas)
            partes.append(f"tareas hechas: {hechas} de {len(tareas)}")

        lineas = [" | ".join(partes)]
        siguiente = proximo_paso(proyecto)
        if activo and siguiente:
            lineas.append(f"  Próximo paso: {self._describir(siguiente)}")
        return lineas

    def _listar(self, _):
        proyectos = self.registro.listar()
        if not proyectos:
            return "Aún no tienes proyectos. Puedes decirme: nuevo proyecto ..."
        lineas = ["Tus proyectos:"]
        for proyecto in proyectos:
            resumen = self._resumir(proyecto)
            lineas.append(f"- {resumen[0]}")
            lineas.extend(resumen[1:])
        return "\n".join(lineas)

    def _listar_tareas(self, _):
        pendientes = [
            (tarea.get("fecha") or "9999", proyecto["nombre"], numero, tarea)
            for proyecto in self.registro.listar()
            if proyecto["estado"] == "activo"
            for numero, tarea in enumerate(proyecto.get("tareas", []), start=1)
            if not tarea["hecha"]
        ]
        if not pendientes:
            return "No tienes tareas pendientes. " + USO_NUEVA_TAREA
        pendientes.sort(key=lambda p: p[0])
        return "Tus tareas pendientes:\n" + "\n".join(
            f"- {nombre}, tarea {numero}: {self._describir(tarea)}"
            for _, nombre, numero, tarea in pendientes
        )

    def _ver(self, dato):
        proyecto = self._obtener(dato)
        if proyecto is None:
            return self._no_encontrado(dato)
        lineas = self._resumir(proyecto)
        tareas = proyecto.get("tareas", [])
        if not tareas:
            lineas.append("  Aún no tiene tareas. " + USO_NUEVA_TAREA)
        for numero, tarea in enumerate(tareas, start=1):
            if tarea["hecha"]:
                lineas.append(f"  {numero}. [x] {tarea['texto']}")
            else:
                lineas.append(f"  {numero}. [ ] {self._describir(tarea)}")
        return "\n".join(lineas)
