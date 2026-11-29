"""H1 · valores de control (sábado 2027-01-16, domingo 2027-01-17)."""


def horarios(cliente, fecha, servicio_id):
    return cliente.get("/api/disponibilidad", params={"fecha": fecha, "servicio_id": servicio_id}).json()["horarios"]


def test_sabado_vacio(cliente):
    assert len(horarios(cliente, "2027-01-16", 1)) == 18  # Corte: 9:00 a 17:30
    assert len(horarios(cliente, "2027-01-16", 3)) == 17  # Corte + barba: 9:00 a 17:00
    assert horarios(cliente, "2027-01-16", 3)[-1] == "17:00"


def test_domingo_sin_horarios(cliente):
    assert horarios(cliente, "2027-01-17", 1) == []


def test_una_cita_quita_los_horarios_que_se_cruzan(cliente):
    cliente.post(
        "/api/reservas",
        json={
            "cliente": "Ana Pérez",
            "telefono": "3001234567",
            "servicio_id": 1,
            "fecha": "2027-01-16",
            "hora": "10:00",
        },
    )
    corte = horarios(cliente, "2027-01-16", 1)
    combo = horarios(cliente, "2027-01-16", 3)
    assert "10:00" not in corte and "09:30" in corte  # 9:30–10:00 es contigua
    assert "09:30" not in combo  # 9:30–10:15 se cruza
