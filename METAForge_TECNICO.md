# Especificación Técnica · METAForge

**Proyecto:** METAForge — Metadata Analysis & Forensic Engineering Toolkit
**Sistema objetivo:** Kali GNU/Linux
**Entregable de FASE 2 (diseño + propuesta)**
**Versión del documento:** 1.0 · 2026-11-30

> Disclaimer: este documento es la propuesta de diseño. No modifica ningún
> archivo de proyecto ni instala dependencias hasta que el CO (propietario)
> autorice la implementación.

---

## 1. Resumen ejecutivo

METAForge es una herramienta de análisis, visualización, edición,
inspección, detección de contenido sospechoso y simulación segura de
metadatos de imágenes y archivos. Opera **localmente y sin servicios
externos**. Su núcleo es Python 3.14, con módulos bien definidos, pruebas
automatizadas y una interfaz de terminal profesional (Rich).

El objetivo no es un script improvisado, sino un producto con arquitectura
modular, calidad y documentación completa.

---

## 2. Alcance

### Incluye
- Análisis de imágenes (JPG, PNG, TIFF, WEBP, GIF, BMP, HEIC si hay
  soporte).
- Análisis de documentos (PDF, DOCX, XLSX, PPTX, TXT, ODT).
- Inspección de otros archivos por magic bytes, hashes, entropía,
  estructura y firmas.
- Edición de metadatos (ver, modificar, añadir, eliminar, comparar,
  reportar, respaldo).
- Inspección de contenido sospechoso y simulación de laboratorio.
- Cifrado/descifrado independiente (algoritmos modernos, sin perder el
  original).
- Interfaz de menú en terminal con colores, panel de estado, barras de
  progreso, confirmaciones, ayuda, registro de actividad.

### No incluye
- Servicios remotos, envío de muestras a terceros, ejecución de
  archivos inspeccionados, reverse shell, payloads o código que se
  ejecute al abrir un archivo.
- Modificación de archivos originales: siempre se guarda una copia
  distinta.

---

## 3. Diagnóstico del entorno (FASE 1 — recolectado)

- Sistema: Kali GNU/Linux Rolling (kernel 7.1.5+kali-amd64).
- Python: 3.14.10 · pip 26.3 · módulo venv: OK.
- Docker: service operative (docker 28.5.2, engine OK, 2 contenedores
  detenidos previos, 0 volúmenes).
- Trabajo raíz del proyecto: `~/Proyectos/METAForge`.

### Paquetes Python ya instalados
| Paquete | Estado | Nota |
|---|---|---|
| Pillow (PIL) | OK 12.3.0 | Imágenes nativas |
| cryptography | OK 49.0.0 | Cifrado |
| Rich | OK | Interfaz enriquecida |
| click | OK 8.3.3 | CLI alternativa |

### Paquetes **faltantes** (necesitarán `pip install` en venv)
| Paquete | Uso | Recomendado |
|---|---|---|
| pikepdf | PDF | sí (metadatos PDF) |
| python-docx | DOCX | sí |
| openpyxl | XLSX | sí |
| python-pptx | PPTX | sí |
| odfpy | ODT | sí |
| python-magic | detección `file` | opcional (fallback: `file` + manual) |
| piexif | edición EXIF | opcional (Pillow puede bastar) |
| pillow-heif | HEIC | opcional (soporte HEIC) |
| typer | CLI | no necesario (se usa Rich + argparse) |

### Herramientas del sistema ya presentes
- `file`, `strings`, `od`, `sha256sum`, `openssl`, `tar`, `unzip`,
  `ffprobe` (ffmpeg 9.0.1, sin interfaz gráfica de ImageMagick).

### Herramientas **faltantes** en el sistema (alternativas definidas)
- `exiftool`, `identify`, `xxd`, `pdfinfo`, `pdftotext`, `7z`, `bsdtar`
  → se sustituyen por lógica propia o por herramientas del repertorio
  analizado.

---

## 4. Arquitectura

### Principios
- Una aplicación, varios módulos con responsabilidad única.
- Capas claras: `core` (núcleo seguro) → `modules` → `interface` (UI).
- Validación de rutas, límites de tamaño, registro estructurado,
  manejo de excepciones controladas.
- Código con anotaciones de tipo, docstrings y logging estructurado.

### Capa `core`
- `paths.py`: validación segura de rutas (prevención de path traversal),
  realpath, límite de tamaño, permisos.
- `hasher.py`: SHA-256 (y sha1/md5 si aplica) para ficheros y bloques.
- `safe_io.py`: leer/copiar/escribir sin sobrescribir el original; safelog.
- `config.py`: carga de parámetros del usuario (paths, máximos).
- `exceptions.py`: excepciones específicas y handler central.

### Capa `modules`
- `metadata_analyzer/`: `analyzer.py` (diagnóstico), `image_analyzer.py`,
  `document_analyzer.py`, `file_inspector.py`.
- `metadata_editor/`: `editor.py` (v, modificar, añadir, eliminar,
  comparar, guardar, reporte de cambios).
- `file_inspector/`: `magic.py` (bytes mágicos), `structure.py`.
- `hex_analyzer/`: `hexdumper.py` (puro Python, sin shell).
- `hash_analyzer/`: `hasher.py` (sha256/sha1/md5, compare).
- `steganography_detector/`: `detector.py` (append, entropía, strings,
  riesgos).
- `encryption/`: `cipher.py` (Fernet, derivación segura, integridad).
- `lab_simulator/`: `lab.py` (marcadores inertes, detección, simulación).

### Capa `interface`
- Menú principal enriquecido (Rich) con 15 opciones.
- Panel de estado, barras de progreso, confirmaciones, ayuda contextual,
  registro de actividad.

### Repositorio (raíz del proyecto)
```
METAForge/
├── main.py
├── requirements.txt
├── README.md
├── config/
├── core/
├── modules/
│   ├── metadata_analyzer/
│   ├── metadata_editor/
│   ├── file_inspector/
│   ├── hex_analyzer/
│   ├── hash_analyzer/
│   ├── steganography_detector/
│   ├── encryption/
│   └── lab_simulator/
├── interface/
├── reports/
├── logs/
├── samples/
├── tests/
└── docs/
```

---

## 5. Especificación del menú (definitivo)

```
METAForge
Metadata Analysis & Forensic Engineering Toolkit

[1] Analizar archivo
[2] Analizar directorio
[3] Visualizar metadatos
[4] Editar metadatos
[5] Eliminar metadatos
[6] Comparar archivos
[7] Inspeccionar contenido sospechoso
[8] Analizador hexadecimal
[9] Análisis de hashes
[10] Análisis de esteganografía
[11] Cifrar archivo
[12] Descifrar archivo
[13] Laboratorio de simulación
[14] Generar informe forense
[15] Configuración
[0] Salir
```

Módulos por opción (uno por cada opción). La interfaz incluye colores,
panel de estado, barras de progreso, manejo de errores, confirmaciones,
ayuda contextual y registro de actividad.

---

## 6. Dependencias

Dependencias a instalar dentro del **entorno virtual proyecto**
(`METAForge/.venv`):

```
Pillow
cryptography
rich
click      (opcional, ya disponible)
pikepdf
python-docx
openpyxl
python-pptx
odfpy
pillow-heif   (solo si está disponible en el repositorio; si no, HEIC
               se señala como "sin soporte")
python-magic  (opcional; fallback: tabla propia + `file`)
piexif        (opcional, para edición EXIF avanzada)
```

Si faltan, se instala con `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
Sin garantía de red, alguna dependencia se omite y el módulo informa el
fallo (base de datos del módulo "sin soporte"), nunca se bloquea el
programa.

---

## 7. Especificación de módulos

### metadata_analyzer (imágenes)
Sobre JPG/PNG/TIFF/WEBP/GIF/BMP: EXIF, IPTC, XMP (según soporte), GPS,
fecha/hora, fabricante/modelo, software, resolución, orientación,
perfil de color, comentarios, miniaturas incrustadas.
- Imágenes: `Pillow` (getexif/info). HEIC: `pillow-heif` si está.
- Salida: diccionario estructurado de campos detectados.

### metadata_analyzer (documentos)
- PDF: `/Title`, `/Author`, `/Subject`, `/Creator`, `/Producer`,
  `/CreationDate`, `/ModDate` (pikepdf; fallback propio sin depender de
  pypdf).
- DOCX: comentarios, propiedades (core properties) vía python-docx.
- XLSX: propiedades vía openpyxl.
- PPTX: propiedades vía python-pptx.
- TXT: codificación, líneas, estadísticas de texto.
- ODT: metadatos vía odfpy.

### metadata_editor
- Visualizar anterior.
- Modificar valores. Añadir propiedades.
- Eliminar metadatos (seleccionado / todo compatible).
- Guardar solo en **nueva ruta** (nunca sobrescribir original).
- Generar reporte de cambios con SHA-256 original, SHA-256 final,
  fecha, operaciones.
- Vista previa obligatoria antes del guardado.

### file_inspector
- Composición de magic bytes + tabla propia de firmas conocidas.
- Tamaño, hashes, entropía, estructura.
- No se confía únicamente en la extensión.

### hex_analyzer
- Hex dump puro Python (sin subir a `xxd`/shell), con aspa ASCII.
- Soporta bloques (16/32/64 bytes) e indicación de tipo.

### hash_analyzer
- sha256/sha1/md5, país de archivo, comparación de hashes, exportación
  CSV.

### steganography_detector
- Datos anexados después del EOCD/fin lógico.
- Magic bytes.
- Inconsistencia de extensión.
- Estructuras binarias.
- Archivos incrustados.
- Indicadores de esteganografía (LSB, etc.).
- Búsqueda de cadenas sospechosas.
- Scripts incrustados.
- Patrones asociados con malware (reglas heurísticas, no firmas
  cerradas).
- Entropía por bloques.
- Clasificación explícita: `evidence confirmed / suspicious indicator /
  possible false positive / conclusive`.

### encryption
- Cifrar y descifrar.
- Verificar integridad.
- Algoritmo: Fernet (AES-128-CBC + HMAC-SHA256, autenticado) de
  `cryptography`.
- Derivar clave de contraseña con pbkdf2_hmac + sal (SHA-256).
- No guardar la contraseña en disco/registro.
- Advertir sobre pérdida de clave.
- Nunca destruir el original (copia cifrada siempre nueva).

### lab_simulator
- Creación de archivos de prueba con marcadores inertes.
- Comparación original/manipulado.
- Detección de marcadores.
- Simulación de indicadores de compromiso (log de eventos ficticios).
- Simulación de callback (modelo local, sin ejecución de comandos,
  sin acceso al SO, sin persistencia).
- Muestra cómo un sistema de detección identificaría los indicadores.
- Restricción: sin reverse shell, sin backdoor, sin payloads, sin código
  que se ejecute al abrir un archivo.

---

## 8. Plan de implementación (FASE 3–10)

| Etapa | Acción |
|---|---|
| FASE 3 | Definir interfaz y experiencia de usuario: prototipo UI con Rich. |
| FASE 4 | Crear la estructura del proyecto y el núcleo (`core`, paths, hasher, safe_io, config). |
| FASE 5 | Módulo de análisis de metadatos. |
| FASE 6 | Módulo de edición de metadatos. |
| FASE 7 | Módulo de inspección/detección. |
| FASE 8 | Módulo de cifrado y simulador de laboratorio. |
| FASE 9 | Pruebas unitarias, de integración y de seguridad. |
| FASE 10 | Documentación y entrega final. |

---

## 9. Pruebas de aceptación

- La interfaz muestra el menú y todas las opciones responden.
- El análisis de una imagen de prueba muestra EXIF/GPS/resolución.
- El análisis de un PDF muestra autor/propiedades.
- Editar metadatos guarda una copia, agrega un campo, elimina otro,
  genera el reporte de cambios.
- El archivo original no se modifica (SHA-256 confirmado antes/después).
- El inspección de un fichero con datos añadidos detecta la cola
  (clasificación adecuada).
- El cifrado tiene un round-trip, integridad y original indemne.
- El simulador detecta su propio marcador sin ejecutar.
- `pytest` pasa en `tests/`.
- Cada módulo tiene docstrings, logging estructurado y excepciones
  controladas.

---

## 10. Seguridad y protección de datos

- El trabajo es en el directorio del proyecto.
- Nunca se modifica el original.
- No se ejecuta lo inspeccionado.
- Validación de rutas (prevención de path traversal).
- Límite de tamaño de archivos. Control de archivos comprimidos
  (bomba de descompresión).
- Sin consumo excesivo de memoria.
- Sin servicios de red. Sin envío a terceros.
- Sin credenciales en logs.
- Permisos mínimos. Registro de operaciones.

---

## 11. Riesgos y dependencias

| Riesgo | Viabilidad | Mitigación |
|---|---|---|
| HEIC requiere `pillow-heif`/libheif | Posible seguro en Kali | Si no está, el módulo informa "sin soporte" |
| Cálculo de píxeles EXIF/IPTC/XMP | Pillow cubre EXIF/reporte básico | Opcional use piexif |
| PDF sin pikepdf | Fallback de parseo propio de objetos | Se indica claramente |
| python-magic no instalado | Se usa tabla propia + `file` | Se garantiza el fallback |
| Librerias no descargables sin red | Código que informe el error | Se garantiza |
| Debug de grandes ficheros | Límite de tamaño configurable | Se controla la memoria |

---

## 12. Criterios de calidad y entregables

- Código modular, anotado, con docstrings, logging estructurado,
  excepciones controladas, validación de entradas.
- Pruebas automatizadas (pytest) en `tests/`.
- Compatible con Kali Linux 3.14.10.
- Documentación completa (README, docs, reportes).
- Dependencias necesarias, sin descargar sin verificar.
- Sin resultados inventados.
- Cada módulo revisado por QA antes de entregarse.

---

## 13. Entregables

- Código fuente organizado.
- `requirements.txt` y guía de instalación en venv.
- README, docs y reportes.
- Test suite.
- Manual de operación e instalación.
- Batería de pruebas completada.
- Informe ejecutivo final.
