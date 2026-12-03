# Lista de verificación para revisar un cambio

1. ¿El cambio hace lo que pide el plan y nada más?
2. ¿Hay pruebas nuevas para la lógica nueva o corregida? ¿Pasan todas?
3. ¿Se modificó alguna prueba existente? Si es así, ¿está justificado?
4. ¿Se agregaron dependencias? ¿Hacían falta?
5. ¿Los mensajes al usuario están en español, claros y sin datos técnicos?
6. ¿Hay datos del usuario que se pinten en la página sin escapar (innerHTML)?
7. ¿Las consultas SQL usan parámetros (?) y no texto armado?
8. ¿Aparece alguna clave, contraseña o token en el código?
9. ¿Los nombres de funciones y variables se entienden?
10. ¿El cambio es pequeño y fácil de revertir?

Cópiala a `docs/checklist-revision.md` en tu repositorio.
