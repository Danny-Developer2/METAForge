# METAForge — Analizador y Editor de Metadatos

Herramienta profesional, de código abierto y sin servicios externos para
**Kali Linux** que permite analizar, visualizar, modificar y comprobar
metadatos de imágenes y documentos (y otros ficheros por *magic bytes*).

Todo se ejecuta **localmente**; no depende de internet, APIs remotas ni
servicios externos para analizar los archivos.

---

## ¿Qué hace?

### 1. Análisis (lectura)
- **Imágenes**: EXIF, GPS, fecha/hora, fabricante y modelo, software,
  resolución, orientación, perfil de color, comentarios y miniaturas.
- **Documentos**: autor, creador, aplicación, fechas, título, asunto,
  comentarios y propiedades internas.
- **Otros archivos**: tipo detectado por *magic bytes* (no solo extensión),
  hash SHA-256, tamaño, entropía y firmas conocidas.

### 2. Edición (escritura)
- Añadir/sobreescribir propiedades.
- Eliminar propiedades seleccionadas o todo el metadato.
- Guardar una **copia modificada** sin tocar el original.
- Generar un reporte de modificaciones (SHA256 original/final, operaciones).

### 3. Operaciones complementarias
- Comparar archivos original vs modificado (SHA256).
- Inspeccionar estructura binaria de cabeceras.
- Detectar contenido sospechoso (firmas anidaduras, entropía alta, MZ/EXE
  sobre PDF, etc.).

---

## Instalación

Crea un entorno virtual y activa:

```bash
cd METAForge
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

Instala las dependencias:

```bash
pip install -r requirements.txt
```

> El proyecto ya incluye una imagen de desarrollo con el `venv` preparado;
> solo instala las dependencias si las necesitas.

---

## Uso

### Interfaz por consola (menú)

```bash
python3 main.py
```

El menu muestra:

```
[1]  Analizar metadatos (imágenes y documentos)
[2]  Editar metadatos (añadir / eliminar / guardar copia)
[3]  Comparar archivos original vs modificado (SHA256)
[4]  Inspeccionar estructura binaria (magic bytes)
[5]  Detectar contenido sospechoso
[6]  Salir
```

### Usar como librería

```python
from modules.metadata_analyzer import analyze_file
from modules.metadata_editor import FileEditWorkflow

# Analizar
info = analyze_file("foto.jpg")
print(info["exif"]["Software"])

# Editar (sin tocar el original)
wf = FileEditWorkflow("foto.jpg", metadata=info)
wf.add("comments", "Completado por METAForge")
result = wf.save("foto.edit.jpg")
print(result["original_sha256"], result["modified_sha256"])
```

---

## Estructura del proyecto

```
METAForge/
├── main.py                       # Punto de entrada (menú)
├── requirements.txt
├── samples/                      # Ficheros de ejemplo
├── tests/                        # Pruebas unitarias e integración
│   ├── run_tests.py
│   └── test_*.py
├── core/                         # Núcleo (excepciones, hasher,paths...)
│   ├── config.py
│   ├── constants.py
│   ├── exceptions.py
│   ├── hasher.py
│   ├── logging.py
│   ├── paths.py
│   └── safe_io.py
├── modules/
│   ├── metadata_analyzer/        # Analizador de metadatos
│   │   ├── image_analyzer.py
│   │   ├── document_analyzer.py
│   │   ├── binary_analyzer.py
│   │   └── __init__.py
│   └── metadata_editor/          # Editor de metadatos
│       ├── context.py
│       ├── mutations.py
│       ├── reader.py
│       ├── handlers.py
│       ├── editor.py
│       └── workflow.py
└── interface/
    └── menu.py                   # Menú interactivo con colores
```

---

## Verificación

```bash
python3 tests/run_tests.py --verbose
```

La suite cubre:
- Análisis de imágenes (EXIF) y documentos (DOCX).
- Inspección por magic bytes y entropía.
- Detección de ficheros manipulados (PDF + MZ).
- Edición y guardado de copia (hash original vs final).
- Ciclo de edición completo.

---

## Documentación

La documentación del proyecto está en la carpeta `docs/`:

| Archivo | Contenido |
|---|---|
| `docs/USAGE.md` | Instalación, ejecución y uso del menú. |
| `docs/TESTING.md` | Cómo ejecutar y añadir pruebas automatizadas. |
| `docs/GIT.md` | Flujo de Git y publicación en GitHub. |
| `docs/CHANGELOG.md` | Historial de versiones. |
| `docs/CONTRIBUTING.md` | Cómo aportar código y mantener el proyecto. |
| `docs/SECURITY.md` | Política de seguridad del repositorio. |

---

## Licencia

El proyecto está bajo licencia **MIT** (`LICENSE`). Consulte ese fichero
para los términos de uso. La herramienta se puede usar para investigación
y análisis forense de ficheros, siempre en sistemas autorizados.

---

## Publicar en GitHub

1. Crear el repositorio en GitHub.
2. Añadir el remoto:
   ```bash
   git remote add origin https://github.com/tu-usuario/tu-repositorio.git
   git branch -M main
   git add .
   git commit -m "METAForge: análisis y edición de metadatos"
   git push -u origin main
   ```
3. La `.gitignore` incluida evita subir el entorno virtual, logs y
   archivos generados; los ficheros de `samples/` y `docs/` se suben
   por defecto.

Para más detalle, consulta `docs/GIT.md`.

## Notas de seguridad

- No modifica ni borra archivos ajenos.
- No ejecuta exploit destructivos ni pruebas de denegación de servicio.
- Solo trabaja en archivos propios o en laboratorios autorizados.
