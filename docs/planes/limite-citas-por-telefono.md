# Plan · Máximo 2 citas por teléfono al día

## Pedido
Evitar que una misma persona aparte muchos turnos el mismo día.

## Archivos a tocar
1. `app/routes/reservas.py`: contar las citas activas del teléfono en la fecha antes de crear la nueva.
2. `tests/test_limite_por_telefono.py`: pruebas nuevas.

## Pasos
1. Escribir las pruebas (2 citas permitidas, la tercera rechazada con 409).
2. Implementar el conteo con una consulta parametrizada.

## Pruebas
- Dos citas el mismo día con el mismo teléfono: ambas se crean.
- Tercera cita: 409 con mensaje claro.
- Otro día: se permite.

## Riesgos
- Al reprogramar, no contar la propia cita.

> Plan de prueba de la Skill: no se implementa en el curso.
