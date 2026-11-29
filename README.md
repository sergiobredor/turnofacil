# TurnoFácil

Sistema de reservas en línea para **Barbería La Esquina** (negocio ficticio del Curso de Claude Code).

## Tecnología

- Backend: Python 3.12 con **FastAPI** y SQLite.
- Frontend: HTML, CSS y JavaScript sin frameworks (carpeta `static/`).
- Pruebas: pytest.

## Cómo ejecutarlo

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abre http://localhost:8000 en el navegador. La documentación de la API está en http://localhost:8000/docs.

## Pruebas

```bash
pytest -q
```

## Estado

- Reservar una cita: listo.
- Horarios disponibles: listo.
- Validación de cruces: corregida (R2).
- Horas corridas: corregido (R1).
- Cancelar y reprogramar: listo (API).
