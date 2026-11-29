# Arquitectura de TurnoFácil

## Recorrido de una reserva

```mermaid
flowchart LR
    A[reservar.html<br/>formulario] --> B[app.js<br/>iniciarFormulario]
    B -->|POST /api/reservas| C[app/routes/reservas.py<br/>crear_reserva]
    C --> D[app/services/agenda.py<br/>dentro_de_horario · hay_cruce]
    C --> E[(SQLite<br/>data/turnofacil.db)]
```

## Afirmaciones verificadas contra el código

| Afirmación | ¿Correcta? | Evidencia |
|---|---|---|
| El backend usa FastAPI y corre en el puerto 8000 | Sí | `requirements.txt`, `app/main.py`; el README decía Flask y 5000 |
| Los datos de ejemplo se crean al iniciar la app | Sí | `ciclo_de_vida` en `app/main.py` llama a `sembrar()` |
| La app valida que las citas no se crucen | **Parcial** | `hay_cruce()` solo compara la hora de inicio, no la duración |
