"""H2 · solución de referencia de la Actividad 2."""

RESERVA = {"cliente": "Ana Pérez", "telefono": "3001234567", "servicio_id": 1, "fecha": "2027-01-16", "hora": "10:00"}


def crear(cliente, **cambios):
    return cliente.post("/api/reservas", json={**RESERVA, **cambios}).json()["id"]


def test_cancelar_libera_el_horario(cliente):
    cita = crear(cliente)
    r = cliente.post(f"/api/reservas/{cita}/cancelar", json={"telefono": "300 123 4567"})
    assert r.status_code == 200
    assert cliente.get("/api/reservas", params={"fecha": "2027-01-16"}).json() == []


def test_telefono_distinto_no_cambia_nada(cliente):
    cita = crear(cliente)
    r = cliente.post(f"/api/reservas/{cita}/cancelar", json={"telefono": "3119999999"})
    assert r.status_code == 403
    assert len(cliente.get("/api/reservas", params={"fecha": "2027-01-16"}).json()) == 1


def test_reprogramar_respeta_cruces(cliente):
    crear(cliente, telefono="3005550000", hora="11:00")
    cita = crear(cliente)
    r = cliente.post(
        f"/api/reservas/{cita}/reprogramar", json={"telefono": "3001234567", "fecha": "2027-01-16", "hora": "11:00"}
    )
    assert r.status_code == 409


def test_reprogramar_a_un_horario_libre(cliente):
    cita = crear(cliente)
    r = cliente.post(
        f"/api/reservas/{cita}/reprogramar", json={"telefono": "3001234567", "fecha": "2027-01-16", "hora": "10:30"}
    )
    assert r.status_code == 200 and r.json()["hora"] == "10:30"
