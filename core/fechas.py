import re
from datetime import date, timedelta

from agents.texto import aplanar


DIAS = ("lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo")

MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
    "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)

PATRON_NUMEROS = re.compile(r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}|\d{2}))?")
PATRON_MES = re.compile(
    r"(\d{1,2}) de (" + "|".join(MESES) + r")(?: (?:de |del )?(\d{4}))?"
)


def interpretar_fecha(texto, hoy):
    """Convierte un texto como "mañana" o "15/01/2027" en una fecha.

    Devuelve None si el texto no parece una fecha. Lanza ValueError si lo
    parece pero no existe en el calendario (por ejemplo, 31/02).
    """
    texto = " ".join(aplanar(texto).strip(" .!?¡¿").split())
    texto = texto.removeprefix("el ")

    if texto == "hoy":
        return hoy
    if texto == "manana":
        return hoy + timedelta(days=1)
    if texto == "pasado manana":
        return hoy + timedelta(days=2)
    if texto in DIAS:
        # Siempre el próximo: "lunes" dicho un lunes es dentro de 7 días.
        faltan = (DIAS.index(texto) - hoy.weekday()) % 7 or 7
        return hoy + timedelta(days=faltan)

    coincidencia = PATRON_NUMEROS.fullmatch(texto)
    if coincidencia:
        dia, mes, anio = coincidencia.groups()
        return _crear_fecha(int(dia), int(mes), anio, hoy)

    coincidencia = PATRON_MES.fullmatch(texto)
    if coincidencia:
        dia, mes, anio = coincidencia.groups()
        return _crear_fecha(int(dia), MESES.index(mes) + 1, anio, hoy)

    return None


def _crear_fecha(dia, mes, anio, hoy):
    if anio is not None:
        anio = int(anio)
        return date(anio + 2000 if anio < 100 else anio, mes, dia)

    # Sin año: si la fecha ya pasó, se entiende que es la del año siguiente.
    fecha = date(hoy.year, mes, dia)
    return fecha if fecha >= hoy else date(hoy.year + 1, mes, dia)


def mostrar_fecha(fecha_iso):
    """Pasa de "2027-01-15" (como se guarda) a "15/01/2027"."""
    return date.fromisoformat(fecha_iso).strftime("%d/%m/%Y")
