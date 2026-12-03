---
name: nueva-funcionalidad
description: Flujo del equipo para implementar una funcionalidad nueva o un cambio de comportamiento en TurnoFácil. Hace preguntas, escribe un plan en docs/planes/ y se detiene hasta que se apruebe. Después trabaja en una rama feat/ con pruebas primero, cambios pequeños, pytest en verde y pull request. Úsala con los pedidos de Marta (docs/reportes/H*), cuando se agregue algo nuevo a la app o cuando cambie cómo se comporta (reglas de horario, reservas, formulario o API). No la uses para preguntas ni para cambios de documentación.
argument-hint: "[pedido en una frase]"
---

# Nueva funcionalidad

Pedido: **$ARGUMENTS**

Sigue los pasos en orden y no te saltes ninguno. Antes de empezar, lee CLAUDE.md. Sus restricciones aplican en todo momento: no leer `.env`, no tocar `data/`, no agregar dependencias sin preguntar y no modificar pruebas existentes.

## Fase 1: entender y planificar (sin tocar código)

1. **Ubica el pedido.** Busca en `docs/reportes/` el reporte que corresponde a «$ARGUMENTS» (H* para pedidos, R* para errores).
   - Si existe, léelo completo, con sus criterios de aceptación.
   - Si no existe o hay varios candidatos, pregunta cuál es. No lo inventes.
   - Si el pedido está vacío, pide una frase que lo describa y detente.

2. **Lee el contexto.** Lee `docs/arquitectura.md`, el código que el pedido afecta y sus pruebas en `tests/`. Anota los errores R* abiertos que se crucen con el pedido.
   - En esta fase no edites ni crees archivos fuera de `docs/planes/`.

3. **Pregunta antes de planificar.** Haz una lista de lo que el reporte, CLAUDE.md y el código no responden. Por ejemplo: reglas del negocio dudosas, casos borde, textos de mensajes o qué pasa con los datos existentes.
   - Haz todas las preguntas en un solo mensaje, numeradas y con una opción sugerida en cada una.
   - Las reglas del negocio las decide Marta. No las supongas.
   - Espera las respuestas antes de seguir. Si no hay nada que preguntar, dilo y explica por qué.

4. **Escribe el plan.** Cópialo de `plantilla-plan.md` (en la carpeta de esta Skill) a `docs/planes/<nombre-corto>.md`.
   - Usa un nombre en minúsculas con guiones, por ejemplo `cancelar-reprogramar.md`.
   - Toma como modelo de nivel de detalle `docs/planes/horarios-disponibles.md`.
   - Llena todas las secciones: Pedido, Archivos a tocar, Pasos, Pruebas y Riesgos.
   - Cada paso debe ser un cambio pequeño que termine con `pytest -q` y `ruff check .` en verde.
   - Cada criterio de aceptación del reporte debe tener al menos una prueba con su resultado esperado.
   - Si hay más de una forma razonable de hacerlo, compara las alternativas en una tabla y di cuál eliges y por qué.
   - Fija la fecha y la hora en las pruebas que dependan de ellas.
   - Si el pedido cambia una regla del negocio, incluye `CLAUDE.md` en los archivos a tocar.
   - Si hace falta una dependencia nueva, ponla en Riesgos como pregunta pendiente.

5. **DETENTE Y ESPERA LA APROBACIÓN.** Muestra la ruta del plan, un resumen de 3 a 5 líneas y las dudas que sigan abiertas. Después termina tu turno.
   - No crees la rama, no escribas pruebas y no toques código hasta que el usuario apruebe el plan de forma explícita (por ejemplo, «aprobado» o «adelante»).
   - Si pide cambios, ajusta el plan y vuelve a detenerte.

## Fase 2: implementar (solo con el plan aprobado)

6. **Marca el plan como aprobado.** Agrega debajo del título: «Plan aprobado el AAAA-MM-DD, todavía sin implementar.»

7. **Crea la rama.** Usa `feat/<nombre-corto>`, con el mismo nombre del plan, y créala desde `main` actualizado.
   - Si `git status` muestra cambios sin confirmar, detente y pregunta qué hacer con ellos. No los descartes ni los guardes con stash por tu cuenta.

8. **Avanza paso a paso.** Para cada paso del plan, en orden:
   1. **Primero la prueba:** escribe la prueba nueva en `tests/` y córrela para ver que falla por la razón esperada.
      ```powershell
      .\.venv\Scripts\python.exe -m pytest tests/<archivo>.py::<prueba> -q
      ```
   2. **El cambio mínimo:** escribe solo el código que hace pasar esa prueba. Usa funciones pequeñas, con una sola responsabilidad, y nombres, mensajes y comentarios en español.
   3. **Todo en verde:**
      ```powershell
      .\.venv\Scripts\python.exe -m ruff format .
      .\.venv\Scripts\python.exe -m ruff check .
      .\.venv\Scripts\python.exe -m pytest -q
      ```
      Si una prueba existente falla, corrige el código, no la prueba.
   4. **Un commit por paso,** con un mensaje en español que diga qué cambió.
   - Si un paso resulta más grande de lo planeado o el plan no sirve, detente, explica qué pasó y propone el ajuste antes de seguir.

9. **Revisa contra el pedido.** Repasa cada criterio de aceptación y la verificación a mano del plan, por ejemplo con `uvicorn app.main:app --reload --port 8000` y la página o el endpoint afectados. Si cambió una regla del negocio, confirma que CLAUDE.md ya la tiene.

10. **Abre el pull request.** Antes de hacer push, pide confirmación. Después crea el PR hacia `main` con `gh pr create`. El cuerpo debe incluir:
    - Los enlaces al reporte y al plan.
    - Qué cambió, en viñetas.
    - Los criterios de aceptación como lista de verificación.
    - La salida final de `pytest -q`.
    - Los riesgos que quedaron fuera de alcance.

## Al terminar

Informa el enlace del PR, los pasos que se hicieron y lo que se haya saltado o haya quedado pendiente, con su razón.
