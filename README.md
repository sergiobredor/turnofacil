# TurnoFácil

Sistema de reservas en línea para **Barbería La Esquina** (negocio ficticio).

## Tecnología

- Backend: **FastAPI** con base de datos **SQLite**.
- Frontend: HTML, CSS y JavaScript, sin framework.

## Cómo ejecutarlo

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abre http://localhost:8000 en el navegador.
La documentación de la API está en http://localhost:8000/docs.

## Pruebas

Con el entorno `.venv` activado:

```bash
pytest -q
```

## Estado

- Reservar una cita: listo.
- Validación de cruces de horario: debe revisarse. Solo compara la hora de inicio, no la duración de la cita.
- Consultar horarios disponibles: pendiente.
