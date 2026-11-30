# Guía de Git y GitHub

Este proyecto se publica con Git. A continuación se explica el flujo para
subir el código a GitHub de forma limpia y profesional.

## Prerrequisitos

1. Tener Git instalado.
2. Crear una cuenta en GitHub.
3. Tener el proyecto en un repositorio local (o clonarlo).

## 1. Inicializar el repositorio (si aún no existe)

```bash
cd METAForge
git init
git branch -M main
```

## 2. Ignorar archivos innecesarios

El archivo `.gitignore` ya incluye:

- Entorno virtual (`.venv/`, `venv/`).
- Archivos generados por las pruebas (`*.pyc`, `__pycache__`, `.pytest_cache`,
  `.coverage`).
- Logs y distribuciones.
- Ficheros intermedios de la herramienta (`*.mod`, `*.qa.docx`, etc.).

No se ignoran `samples/` ni `docs/`, así que puedes subirlos si quieres.

## 3. Configurar el remoto

```bash
git remote add origin https://github.com/tu-usuario/tu-repositorio.git
```

## 4. Primer commit

```bash
git add README.md ARCHITECTURE.md requirements.txt .gitignore
git add main.py interface/ core/ modules/ tests/ docs/
git commit -m "Initial commit: análisis y edición de metadatos METAForge"
git push -u origin main
```

## 5. Flujo habitual

```bash
# 1. Actualizar
git pull origin main

# 2. Crear rama de funcionalidad
git checkout -b feature/nombre-de-la-funcionalidad

# 3. Trabajar, añadir y confirmar
git add <archivos>
git commit -m "Descripción clara del cambio"

# 4. Subir la rama
git push -u origin feature/nombre-de-la-funcionalidad

# 5. Abrir Pull Request en GitHub
```

## 6. Mantener el repositorio actualizado

```bash
git checkout main
git pull origin main
```

## Nota sobre `samples/`

Este directorio contiene material de prueba. Puedes subirlo si son
ficheros seguros (imágenes, PDF, DOCX de ejemplo); si algún fichero de
`samples/` contiene datos privados, ajena propiedad o credenciales,
échalo al directorio `.gitignore` o eliminarlo antes de subir.
