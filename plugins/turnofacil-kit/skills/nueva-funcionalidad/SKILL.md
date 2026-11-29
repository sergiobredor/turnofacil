---
name: nueva-funcionalidad
description: Flujo del equipo para agregar una funcionalidad a TurnoFácil (plan aprobado, cambios pequeños, pruebas y pull request). Úsala cuando el usuario pida una funcionalidad nueva, un pedido de Marta o un cambio de comportamiento de la app.
argument-hint: "[pedido en una frase]"
---

# Nueva funcionalidad en TurnoFácil

Pedido: $ARGUMENTS

1. Lee el pedido y el CLAUDE.md. Si falta información, hazme hasta 3 preguntas antes de planificar.
2. Escribe el plan en `docs/planes/<nombre-corto>.md` con la estructura de `plantilla-plan.md` (en esta carpeta). No toques código hasta que yo apruebe el plan.
3. Con el plan aprobado, crea una rama `feat/<nombre-corto>`.
4. Escribe primero las pruebas de la lógica nueva y confirma que fallan.
5. Implementa paso a paso, un cambio pequeño a la vez. No modifiques pruebas existentes.
6. Ejecuta `pytest -q` y muéstrame el resultado.
7. Pide la revisión al subagente `revisor` y resume sus hallazgos.
8. Propón los commits y la descripción del pull request: qué cambió, por qué y cómo probarlo.
