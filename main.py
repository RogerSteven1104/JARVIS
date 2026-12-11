from config.logging_config import configurar_logging
from config.settings import JARVIS_NAME, JARVIS_VERSION
from core.jarvis import Jarvis
from providers.mock_provider import MockProvider


def main():
    configurar_logging()
    print("=" * 32)
    print(f"        {JARVIS_NAME} {JARVIS_VERSION}")
    print("=" * 32)
    print()
    print("JARVIS iniciado correctamente.")
    print("Escribe 'ayuda' para ver lo que sé hacer, o 'salir' para cerrar JARVIS.")
    print()

    provider = MockProvider()
    jarvis = Jarvis(provider)

    while True:
        try:
            mensaje = input("Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C o fin de la entrada: cerramos sin mostrar un error.
            print()
            print("JARVIS: Hasta luego.")
            break

        if not mensaje:
            continue

        if mensaje.lower() == "salir":
            print("JARVIS: Hasta luego.")
            break

        respuesta = jarvis.procesar(mensaje)
        print(f"JARVIS: {respuesta}")


if __name__ == "__main__":
    main()
