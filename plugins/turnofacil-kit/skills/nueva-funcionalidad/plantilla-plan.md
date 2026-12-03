# Plan <código> · <título corto>

Pedido: [<código>-<nombre>.md](../reportes/<código>-<nombre>.md). Plan propuesto el AAAA-MM-DD, pendiente de aprobación.

## Pedido

**Objetivo.** <Qué podrá hacer el usuario cuando esto esté listo, en una o dos frases.>

**Criterios de aceptación** (copiados del reporte):
1. <criterio>
2. <criterio>

**Reglas y decisiones.** Vienen del reporte, de CLAUDE.md y de las respuestas a las preguntas.
1. **<regla>:** <cómo se aplica, con valores concretos>.
2. **<regla>:** <…>

**Fuera de alcance.** <Lo que este plan no hace a propósito.>

## Archivos a tocar

| Archivo | Cambio | Para qué |
|---|---|---|
| `app/...` | nuevo / cambia | <qué funciones o rutas, y por qué> |
| `tests/test_<...>.py` | nuevo / se agregan pruebas | <qué cubre; las pruebas existentes no se modifican> |
| `CLAUDE.md` | cambia | <solo si cambia una regla del negocio> |

Dependencias nuevas: <ninguna / cuál y por qué; requiere permiso>.

## Pasos

**Decisión de diseño.** <Si hay alternativas, compáralas. Si no, borra esta tabla.>

| | <Opción elegida> | <Opción descartada> |
|---|---|---|
| Ventaja | <…> | <…> |
| Desventaja | <…> | <…> |

**Orden de trabajo.** Rama `feat/<nombre-corto>`. Cada paso empieza con una prueba que falla y termina con `pytest -q` y `ruff check .` en verde, en un commit propio.

1. <paso pequeño: qué prueba se escribe primero y qué se cambia>
2. <…>
3. Formulario o documentación, si aplica.

## Pruebas

**Por criterio de aceptación.** Fecha y hora fijas: `ahora = AAAA-MM-DD HH:MM` en Bogotá.

| Caso | Resultado esperado |
|---|---|
| <criterio 1: entrada concreta> | <salida exacta: lista, código HTTP o mensaje> |
| <caso borde> | <…> |
| <error esperado> | <422 / 404 / 409 con su mensaje> |

**Verificación a mano.**
1. Levantar el servidor con `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000`.
2. <Qué abrir (`/docs`, `/reservar.html`, …) y qué revisar.>

## Riesgos

- **<riesgo>:** <qué puede salir mal y en qué caso>.
  - Mitigación: <cómo se evita o se detecta>.
- **Errores R* relacionados:** <cuáles se cruzan con este pedido y si se corrigen antes o quedan abiertos>.
- **Datos existentes en `data/`:** <cómo los afecta el cambio; no se tocan>.
- **Preguntas pendientes:** <lo que falta confirmar con Marta o con el equipo antes de implementar>.
