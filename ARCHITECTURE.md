# Arquitectura de METAForge

## Objetivo
Proporcionar una herramienta profesional de análisis y edición de metadatos
con una arquitectura modular, comprobable y local.

---

## Diseño por capas

```
Cliente (interface/menu.py)
        │  interacción por consola, colores, navegación
        ▼
Lógica de negocio (modules/metadata_editor/)
        ├── workflow.py      ── Ciclo completo: carga → edición → vista
        │                       previa → guardado → reporte
        ├── editor.py        ── FileEdit: aplica cambios y genera SHA256
        ├── reader.py        ── Carga metadatos (analyse + credenciales)
        ├── mutations.py     ── add / set / remove (EditContext)
        ├── context.py       ── EditContext / Change
        └── handlers.py      ── Escritura por formato (bytes → bytes)
        ▼
Análisis (modules/metadata_analyzer/)
        ├── image_analyzer.py  ── EXIF, GPS, técnica de imágenes
        ├── document_analyzer.py ── PDX/DOCX/XLSX/PPTX/TXT/ODT
        ├── binary_analyzer.py ── magic bytes, entropía, firmas
        └── __init__.py        ── Dispatcher analyze_file()
        ▼
Núcleo (core/)
        ├── exceptions.py    ── METAForgeError y subclases
        ├── hasher.py        ── SHA-256/SHA1/MD5
        ├── paths.py         ── Path helpers seguros
        ├── safe_io.py       ── IO con límite de tamaño
        ├── config.py        ── Configuración global
        └── constants.py     ── Extensiones, máx tamaños
```

---

## Componentes principales

### `modules.metadata_analyzer`
- **`analyze_file(path)`**: *dispatcher*. Rutea por extensión a:
  - imágenes → `image_analyzer.image_info()`
  - documentos → `document_analyzer.document_info()`
  - desconocidos/enganosos → `binary_analyzer.analyze()`
- **`image_info(path)`**: devuelve metadatos EXIF/GPS/tecnía.
- **`document_info(path)`**: devuelve propiedades del documento.
- **`binary_analyzer.analyze(path)`**: inspección forense (magic bytes,
  entropía, firmas, detección de sospecha).

### `modules.metadata_editor`
- **`FileEditWorkflow`** (`workflow.py`): la clase de alto nivel que orquesta
  el ciclo de edición: `load → add/set/remove → preview → save → report`.
- **`FileEdit`** (`editor.py`): aplica los cambios sobre bytes y devuelve
  SHA-256 original y modificado, siempre sin sobrescribir el archivo
  original.
- **`EditContext`** (`context.py`): el estado mutable de una edición en curso.
- **`mutations.py`**: operaciones elementales (`add_entry`, `set_entry`,
  `remove_entry`) que registran cambios en el `EditContext`.
- **`handlers.py`**: funciones de escritura por formato
  (`apply_docx_bytes`, `apply_jpg_bytes`, `apply_xlsx_bytes`, …) que
  transforman bytes originales en bytes modificados.

### `core`
Núcleo compartido: excepciones, hashing, rutas seguras, configuración y
logs. Sin depender de ninguna librería de terceros para la lógica esencial.

---

## Flujo de datos (edición)

1. `FileEditWorkflow(src)` carga la información del fichero.
2. `wf.add(key, value)` / `wf.set_val()` / `wf.remove()` modifican
   `EditContext.edited_metadata` y registran `Change` + `operations`.
3. `wf.save(dst)` crea un `FileEdit`, aplica el handler de formato
   (p. ej. `apply_docx_bytes`) sobre los bytes, y escribe la copia en `dst`.
4. Se devuelve un dict con `original_sha256`, `modified_sha256`, `saved_path`,
   `format`, `operations`.

---
