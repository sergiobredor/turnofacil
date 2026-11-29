def test_crea_una_reserva(cliente):
    r = cliente.post(
        "/api/reservas",
        json={
            "cliente": "Ana Pérez",
            "telefono": "3001234567",
            "servicio_id": 1,
            "fecha": "2027-01-16",
            "hora": "10:00",
        },
    )
    assert r.status_code == 201
    assert r.json()["hora"] == "10:00"


def test_guarda_la_hora_local_sin_conversion(cliente):
    """R1: la hora escogida es la que queda guardada."""
    cliente.post(
        "/api/reservas",
        json={
            "cliente": "Luis Mora",
            "telefono": "3005550000",
            "servicio_id": 2,
            "fecha": "2027-01-16",
            "hora": "10:00",
        },
    )
    ocupadas = cliente.get("/api/reservas", params={"fecha": "2027-01-16"}).json()
    assert ocupadas == [{"hora": "10:00", "duracion_min": 20}]
