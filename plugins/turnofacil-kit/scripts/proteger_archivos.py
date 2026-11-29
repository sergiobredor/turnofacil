"""Hook PreToolUse: impide leer o editar .env y la base de datos."""

import json
import os
import sys

datos = json.load(sys.stdin)
ruta = (datos.get("tool_input") or {}).get("file_path", "")
nombre = os.path.basename(ruta)
normal = ruta.replace("\\", "/")

protegido = nombre == ".env" or (nombre.endswith(".db") and ("/data/" in normal or normal.startswith("data/")))
if protegido:
    print(f"Bloqueado por el kit de TurnoFácil: {nombre} es un archivo protegido.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
