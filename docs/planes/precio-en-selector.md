# Plan · Mostrar el precio en el selector de servicios

## Pedido
Que el cliente vea el precio de cada servicio al escogerlo.

## Archivos a tocar
1. `static/app.js`: texto de cada opción del selector y de la lista de la página de inicio.

## Pasos
1. Crear una función `pesos()` que dé formato colombiano al precio.
2. Usarla en el selector y en la lista de servicios.

## Pruebas
- Revisión en el navegador: «Corte · $25.000», «Barba · $15.000», «Corte + barba · $35.000».

## Riesgos
- Ninguno en el backend: la API ya entrega el precio.
