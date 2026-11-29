def test_crea_una_reserva(cliente):
    r = cliente.post(
        "/api/reservas",
        json={"cliente": "Ana Pérez", "telefono": "3001234567", "servicio_id": 1, "inicio": "2027-01-16T10:00:00"},
    )
    assert r.status_code == 201
    assert r.json()["hora"] == "10:00"
