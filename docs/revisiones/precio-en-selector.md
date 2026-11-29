# Revisión · Mostrar el precio en el selector

## Informe del subagente revisor
| Nivel | Archivo | Hallazgo |
|---|---|---|
| Importante | static/app.js | `iniciarAgenda()` pinta datos de clientes con `innerHTML` (punto 6 de la lista). No es parte de este cambio, pero conviene registrarlo. |
| Sugerencia | static/app.js | `pesos()` podría reutilizarse en la agenda de Marta. |
| Sugerencia | static/app.js | Falta una prueba automática del formato del precio (solo hay revisión manual). |

## Revisión humana
- Coincido con los tres hallazgos.
- Agrego: el texto del selector se lee bien en el celular (lo comprobé en el navegador).
- El hallazgo de `innerHTML` se registra para la auditoría de seguridad de la Unidad 4.
