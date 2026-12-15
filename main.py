from config.logging_config import configurar_logging
from config.settings import JARVIS_NAME, JARVIS_VERSION
from core.jarvis import Jarvis
from providers.mock_provider import MockProvider
from providers.selector import crear_provider


def cargar_env():
    """Carga las variables del archivo .env (como OPENAI_API_KEY), si existe.

    El .env está en .gitignore, así que la clave nunca sube a GitHub.
    """
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


def main():
    configurar_logging()
    cargar_env()
    print("=" * 32)
    print(f"        {JARVIS_NAME} {JARVIS_VERSION}")
    print("=" * 32)
    print()
    provider = crear_provider()
    if isinstance(provider, MockProvider):
        print("Cerebro: simulación (sin clave de OpenAI).")
    else:
        print(f"Cerebro: OpenAI ({provider.modelo}).")

    print("JARVIS iniciado correctamente.")
    print("Escribe 'ayuda' para ver lo que sé hacer, o 'salir' para cerrar JARVIS.")
    print()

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
