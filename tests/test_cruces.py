"""R2 · pruebas escritas antes de corregir hay_cruce()."""

from app.services.agenda import dentro_de_horario, hay_cruce

COMBO_10 = {"fecha": "2027-01-16", "hora": "10:00", "duracion_min": 45}
CORTE_10 = {"fecha": "2027-01-16", "hora": "10:00", "duracion_min": 30}


def test_mismo_inicio_se_cruza():
    assert hay_cruce({"fecha": "2027-01-16", "hora": "10:00", "duracion_min": 20}, [CORTE_10])


def test_solape_parcial_se_cruza():
    # Corte + barba 10:00–10:45; una cita a las 10:30 se monta encima.
    assert hay_cruce({"fecha": "2027-01-16", "hora": "10:30", "duracion_min": 30}, [COMBO_10])


def test_citas_contiguas_no_se_cruzan():
    # Corte 10:00–10:30; otra cita a las 10:30 sí se permite.
    assert not hay_cruce({"fecha": "2027-01-16", "hora": "10:30", "duracion_min": 30}, [CORTE_10])


def test_fuera_de_horario():
    # Corte + barba a las 17:30 terminaría 18:15.
    assert not dentro_de_horario("2027-01-16", "17:30", 45)
