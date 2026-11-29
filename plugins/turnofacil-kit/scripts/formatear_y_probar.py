"""Hook PostToolUse: da formato al archivo .py editado y corre las pruebas."""

import json
import subprocess
import sys

datos = json.load(sys.stdin)
ruta = (datos.get("tool_input") or {}).get("file_path", "")
if not ruta.endswith(".py"):
    sys.exit(0)

subprocess.run([sys.executable, "-m", "ruff", "format", ruta], check=False, capture_output=True)
pruebas = subprocess.run([sys.executable, "-m", "pytest", "-q"], check=False, capture_output=True, text=True)
if pruebas.returncode != 0:
    print("Las pruebas fallan después de este cambio:\n" + pruebas.stdout[-2000:], file=sys.stderr)
    sys.exit(2)
print("Formato aplicado y pruebas en verde.")
