# Plan H1 · Horarios disponibles

Pedido: [H1-horarios-disponibles.md](../reportes/H1-horarios-disponibles.md). Plan aprobado el 2026-12-01 e implementado en la rama `feat/horarios-disponibles`.

## Cambios aprobados después del plan

| Fecha | Quién lo decidió | Cambio | Efecto en las pruebas |
|---|---|---|---|
| 2026-12-01 | El dueño del proyecto, para cumplir R2 | Se pasa de 5 sillas a 1 (`SILLAS = 1`): una cita no se puede montar sobre otra. | Las pruebas de sillas existentes se adaptan a 1 silla. La segunda cita a la misma hora ahora da 409, y desaparecen las pruebas de «4 citas → queda una silla» y «sexta cita». |
| 2026-12-02 | El dueño del proyecto, tras la revisión | `POST /api/reservas` valida la fecha (no pasada, hasta 30 días) y que la hora no haya empezado, igual que `GET /api/horarios`. Así se cierra el riesgo de que la API directa acepte fechas que la lista no ofrece. | `tests/conftest.py` fija «hoy» en `2027-01-04 08:00` (Bogotá) para todas las pruebas, con `monkeypatch` sobre `reloj.ahora_bogota`. Las aserciones de las pruebas existentes no cambian. |

## Objetivo

Que el cliente escoja la hora de una lista que solo muestra las horas en que el servicio cabe completo, en un día de atención y con la silla libre. Así ya no escribe la hora a mano.

## Archivos a tocar

| Archivo | Cambio | Para qué |
|---|---|---|
| `app/config.py` | cambia | Agregar `SILLAS = 1` (era 5, ver «Cambios aprobados»), `DIAS_MAX_ANTICIPACION = 30` y `FESTIVOS` (objetos `date` de 2026 y 2027). |
| `app/services/reloj.py` | nuevo | `ahora_bogota()` con `datetime.now(timezone(timedelta(hours=-5)))`. Se aísla en su propio archivo para que las pruebas puedan fijar la hora. |
| `app/services/agenda.py` | cambia | Funciones nuevas: `es_dia_de_atencion`, `citas_simultaneas`, `hay_silla_libre`, `validar_fecha` y `quitar_horas_pasadas`. Se implementa `horarios_disponibles` sin cambiar su firma. `dentro_de_horario` pasa a usar `es_dia_de_atencion`. |
| `app/routes/horarios.py` | nuevo | `GET /api/horarios?fecha=AAAA-MM-DD&servicio_id=N` responde `{"fecha", "horas": [...]}`. Da 422 con un mensaje si la fecha ya pasó o está a más de 30 días, y 404 si el servicio no existe. |
| `app/main.py` | cambia | Registrar `horarios.router` antes de montar `static/`. |
| `app/routes/reservas.py` | cambia | `crear_reserva` usa `hay_silla_libre` en vez de `hay_cruce`, y valida la fecha y la hora con las mismas reglas de la lista. Así la API acepta exactamente las horas que muestra la lista, y además se resuelve R2. |
| `tests/conftest.py` | cambia | Fixture `autouse` que fija «hoy» en `2027-01-04 08:00` para que las pruebas no dependan del día en que se corren. |
| `static/reservar.html` | cambia | El campo de hora pasa de `<input type="time" id="hora">` a `<select id="hora" required>`. La fecha tiene `min` (hoy) y `max` (hoy + 30). |
| `static/app.js` | cambia | `cargarHoras()` se llama cada vez que cambia la fecha o el servicio. Llena el `<select>`, muestra «Ese día no atendemos o no quedan horas libres» si no hay horas, y muestra el `detail` si la respuesta es 422. |
| `tests/test_agenda.py` | nuevo | Pruebas unitarias de las funciones de `agenda.py`, con fecha y hora fijas. |
| `tests/test_horarios.py` | nuevo | Pruebas del endpoint, fijando `ahora_bogota` con `monkeypatch`. |
| `tests/test_reservas.py` | se agregan pruebas | Solo pruebas nuevas. La prueba existente no se modifica. |
| `CLAUDE.md` | cambia | Actualizar «Reglas del negocio»: 1 silla, festivos, tope de 30 días y sin margen entre citas. |

No se agregan dependencias. Para las fechas solo se usa `datetime` de la biblioteca estándar.

**Orden de trabajo.** Cada paso termina con `pytest -q` y `ruff check .` en verde.
1. Corregir R1 (horas corridas) en un cambio aparte, antes del paso 8.
2. Agregar los valores nuevos de `config.py` y actualizar CLAUDE.md.
3. `es_dia_de_atencion`.
4. `horarios_disponibles` sin citas.
5. Sillas: `citas_simultaneas` y `hay_silla_libre`.
6. Hoy y el tope: `ahora_bogota`, `validar_fecha` y `quitar_horas_pasadas`.
7. El endpoint `GET /api/horarios`.
8. `crear_reserva` usa la misma regla.
9. Formulario.

## Regla de cálculo

**Dónde se calcula: en el servidor.** Lo descartado y por qué:

| | En el servidor (elegida) | En el navegador |
|---|---|---|
| Ventaja | Las reglas están en un solo lugar. La misma función decide la lista y la validación de la reserva, y se prueba con pytest. | No hace falta un endpoint nuevo, y la lista cambia al instante si el cliente cambia de servicio. |
| Desventaja | Hace una petición cada vez que cambia la fecha o el servicio. | Las reglas quedan copiadas en JavaScript, y depende del reloj y la zona horaria del celular, que es lo que causó R1. |

**Reglas.** Vienen del pedido, de CLAUDE.md y de las respuestas de Marta.

1. **Día de atención:** de lunes a sábado, excepto los festivos de Colombia que están en `FESTIVOS`. Un domingo o un festivo da una lista vacía.
2. **Fecha válida:** la hora de referencia es la de Bogotá (UTC−5, sin horario de verano).
   - Una fecha pasada da 422 «La fecha ya pasó».
   - Una fecha más allá de hoy + 30 días da 422 «Solo se puede reservar con hasta 30 días de anticipación». El día 30 todavía se puede reservar.
3. **Horas candidatas:** cada 30 minutos desde las 09:00. Una hora sirve si `inicio + duración <= 18:00`.
4. **Hoy:** si la fecha es hoy, se quitan las horas que ya empezaron, es decir, las que no son posteriores a la hora actual en Bogotá.
5. **Sillas:** hay `SILLAS` sillas (hoy 1) y el cliente no escoge silla.
   - Cada cita activa ocupa el intervalo `[inicio, inicio + duración)`.
   - Una hora candidata `[s, s + d)` está libre si hay menos de `SILLAS` citas a la vez en dos tipos de momentos: el minuto `s`, y el inicio de cada cita existente que caiga dentro de `(s, s + d)`.
   - En intervalos, revisar esos momentos basta para garantizar que se le puede asignar una silla.
6. **Sin margen entre citas** (como dice R2): una cita que termina a las 10:30 deja libre la hora de las 10:30.

**Festivos propuestos.** Hay que confirmarlos con el calendario oficial antes de escribirlos en `config.py`.

- 2026: 01-01, 01-12, 03-23, 04-02, 04-03, 05-01, 05-18, 06-08, 06-15, 06-29, 07-20, 08-07, 08-17, 10-12, 11-02, 11-16, 12-08, 12-25.
- 2027: 01-01, 01-11, 03-22, 03-25, 03-26, 05-01, 05-10, 05-31, 06-07, 07-05, 07-20, 08-07, 08-16, 10-18, 11-01, 11-15, 12-08, 12-25.

## Pruebas

**Obligatorias: sábado 2027-01-16 sin citas y domingo 2027-01-17**

| Caso | Resultado esperado |
|---|---|
| Corte (30 min), sábado 2027-01-16 | 18 horas, de `09:00` a `17:30` |
| Corte + barba (45 min), sábado 2027-01-16 | 17 horas, de `09:00` a `17:00`. La última es `17:00`, porque a las `17:30` terminaría a las 18:15. |
| Barba (20 min), sábado 2027-01-16 | 18 horas, de `09:00` a `17:30` |
| Cualquier servicio, domingo 2027-01-17 | `[]` |

Estas fechas están a más de 30 días de hoy (2026-12-01), y el tope las rechazaría. Por eso se prueban de dos formas:
- Con `horarios_disponibles(...)` directamente, que no aplica el tope.
- Con el endpoint, fijando `ahora_bogota` en `2027-01-04 08:00`. El endpoint debe responder 200 con las mismas 18 y 17 horas, y `horas: []` el domingo.

Así las pruebas dan el mismo resultado sin importar el día en que se corran.

**Otros casos.** Hora fija: `ahora = 2026-12-01 08:00` en Bogotá.

| Caso | Resultado esperado |
|---|---|
| Festivo 2026-12-08 (martes) | `[]` |
| 1 cita de corte + barba a las 10:00 el 2026-12-12, pidiendo Corte | No aparecen `10:00` ni `10:30`. Siguen libres `09:30` y `11:00`. |
| Mismo caso, pidiendo Corte + barba | No aparecen `09:30`, `10:00` ni `10:30` |
| Borde de R2: 1 corte a las 10:00 | No aparece `10:00`. Sigue libre `10:30`. |
| Hoy, con `ahora = 2026-12-05 10:05` (sábado) | La primera hora es `10:30` |
| Fecha pasada 2026-11-30 | 422 «La fecha ya pasó» |
| 2026-12-31 (día 30) | Trae horas |
| 2027-01-02 (día 32) | 422 por el tope de 30 días |
| `servicio_id=99` | 404 |
| POST de una segunda cita a la misma hora | 409 (con 1 silla) |
| POST con fecha pasada, a más de 30 días o con una hora de hoy que ya empezó | 422 |

**Verificación a mano.**
1. Levantar el servidor con `uvicorn app.main:app --reload --port 8000`.
2. En `/docs`, probar `GET /api/horarios`.
3. En `/reservar.html`, escoger un sábado (aparece la lista), un domingo (aparece el mensaje) y hoy (no aparecen las horas que ya pasaron).
4. Reservar una hora y revisar que la confirmación muestre la misma hora que se escogió.

## Riesgos

- **`hay_cruce()` solo compara la hora de inicio (R2).**
  - Deja pasar cruces: un corte + barba a las 10:00 (hasta las 10:45) no impide otra cita a las 10:30.
  - Como no cuenta sillas, rechaza una segunda cita a las 10:00 aunque queden 4 sillas libres.
  - Si H1 lo reutiliza, la lista mostraría horas que se cruzan, y la reserva rechazaría horas que la lista ofrece.
  - Mitigación: la lista y la reserva usan `hay_silla_libre`, que compara intervalos completos y tiene pruebas del caso de R2.
- **R1 sin corregir:** el formulario manda la hora en UTC (`toISOString`), así que la hora guardada no coincidiría con la que el cliente escogió de la lista. R1 se corrige antes de conectar el formulario.
- **`httpx2` en `requirements.txt`:** el `TestClient` de FastAPI necesita `httpx`, que no está instalado. Además, `httpx2` puede ser una imitación de `httpx`. Hay que revisarlo antes de instalar dependencias o correr las pruebas, y cambiar dependencias requiere permiso.
- **Festivos escritos a mano:** desde 2028 la lista quedaría vacía y esos días se atenderían como normales. Para mitigarlo:
  - Dejar una nota en `config.py` y en CLAUDE.md.
  - Opcional: una prueba que falle si falta el año actual.
- **Pruebas que dependen de la fecha de hoy:** se evitan pasando `ahora` y `hoy` como parámetros, y fijando `ahora_bogota` en las pruebas del endpoint.
- **La reserva no valida fechas pasadas ni el tope de 30 días:** en el plan original quedaba fuera de H1 porque rompería la prueba existente que reserva el 2027-01-16. Se resolvió el 2026-12-02 (ver «Cambios aprobados»): la reserva valida las fechas y las pruebas fijan «hoy» en `conftest.py` sin cambiar sus aserciones.
- **Dos clientes reservan la última silla a la vez:** la reserva vuelve a validar y responde 409. El formulario muestra el mensaje y vuelve a cargar las horas.
- **Citas guardadas con la hora corrida por R1:** bloquearían sillas en horas equivocadas. Los datos en `data/` no se tocan.
- **Fuera de alcance, pero grave:** `agenda_de_marta` arma el SQL concatenando el teléfono, lo que permite inyección SQL, y la clave de administración está escrita en el código. Conviene reportarlo aparte.
