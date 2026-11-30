# Contribuyendo a METAForge

Gracias por tu interés en METAForge. Para mantener la calidad del proyecto:

1. **Copias de seguridad.** Si vas a modificar un fichero importante,
   haz una copia local antes de editar.
2. **Ramas.** No trabajes directamente en `main`. Crea una rama:
   ```bash
   git checkout -b feature/nombre
   ```
3. **Pruebas.** Añade o actualiza pruebas para cada cambio y ejecuta:
   ```bash
   python3 tests/run_tests.py --verbose
   ```
4. **Documentación.** Si añades funcionalidad, actualiza `README.md`,
   `ARCHITECTURE.md` o `docs/`.
5. **Mantenimiento.** Cuando el PR esté listo, un revisor lo aplica a
   `main`. El autor del proyecto (CO) revisa la calidad antes de fusionar.
6. **Releases.** Las versiones se anotan en `docs/CHANGELOG.md` antes de
   publicar una nueva.

## Convenciones de código

- Nombres de funciones en `snake_case` (idioma Python).
- Comentarios en españa (idioma de uso del proyecto).
- Excepciones personalizadas en `core/exceptions.py` (no `Exception` genérico).
- El archivo original nunca se sobrescribe; la herramienta guarda siempre
  en una ruta distinta.

## Pull Request

El squash de la rama incluirá:
- Código.
- Pruebas actualizadas.
- Breve nota de cambios.
- Documentación actualizada (si aplica).
