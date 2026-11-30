"""Lectura de metadatos para la edición (coincide con el análisis)."""

from __future__ import annotations

from core import METAForgeError


def load_original(path: str) -> dict:
    """Devuelve los metadatos ya analizados del archivo."""
    try:
        from modules.metadata_analyzer import analyze_file
    except Exception:
        from metadata_analyzer import analyze_file

    try:
        return analyze_file(path)
    except Exception as exc:
        raise METAForgeError(f"No se pudo analizar el archivo {path!r}: {exc}") from exc
