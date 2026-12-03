"""R3: el formulario acepta el celular con espacios o guiones y el botón no queda bloqueado."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app.config import ADMIN_KEY

APP_JS = Path(__file__).resolve().parent.parent / "static" / "app.js"
NODE = shutil.which("node")
necesita_node = pytest.mark.skipif(NODE is None, reason="Node no está instalado")


def telefono_valido(valor: str) -> bool:
    """Ejecuta telefonoValido() de static/app.js con Node."""
    script = (
        "const codigo = require('fs').readFileSync(process.argv[1], 'utf8');"
        "const telefonoValido = new Function(codigo + '; return telefonoValido;')();"
        "console.log(JSON.stringify(telefonoValido(process.argv[2])));"
    )
    salida = subprocess.run([NODE, "-e", script, str(APP_JS), valor], capture_output=True, text=True, check=True)
    return json.loads(salida.stdout)


@necesita_node
@pytest.mark.parametrize("valor", ["3001234567", "300 123 4567", "300-123-4567", " 300 123 4567 "])
def test_r3_acepta_celular_con_espacios_o_guiones(valor):
    assert telefono_valido(valor)


@necesita_node
@pytest.mark.parametrize("valor", ["", "300 123 456", "30012345678", "300abc4567"])
def test_r3_rechaza_celular_que_no_tiene_10_numeros(valor):
    assert not telefono_valido(valor)


def test_r3_boton_de_reservar_no_empieza_desactivado(cliente):
    pagina = cliente.get("/reservar.html").text
    boton = re.search(r"<button[^>]*id=\"btn-reservar\"[^>]*>", pagina).group(0)
    assert "disabled" not in boton


def test_r3_api_guarda_el_celular_con_espacios_solo_con_numeros(cliente):
    r = cliente.post(
        "/api/reservas",
        json={"cliente": "Ana Pérez", "telefono": "300 123 4567", "servicio_id": 1, "inicio": "2027-01-16T10:00:00"},
    )
    assert r.status_code == 201
    agenda = cliente.get("/api/admin/reservas", params={"clave": ADMIN_KEY}).json()
    assert agenda[0]["telefono"] == "3001234567"
