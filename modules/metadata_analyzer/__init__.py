"""Dispatcher de análisis de metadatos.

Rutea un archivo a su módulo correspondiente según su extensión.
"""

import os

from core import exceptions as exc, SUPPORTED_DOC_EXT, SUPPORTED_IMAGE_EXT

_IMAGE_EXTENSIONS = SUPPORTED_IMAGE_EXT

_DOC_EXTENSIONS = SUPPORTED_DOC_EXT


def analyze_file(path: str) -> dict:
    """Devuelve un diccionario resumido del archivo. Lanza ``ScanError`` si
    no se puede analizar."""
    ext = os.path.splitext(path)[1].lower()
    if ext in _IMAGE_EXTENSIONS:
        from .image_analyzer import image_info

        return image_info(path)
    if ext in _DOC_EXTENSIONS:
        from .document_analyzer import document_info

        return document_info(path)

    # Extensión desconocida o inconsistente: inspección por magic bytes.
    from . import binary_analyzer

    return binary_analyzer.analyze(path)
