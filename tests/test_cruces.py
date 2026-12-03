"""Pruebas de R2: dos citas se cruzan si sus intervalos [inicio, fin) se solapan."""

from app.services.agenda import dentro_de_horario, hay_cruce

SABADO = "2027-01-16"


def cita(hora: str, duracion_min: int) -> dict:
    return {"fecha": SABADO, "hora": hora, "duracion_min": duracion_min}


def test_mismo_inicio_se_cruzan():
    assert hay_cruce(cita("10:00", 30), [cita("10:00", 30)])


def test_solape_parcial_se_cruzan():
    # Corte + barba de 10:00 a 10:45; la nueva empieza a las 10:30.
    assert hay_cruce(cita("10:30", 30), [cita("10:00", 45)])


def test_empieza_antes_y_termina_dentro_se_cruzan():
    # Barba de 09:45 a 10:05; el corte existente empieza a las 10:00.
    assert hay_cruce(cita("09:45", 20), [cita("10:00", 30)])


def test_contiguas_no_se_cruzan():
    # Corte de 10:00 a 10:30; la nueva empieza justo a las 10:30.
    assert not hay_cruce(cita("10:30", 30), [cita("10:00", 30)])


def test_corte_y_barba_a_las_1730_queda_fuera_de_horario():
    # Terminaría a las 18:15, después del cierre.
    assert not dentro_de_horario(SABADO, "17:30", 45)
