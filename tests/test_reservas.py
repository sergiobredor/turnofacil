def test_crea_una_reserva(cliente):
    r = cliente.post(
        "/api/reservas",
        json={"cliente": "Ana Pérez", "telefono": "3001234567", "servicio_id": 1, "inicio": "2027-01-16T10:00:00"},
    )
    assert r.status_code == 201
    assert r.json()["hora"] == "10:00"


def test_r1_hora_en_utc_se_guarda_en_hora_de_bogota(cliente):
    # 15:00 en UTC son las 10:00 en Bogotá (UTC-5), como la manda el celular.
    r = cliente.post(
        "/api/reservas",
        json={"cliente": "Ana Pérez", "telefono": "3001234567", "servicio_id": 1, "inicio": "2027-01-16T15:00:00.000Z"},
    )
    assert r.status_code == 201
    assert r.json()["fecha"] == "2027-01-16"
    assert r.json()["hora"] == "10:00"


def test_r1_hora_con_desfase_de_bogota_no_cambia(cliente):
    r = cliente.post(
        "/api/reservas",
        json={
            "cliente": "Ana Pérez",
            "telefono": "3001234567",
            "servicio_id": 1,
            "inicio": "2027-01-16T10:00:00-05:00",
        },
    )
    assert r.status_code == 201
    assert r.json()["hora"] == "10:00"


def test_r1_ultima_hora_del_dia_en_utc_se_acepta(cliente):
    # 22:30 en UTC son las 17:30 en Bogotá: un corte cabe antes de las 18:00.
    r = cliente.post(
        "/api/reservas",
        json={"cliente": "Ana Pérez", "telefono": "3001234567", "servicio_id": 1, "inicio": "2027-01-16T22:30:00.000Z"},
    )
    assert r.status_code == 201
    assert r.json()["hora"] == "17:30"


def _reservar(cliente, inicio, servicio_id=1):
    return cliente.post(
        "/api/reservas",
        json={"cliente": "Ana Pérez", "telefono": "3001234567", "servicio_id": servicio_id, "inicio": inicio},
    )


def test_segunda_cita_a_la_misma_hora_usa_otra_silla(cliente):
    assert _reservar(cliente, "2027-01-16T10:00:00").status_code == 201
    assert _reservar(cliente, "2027-01-16T10:00:00").status_code == 201


def test_sexta_cita_a_la_misma_hora_no_cabe(cliente):
    for _ in range(5):
        assert _reservar(cliente, "2027-01-16T10:00:00").status_code == 201
    assert _reservar(cliente, "2027-01-16T10:00:00").status_code == 409


def test_r2_no_se_acepta_una_cita_que_empieza_durante_otras_cinco(cliente):
    # Cinco cortes + barba de 10:00 a 10:45: a las 10:30 no queda silla libre.
    for _ in range(5):
        assert _reservar(cliente, "2027-01-16T10:00:00", servicio_id=3).status_code == 201
    assert _reservar(cliente, "2027-01-16T10:30:00").status_code == 409


def test_r2_la_cita_que_termina_deja_libre_esa_hora(cliente):
    for _ in range(5):
        assert _reservar(cliente, "2027-01-16T10:00:00").status_code == 201
    assert _reservar(cliente, "2027-01-16T10:30:00").status_code == 201


def test_no_se_reserva_en_festivo(cliente):
    assert _reservar(cliente, "2026-12-08T10:00:00").status_code == 409
