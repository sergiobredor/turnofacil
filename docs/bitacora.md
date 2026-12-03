# Bitácora de errores

## R1 · Las horas salen corridas

Reporte: [docs/reportes/R1-horas-corridas.md](reportes/R1-horas-corridas.md)

### Síntoma

Un cliente reservó a las 10:00 y la confirmación y la agenda de Marta mostraron las 15:00. El corrimiento es de exactamente 5 horas, la diferencia entre la hora de Bogotá (UTC−5) y UTC.

### Reproducción

1. En `reservar.html`, con el computador en la zona America/Bogota, reservar un Corte el sábado 2027-01-16 a las 10:00.
2. En el navegador que todavía tenía guardado el `app.js` anterior al commit `0ebe0bc`, la cita quedó a las 15:00.
3. Ese `app.js` arma `inicio` con `new Date("2027-01-16T10:00").toISOString()`, que en Bogotá da `2027-01-16T15:00:00.000Z`.

Con el código actual, la API guarda las 10:00 tanto si recibe `2027-01-16T10:00:00` como si recibe `2027-01-16T15:00:00.000Z` (prueba hecha contra una base de datos temporal).

### Causa raíz

Hubo dos causas, una después de la otra:

1. **El código original (antes de `0ebe0bc`).** El formulario pasaba la hora a UTC con `toISOString()` y la API guardaba esa hora UTC como si fuera la de la barbería: `datetime.fromisoformat(datos.inicio.replace("Z", "+00:00"))`. El commit `0ebe0bc` corrigió los dos lados. El formulario manda la hora sin zona ([static/app.js:121](../static/app.js)) y la API pasa a hora de Bogotá cualquier hora con zona ([app/services/reloj.py](../app/services/reloj.py)).
2. **El caché del navegador (lo que se veía después de `0ebe0bc`).** `reservar.html` cargaba `app.js` siempre con el mismo nombre, y el servidor lo entrega sin `Cache-Control`, solo con `ETag` y `Last-Modified`. Sin esa cabecera, el navegador puede reusar por su cuenta la copia guardada sin preguntarle al servidor. Por eso seguía corriendo el `toISOString()` viejo.

### Por qué no lo veía todo el mundo

- Solo afectaba a los navegadores que ya habían abierto `reservar.html` antes de la corrección y conservaban el `app.js` viejo. Quien entraba por primera vez, borraba el caché o recargaba con Ctrl+Shift+R recibía el archivo nuevo.
- El navegador decide por su cuenta cuánto tiempo reusa un archivo sin `Cache-Control`, así que el error aparecía y desaparecía según el dispositivo.
- El corrimiento depende de la zona horaria del dispositivo. En Bogotá es de +5 horas. En un dispositivo configurado en UTC no habría corrimiento.
- Las pruebas de la API no lo detectan, porque llaman a la API directamente y no pasan por el caché del navegador.

### Corrección

- [static/reservar.html](../static/reservar.html) ahora carga `app.js?v=20261201`. Como la dirección cambió, el navegador no encuentra la copia vieja y baja el archivo corregido. **Hay que cambiar el valor de `v` cada vez que cambie `app.js`.**
- La API, `app.js` y las pruebas existentes no cambian.
- Prueba nueva: `tests/test_estaticos.py::test_r1_reservar_pide_app_js_con_version`.
- `pytest -q`: 49 pruebas pasan.

**Pendiente:** `index.html` y `admin.html` siguen cargando `app.js` sin versión. Hoy no envían horas, pero conviene versionarlos también, o enviar `Cache-Control: no-cache` desde el servidor para que el navegador siempre pregunte si hay una versión nueva.
