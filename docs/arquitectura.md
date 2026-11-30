# Arquitectura de TurnoFácil

## Recorrido de una reserva

```mermaid
flowchart LR
    subgraph NAV["Navegador · static/"]
        A["reservar.html<br/>clic en «Reservar»"]
        B["app.js · iniciarFormulario<br/>listener input:<br/>checkValidity + telefonoValido"]
        C["app.js · submit<br/>arma datos;<br/>inicio = toISOString (UTC)"]
        D["app.js · fetch<br/>POST /api/reservas"]
        M["app.js · mensaje<br/>Listo / No se pudo reservar"]
    end

    subgraph API["Servidor · app/"]
        E["models.py · ReservaIn<br/>validación Pydantic"]
        F["routes/reservas.py · crear_reserva<br/>re.sub: teléfono de 10 dígitos"]
        G["routes/reservas.py · crear_reserva<br/>fromisoformat → fecha, hora"]
        H["db.py · conectar"]
        I["routes/reservas.py<br/>SELECT servicios WHERE id"]
        J["services/agenda.py<br/>dentro_de_horario"]
        K["routes/reservas.py · _citas_del_dia<br/>+ services/agenda.py · hay_cruce"]
        L["routes/reservas.py<br/>INSERT INTO reservas + commit"]
    end

    DB[("data/turnofacil.db<br/>tabla reservas")]

    A --> B --> C --> D --> E
    E -- "OK" --> F
    E -- "inválido" --> X422a["422"]
    F -- "OK" --> G
    F -- "≠ 10 dígitos" --> X422b["422"]
    G --> H --> I
    I -- "existe" --> J
    I -- "no existe" --> X404["404"]
    J -- "dentro" --> K
    J -- "fuera de horario" --> X409a["409"]
    K -- "libre" --> L
    K -- "misma hora" --> X409b["409"]
    L --> DB
    L -- "201 {id, fecha, hora, servicio}" --> M
    X422a & X422b & X404 & X409a & X409b -. "detail" .-> M
```

## Afirmaciones verificadas contra el código

| Afirmación | ¿Correcta? | Evidencia |
|---|---|---|
| El backend usa Flask y corre en el puerto 5000. | | |
| Los datos de ejemplo se crean al iniciar la app. | | |
| La app valida que las citas no se crucen. | | |
