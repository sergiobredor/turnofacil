"""Hook PostToolUse: formatea con ruff el .py editado y corre las pruebas."""

import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PYTHON_VENV = RAIZ / ".venv" / "Scripts" / "python.exe"
LINEAS_FINALES = 40


def leer_ruta_editada() -> str:
    datos = json.load(sys.stdin)
    return datos.get("tool_input", {}).get("file_path", "")


def ejecutar_modulo(*argumentos: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(PYTHON_VENV), "-m", *argumentos],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def final_de_salida(resultado: subprocess.CompletedProcess) -> str:
    lineas = (resultado.stdout + resultado.stderr).strip().splitlines()
    return "\n".join(lineas[-LINEAS_FINALES:])


def main() -> int:
    ruta = leer_ruta_editada()
    if not ruta.endswith(".py"):
        return 0
    formato = ejecutar_modulo("ruff", "format", ruta)
    if formato.returncode != 0:
        print(f"ruff format falló en {ruta}:\n{final_de_salida(formato)}", file=sys.stderr)
        return 2
    pruebas = ejecutar_modulo("pytest", "-q")
    if pruebas.returncode != 0:
        print(f"Las pruebas fallaron después de editar {ruta}:\n{final_de_salida(pruebas)}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
