# Pruebas de METAForge

Este proyecto incluye un conjunto de pruebas automatizadas (unidades e
integración). El runner no depende de `pytest`: se puede ejecutar con el
mismo intérprete de Python.

## Prerrequisitos

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecutar todas las pruebas

```bash
python3 tests/run_tests.py --verbose
```

Sin `--verbose` solo imprime el resumen al final:

```bash
python3 tests/run_tests.py
```

## Estructura de las pruebas

```
tests/
├── run_tests.py          # Runner (sin dependencias externas)
├── test_analyzer.py      # Análisis: imágenes, documentos, binarios
├── test_binary.py        # Magic bytes, entropía, sospecha
├── test_editor.py        # Edición: añadir/editar/eliminar metadatos
└── test_workflow.py      # Ciclo completo de edición y guardado
```

Cada archivo expone funciones `test_*` que se ejecutan con `assert`.
Para añadir una prueba, crea una función `test_nombre()` en el archivo
que corresponda.

## Ejemplos de casos de prueba

### Análisis
- `test_image_exif_extraction` — verificar EXIF de una imagen real.
- `test_document_properties_extraction` — verificar autor/título de un DOCX.
- `test_unknown_file_binary_inspection` — inspección por magic bytes de un
  archivo no documentado.
- `test_extension_not_trusted` — verificar que la extensión no es fiable.

### Inspección binaria
- `test_magic_pdf` / `test_magic_elf` / `test_magic_pe` — firmas conocidas.
- `test_tampered_pdf_is_suspicious` — PDF con MZ anexado marcado como
  sospechoso.
- `test_entropy_scale` / `test_entropy_zero_on_empty` — escala de
  entropía.

### Edición
- `test_docx_add_property_and_hash` — añadir comentario, guardar copia,
  comprobar SHA256 original ≠ modificado.
- `test_docx_set_property` — sobreescribir propiedad.

### Flujo completo
- `test_full_edit_cycle_document` — carga → edición → previa → guardado →
  reporte; y volver a leer la copia para corroborar.
- `test_file_editor_without_changes_raises` — sin cambios, se lanza
  `METAForgeError`.

## Agregar un archivo de muestra

Si necesitas un fichero para una prueba:

```bash
# Colócalo en samples/ y escribe en el test:
path = os.path.join(os.path.dirname(__file__), "..", "samples", "mi_archivo")
```

> Recuerda nunca guardar credenciales, secrets o ficheros sensibles en
> `samples/`. Este directorio está pensado solo para material de prueba
> público/demostración.
