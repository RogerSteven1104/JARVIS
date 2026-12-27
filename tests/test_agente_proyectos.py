from datetime import date

import pytest

from agents.agente_proyectos import AgenteProyectos
from core.registro_proyectos import RegistroProyectos


HOY = date(2026, 12, 27)  # domingo


def crear_agente(tmp_path):
    return AgenteProyectos(
        RegistroProyectos(archivo_proyectos=tmp_path / "proyectos.json"),
        obtener_hoy=lambda: HOY,
    )


def test_cumple_el_contrato(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.nombre == "proyectos"
    assert agente.descripcion


def test_reconoce_sus_mensajes(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.puede_manejar("Nuevo proyecto: JARVIS")
    assert agente.puede_manejar("agrega el proyecto App de gastos")
    assert agente.puede_manejar("¿Qué proyectos tengo?")
    assert agente.puede_manejar("terminé el proyecto JARVIS")
    assert not agente.puede_manejar("me llamo Roger")


def test_registrar_y_listar(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.ejecutar("Nuevo proyecto: JARVIS.") == "Proyecto 'JARVIS' registrado."
    agente.ejecutar("agrega el proyecto App de gastos")

    assert agente.ejecutar("mis proyectos") == (
        "Tus proyectos:\n- JARVIS (activo)\n- App de gastos (activo)"
    )


def test_no_duplica(tmp_path):
    agente = crear_agente(tmp_path)
    agente.ejecutar("nuevo proyecto JARVIS")

    assert agente.ejecutar("nuevo proyecto jarvis") == (
        "El proyecto 'jarvis' ya estaba registrado."
    )


def test_completar(tmp_path):
    agente = crear_agente(tmp_path)
    agente.ejecutar("nuevo proyecto JARVIS")

    assert agente.ejecutar("Terminé el proyecto JARVIS") == (
        "¡Bien hecho! Marqué 'JARVIS' como terminado."
    )
    assert agente.ejecutar("terminé el proyecto Otro") == (
        "No encontré el proyecto 'Otro'. Tus proyectos son: JARVIS."
    )


def test_lista_vacia(tmp_path):
    agente = crear_agente(tmp_path)

    assert agente.ejecutar("mis proyectos") == (
        "Aún no tienes proyectos. Puedes decirme: nuevo proyecto ..."
    )


@pytest.fixture
def agente(tmp_path):
    agente = crear_agente(tmp_path)
    agente.ejecutar("nuevo proyecto JARVIS")
    return agente


def test_tareas_fecha_y_proximo_paso(agente):
    assert agente.ejecutar("Nueva tarea en JARVIS: Probar el Menú") == (
        "Agregué la tarea 1 a 'JARVIS': Probar el Menú"
    )
    assert agente.ejecutar("nueva tarea en jarvis: Escribir guía para mañana") == (
        "Agregué la tarea 2 a 'JARVIS': Escribir guía (para el 28/12/2026)"
    )
    assert agente.ejecutar("fecha de JARVIS: 15/01/2027") == "Fecha de 'JARVIS': 15/01/2027"

    # Sin elegir, el próximo paso es la tarea con la fecha más cercana.
    assert agente.ejecutar("mis proyectos") == (
        "Tus proyectos:\n"
        "- JARVIS (activo) | fecha: 15/01/2027 | tareas hechas: 0 de 2\n"
        "  Próximo paso: Escribir guía (para el 28/12/2026)"
    )

    agente.ejecutar("próximo paso de JARVIS: 1")
    assert agente.ejecutar("¿Próximo paso de JARVIS?") == (
        "Próximo paso de 'JARVIS': Probar el Menú"
    )

    assert agente.ejecutar("terminé la tarea 1 de JARVIS") == (
        "¡Bien hecho! Terminaste: Probar el Menú\n"
        "Próximo paso: Escribir guía (para el 28/12/2026)"
    )
    assert agente.ejecutar("ver proyecto JARVIS") == (
        "JARVIS (activo) | fecha: 15/01/2027 | tareas hechas: 1 de 2\n"
        "  Próximo paso: Escribir guía (para el 28/12/2026)\n"
        "  1. [x] Probar el Menú\n"
        "  2. [ ] Escribir guía (para el 28/12/2026)"
    )


def test_proximo_paso_nuevo_se_agrega_como_tarea(agente):
    agente.ejecutar("nueva tarea en JARVIS: vieja para hoy")

    assert agente.ejecutar("próximo paso de JARVIS: comprar dominio") == (
        "Próximo paso de 'JARVIS': comprar dominio (tarea 2)"
    )
    assert "Próximo paso: comprar dominio" in agente.ejecutar("mis proyectos")


def test_mis_tareas_ordena_por_fecha_y_avisa_vencidas(agente):
    agente.ejecutar("nuevo proyecto Web")
    agente.ejecutar("nueva tarea en JARVIS: sin fecha")
    agente.ejecutar("nueva tarea en JARVIS: luego para el viernes")
    agente.ejecutar("nueva tarea en Web: tarde para 20/12/2026")

    assert agente.ejecutar("mis tareas") == (
        "Tus tareas pendientes:\n"
        "- Web, tarea 1: tarde (para el 20/12/2026, vencida)\n"
        "- JARVIS, tarea 2: luego (para el 01/01/2027)\n"
        "- JARVIS, tarea 1: sin fecha"
    )


def test_para_sin_fecha_queda_en_la_tarea(agente):
    assert agente.ejecutar("nueva tarea en JARVIS: comprar regalo para mamá") == (
        "Agregué la tarea 1 a 'JARVIS': comprar regalo para mamá"
    )


def test_no_confunde_proyectos_con_nombres_parecidos(agente):
    agente.ejecutar("nuevo proyecto App")
    assert "No encontré el proyecto 'App web'" in agente.ejecutar("nueva tarea en App web: x")

    agente.ejecutar("nuevo proyecto App web")
    assert "a 'App web': x" in agente.ejecutar("nueva tarea en App web: x")
    assert "a 'App': x" in agente.ejecutar("nueva tarea en el proyecto App: x")


def test_el_contenido_de_una_tarea_no_es_otra_orden(agente):
    agente.ejecutar("nueva tarea en JARVIS: crear nuevo proyecto Demo")

    assert "Demo (activo)" not in agente.ejecutar("mis proyectos")


@pytest.mark.parametrize("mensaje, esperado", [
    ("nuevo proyecto", "Falta un dato"),
    ("nueva tarea", "Dime el proyecto y la tarea"),
    ("nueva tarea comprar pan", "Dime el proyecto y la tarea"),
    ("nueva tarea en JARVIS", "Dime el proyecto y la tarea"),
    ("nueva tarea en Otro: x", "No encontré el proyecto 'Otro'"),
    ("nueva tarea en JARVIS: x para 31/02/2027", "No entendí la fecha"),
    ("terminé la tarea", "Dime el número"),
    ("terminé la tarea 9 de JARVIS", "no tiene una tarea 9"),
    ("próximo paso de JARVIS", "no tiene tareas pendientes"),
    ("próximo paso de JARVIS: 9", "no tiene una tarea pendiente"),
    ("fecha de JARVIS: algún día", "No entendí la fecha"),
    ("fecha de Otro: 15/01", "No encontré el proyecto 'Otro'"),
    ("ver proyecto Otro", "No encontré el proyecto 'Otro'"),
    ("mis tareas", "No tienes tareas pendientes"),
])
def test_explica_que_falta(agente, mensaje, esperado):
    assert agente.puede_manejar(mensaje)
    assert esperado in agente.ejecutar(mensaje)
    assert "tareas" not in agente.registro.listar()[0]


def test_no_toma_fechas_que_no_son_de_proyectos(agente):
    assert not agente.puede_manejar("fecha de la independencia de Perú")


def test_tarea_nueva_reactiva_proyecto_terminado(agente):
    agente.ejecutar("terminé el proyecto JARVIS")

    assert "activo otra vez" in agente.ejecutar("nueva tarea en JARVIS: algo más")
    assert "JARVIS (activo)" in agente.ejecutar("mis proyectos")


def test_consultar_fecha(agente):
    assert "aún no tiene fecha" in agente.ejecutar("fecha de JARVIS")
    agente.ejecutar("fecha de JARVIS: 15/01/2027")
    assert agente.ejecutar("¿Fecha de JARVIS?") == "Fecha de 'JARVIS': 15/01/2027"


def test_nombres_que_incluyen_palabras_de_la_orden(agente):
    for nombre in ("Prueba", "de prueba", "Proyecto X"):
        agente.ejecutar(f"nuevo proyecto {nombre}")

    assert "a 'Prueba': a" in agente.ejecutar("nueva tarea en Prueba: a")
    assert "de 'Prueba'" in agente.ejecutar("próximo paso de Prueba")
    assert "a 'de prueba': b" in agente.ejecutar("nueva tarea en de prueba: b")
    assert "a 'Proyecto X': c" in agente.ejecutar("nueva tarea en Proyecto X: c")
