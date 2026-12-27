from datetime import date

from core.registro_proyectos import RegistroProyectos


def crear_registro(tmp_path):
    return RegistroProyectos(archivo_proyectos=tmp_path / "proyectos.json")


def test_agregar_y_listar(tmp_path):
    registro = crear_registro(tmp_path)

    assert registro.agregar("JARVIS") is True

    assert registro.listar() == [{"nombre": "JARVIS", "estado": "activo"}]


def test_no_duplica_proyectos(tmp_path):
    registro = crear_registro(tmp_path)
    registro.agregar("JARVIS")

    assert registro.agregar("jarvis") is False
    assert len(registro.listar()) == 1


def test_completar_proyecto(tmp_path):
    registro = crear_registro(tmp_path)
    registro.agregar("JARVIS")

    assert registro.completar("jarvis") is True
    assert registro.listar()[0]["estado"] == "terminado"
    assert registro.completar("Otro") is False


def test_proyectos_persisten(tmp_path):
    crear_registro(tmp_path).agregar("App de gastos")

    assert crear_registro(tmp_path).listar() == [
        {"nombre": "App de gastos", "estado": "activo"}
    ]


def test_proyectos_guardados_antes_siguen_funcionando(tmp_path):
    (tmp_path / "proyectos.json").write_text(
        '[{"nombre": "Viejo", "estado": "activo"}]', encoding="utf-8"
    )
    registro = crear_registro(tmp_path)

    assert registro.agregar_tarea("viejo", "primera") == 1
    assert registro.poner_fecha("Viejo", date(2027, 1, 15)) is True

    assert crear_registro(tmp_path).listar() == [{
        "nombre": "Viejo",
        "estado": "activo",
        "tareas": [{"texto": "primera", "hecha": False}],
        "fecha": "2027-01-15",
    }]
