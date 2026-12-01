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
