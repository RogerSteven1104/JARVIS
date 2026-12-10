from core.memoria_hechos import MemoriaHechos


def test_recordar_y_obtener(tmp_path):
    memoria = MemoriaHechos(archivo_hechos=tmp_path / "hechos.json")

    memoria.recordar("nombre", "Roger")

    assert memoria.obtener("nombre") == "Roger"
    assert memoria.obtener("ciudad") is None


def test_hechos_persisten_en_archivo(tmp_path):
    archivo = tmp_path / "hechos.json"
    MemoriaHechos(archivo_hechos=archivo).recordar("nombre", "Roger")

    memoria_nueva = MemoriaHechos(archivo_hechos=archivo)

    assert memoria_nueva.todos() == {"nombre": "Roger"}


def test_crea_carpeta_si_no_existe(tmp_path):
    archivo = tmp_path / "data" / "hechos.json"

    MemoriaHechos(archivo_hechos=archivo).recordar("nombre", "Roger")

    assert archivo.exists()
