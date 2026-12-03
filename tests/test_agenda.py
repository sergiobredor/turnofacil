"""Pruebas de las reglas de la agenda, con fecha y hora fijas."""

from datetime import date, datetime

import pytest

from app.services.agenda import (
    citas_simultaneas,
    dentro_de_horario,
    es_dia_de_atencion,
    hay_silla_libre,
    horarios_disponibles,
    quitar_horas_pasadas,
    validar_fecha,
)
from app.services.reloj import ZONA_BOGOTA

CORTE = 30
BARBA = 20
CORTE_Y_BARBA = 45

SABADO = "2027-01-16"
DOMINGO = "2027-01-17"
SABADO_DICIEMBRE = "2026-12-12"
HOY = date(2026, 12, 1)


def citas(hora: str, duracion_min: int, cantidad: int, fecha: str = SABADO_DICIEMBRE) -> list[dict]:
    return [{"fecha": fecha, "hora": hora, "duracion_min": duracion_min}] * cantidad


def cada_media_hora(desde: str, hasta: str) -> list[str]:
    inicio = int(desde[:2]) * 60 + int(desde[3:])
    fin = int(hasta[:2]) * 60 + int(hasta[3:])
    return [f"{m // 60:02d}:{m % 60:02d}" for m in range(inicio, fin + 1, 30)]


# Día de atención


def test_sabado_es_dia_de_atencion():
    assert es_dia_de_atencion(date(2027, 1, 16))


def test_domingo_no_es_dia_de_atencion():
    assert not es_dia_de_atencion(date(2027, 1, 17))


def test_festivo_entre_semana_no_es_dia_de_atencion():
    assert not es_dia_de_atencion(date(2026, 12, 8))


def test_no_se_reserva_en_festivo():
    assert not dentro_de_horario("2026-12-08", "10:00", CORTE)


# Horarios sin citas (casos obligatorios)


def test_corte_el_sabado_da_18_horas():
    horas = horarios_disponibles(SABADO, CORTE, [])
    assert horas == cada_media_hora("09:00", "17:30")
    assert len(horas) == 18


def test_corte_y_barba_el_sabado_termina_a_las_17():
    horas = horarios_disponibles(SABADO, CORTE_Y_BARBA, [])
    assert horas == cada_media_hora("09:00", "17:00")
    assert len(horas) == 17


def test_barba_el_sabado_da_18_horas():
    horas = horarios_disponibles(SABADO, BARBA, [])
    assert horas == cada_media_hora("09:00", "17:30")
    assert len(horas) == 18


@pytest.mark.parametrize("duracion_min", [CORTE, BARBA, CORTE_Y_BARBA])
def test_domingo_no_hay_horas(duracion_min):
    assert horarios_disponibles(DOMINGO, duracion_min, []) == []


def test_festivo_no_hay_horas():
    assert horarios_disponibles("2026-12-08", CORTE, []) == []


# Cruces: una cita no se puede montar sobre otra (1 silla, R2)


def test_una_cita_larga_ocupa_las_horas_que_toca_pidiendo_corte():
    horas = horarios_disponibles(SABADO_DICIEMBRE, CORTE, citas("10:00", CORTE_Y_BARBA, 1))
    assert "10:00" not in horas
    assert "10:30" not in horas
    assert "09:30" in horas
    assert "11:00" in horas


def test_una_cita_larga_ocupa_las_horas_que_toca_pidiendo_corte_y_barba():
    horas = horarios_disponibles(SABADO_DICIEMBRE, CORTE_Y_BARBA, citas("10:00", CORTE_Y_BARBA, 1))
    assert "09:30" not in horas
    assert "10:00" not in horas
    assert "10:30" not in horas
    assert "09:00" in horas
    assert "11:00" in horas


def test_r2_no_aparece_una_hora_que_terminaria_dentro_de_otra_cita():
    # Corte de 10:00 a 10:30: un corte + barba a las 09:30 terminaría a las 10:15.
    horas = horarios_disponibles(SABADO_DICIEMBRE, CORTE_Y_BARBA, citas("10:00", CORTE, 1))
    assert "09:30" not in horas
    assert "09:00" in horas


def test_r2_la_cita_que_termina_deja_libre_esa_hora():
    horas = horarios_disponibles(SABADO_DICIEMBRE, CORTE, citas("10:00", CORTE, 1))
    assert "10:00" not in horas
    assert "10:30" in horas


def test_citas_simultaneas_no_cuenta_la_que_ya_termino():
    existentes = citas("10:00", CORTE, 2)
    assert citas_simultaneas(10 * 60, existentes) == 2
    assert citas_simultaneas(10 * 60 + 29, existentes) == 2
    assert citas_simultaneas(10 * 60 + 30, existentes) == 0


def test_no_cabe_si_otra_cita_empieza_mientras_la_nueva_esta_en_curso():
    # Una barba empieza a las 10:20: un corte a las 10:00 se cruza; una barba a las 10:00 termina justo a tiempo.
    existentes = citas("10:20", BARBA, 1)
    assert not hay_silla_libre("10:00", CORTE, existentes)
    assert hay_silla_libre("10:00", BARBA, existentes)


# Fecha válida y horas que ya pasaron


def test_fecha_pasada():
    with pytest.raises(ValueError, match="La fecha ya pasó"):
        validar_fecha(date(2026, 11, 30), HOY)


def test_hoy_es_fecha_valida():
    validar_fecha(HOY, HOY)


def test_el_dia_30_todavia_se_puede_reservar():
    validar_fecha(date(2026, 12, 31), HOY)


@pytest.mark.parametrize("dia", [date(2027, 1, 1), date(2027, 1, 2)])
def test_mas_de_30_dias_no_se_puede_reservar(dia):
    with pytest.raises(ValueError, match="hasta 30 días de anticipación"):
        validar_fecha(dia, HOY)


def test_hoy_se_quitan_las_horas_que_ya_empezaron():
    ahora = datetime(2026, 12, 5, 10, 5, tzinfo=ZONA_BOGOTA)
    horas = quitar_horas_pasadas(horarios_disponibles("2026-12-05", CORTE, []), date(2026, 12, 5), ahora)
    assert horas[0] == "10:30"


def test_hoy_a_la_hora_en_punto_esa_hora_ya_no_aparece():
    ahora = datetime(2026, 12, 5, 10, 0, tzinfo=ZONA_BOGOTA)
    horas = quitar_horas_pasadas(["09:30", "10:00", "10:30"], date(2026, 12, 5), ahora)
    assert horas == ["10:30"]


def test_otro_dia_no_se_quitan_horas():
    ahora = datetime(2026, 12, 5, 10, 5, tzinfo=ZONA_BOGOTA)
    horas = ["09:00", "09:30"]
    assert quitar_horas_pasadas(horas, date(2026, 12, 7), ahora) == horas
