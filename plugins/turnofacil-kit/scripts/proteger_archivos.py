"""Hook PreToolUse: impide leer o editar .env y las bases de datos de data/."""

import json
import sys
from pathlib import PurePosixPath


def leer_ruta() -> str:
    datos = json.load(sys.stdin)
    return datos.get("tool_input", {}).get("file_path", "")


def normalizar(ruta: str) -> PurePosixPath:
    return PurePosixPath(ruta.replace("\\", "/").lower())


def motivo_de_bloqueo(ruta: PurePosixPath) -> str:
    if ruta.name == ".env":
        return "Bloqueado: .env tiene secretos y no se lee ni se edita (ver CLAUDE.md)."
    if ruta.suffix == ".db" and "data" in ruta.parts[:-1]:
        return "Bloqueado: no se tocan las bases de datos de data/. Los datos de ejemplo se cambian en app/seed.py."
    return ""


def main() -> int:
    motivo = motivo_de_bloqueo(normalizar(leer_ruta()))
    if motivo:
        print(motivo, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
