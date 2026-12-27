import main
from providers.mock_provider import MockProvider


class JarvisFalso:
    """Sustituye a Jarvis para que el test no use los archivos reales."""

    def __init__(self, provider):
        self.recibidos = []

    def procesar(self, mensaje):
        self.recibidos.append(mensaje)
        return f"eco: {mensaje}"


def simular_entradas(monkeypatch, entradas):
    # Evita que el test escriba en el archivo de registros real.
    monkeypatch.setattr(main, "configurar_logging", lambda: None)
    iterador = iter(entradas)

    def input_falso(prompt=""):
        valor = next(iterador)
        if isinstance(valor, BaseException):
            raise valor
        return valor

    monkeypatch.setattr("builtins.input", input_falso)
    monkeypatch.setattr(main, "Jarvis", JarvisFalso)
    # Nunca usar la clave real de OpenAI en los tests.
    monkeypatch.setattr(main, "crear_provider", MockProvider)
    monkeypatch.setattr(main, "cargar_env", lambda: None)


def test_ignora_vacios_y_sale(monkeypatch, capsys):
    simular_entradas(monkeypatch, ["   ", "hola", "  SALIR  "])

    main.main()

    salida = capsys.readouterr().out
    assert "JARVIS: eco: hola" in salida
    assert "eco:   " not in salida
    assert salida.strip().endswith("JARVIS: Hasta luego.")


def test_ctrl_c_cierra_sin_error(monkeypatch, capsys):
    simular_entradas(monkeypatch, [KeyboardInterrupt()])

    main.main()

    assert "JARVIS: Hasta luego." in capsys.readouterr().out
