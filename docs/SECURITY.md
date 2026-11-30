# Seguridad del repositorio

METAForge es una herramienta de análisis y edición de metadatos. Por su
naturaleza, puede manipular ficheros con metadatos de sistemas reales, por
lo que se deben seguir estas normas al usar o publicar el proyecto.

## Uso seguro

- Siempre trabaja con **copias de seguridad** o ficheros de tu propiedad.
- El editor **nunca sobrescribe** el archivo original: guarda siempre una
  copia distinta.
- No ejecutes pruebas de denegación de servicio, modificación de datos de
  terceros ni construcciones destructivas.
- No introduzcas credenciales, tokens o secrets en el código, en
  `samples/` ni en los informes.

## Vulnerabilidades y respaldo

Si encuentras un problema de seguridad en el comportamiento del propio
repositorio o de la herramienta:

1. No lo publiques en un foro público.
2. Abre un informe en el repositorio (issue) o escríbleme directamente.
3. Incluye el paso a reproducir, el entorno affectado y la impacto
   estimado.

## Alcance

Este repositorio contiene software de propósito de seguridad (análisis e
inspección forense). Se debe usar exclusivamente en laboratorios propios
o en sistemas expresamente autorizados.
