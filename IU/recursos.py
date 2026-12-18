from pathlib import Path


def recurso(ruta: str) -> str:
    return str(Path(__file__).resolve().parent / ruta)
