# Arquitectura de TurnoFácil

## Recorrido de una reserva

```mermaid
flowchart LR
    subgraph NAV["Navegador · static/"]
        A["reservar.html<br/>clic en «Apartar mi turno»<br/>(botón siempre activo)"]
        B["validación del navegador<br/>required + setCustomValidity<br/>(telefonoValido)"]
        C["app.js · submit<br/>inicio = fecha + hora sin zona<br/>(hora de Bogotá)"]
        D["app.js · fetch<br/>POST /api/reservas"]
        M["app.js · mensaje<br/>Listo / No se pudo reservar"]
    end

    subgraph API["Servidor · app/"]
        E["models.py · ReservaIn<br/>validación Pydantic"]
        F["routes/reservas.py · crear_reserva<br/>teléfono de 10 dígitos;<br/>nombre de al menos 2 letras"]
        G["routes/reservas.py · _leer_inicio<br/>→ hora de Bogotá;<br/>agenda.py · en_la_cuadricula"]
        H["db.py · conectar<br/>+ BEGIN IMMEDIATE"]
        I["routes/reservas.py<br/>SELECT servicios WHERE id"]
        J["services/agenda.py<br/>dentro_de_horario"]
        N["routes/reservas.py · _validar_que_no_paso<br/>validar_fecha + hora_ya_empezo"]
        K["routes/reservas.py · _citas_del_dia<br/>+ services/agenda.py · hay_silla_libre"]
        L["routes/reservas.py<br/>INSERT INTO reservas + commit"]
    end

    DB[("data/turnofacil.db<br/>tabla reservas")]

    A --> B --> C --> D --> E
    E -- "OK" --> F
    E -- "inválido" --> X422a["422"]
    F -- "OK" --> G
    F -- "teléfono o nombre mal" --> X422b["422"]
    G -- "OK" --> H --> I
    G -- "fecha mal escrita, no es :00 ni :30" --> X422c["422"]
    I -- "existe" --> J
    I -- "no existe" --> X404["404"]
    J -- "dentro" --> N
    J -- "fuera de horario, domingo o festivo" --> X409a["409"]
    N -- "OK" --> K
    N -- "pasada, > 30 días o ya empezó" --> X422d["422"]
    K -- "no se cruza" --> L
    K -- "se monta sobre otra cita" --> X409b["409"]
    L --> DB
    L -- "201 {id, fecha, hora, servicio}" --> M
    X422a & X422b & X422c & X422d & X404 & X409a & X409b -. "detail" .-> M
```

## Afirmaciones verificadas contra el código

| Afirmación | ¿Correcta? | Evidencia |
|---|---|---|
| El backend usa Flask y corre en el puerto 5000. | | |
| Los datos de ejemplo se crean al iniciar la app. | | |
| La app valida que las citas no se crucen. | | |
