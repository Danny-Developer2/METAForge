"""Núcleo de METAForge. Excepciones personalizadas y re-exponibles."""

class METAForgeError(Exception):
    """Excepción base del proyecto."""


class InvalidPathError(METAForgeError):
    """La ruta no es válida o intenta escapar del directorio permitido."""


class FileTooLargeError(METAForgeError):
    """El archivo supera el tamaño máximo permitido."""


class UnsupportedFormatError(METAForgeError):
    """Formato no soportado por el módulo invocado."""


class ReadOnlySourceError(METAForgeError):
    """Se intentó modificar un archivo que es el original."""


class ConfigError(METAForgeError):
    """Error de carga o guardado de configuración."""


class CryptoError(METAForgeError):
    """Error del módulo de cifrado."""


class DetectionError(METAForgeError):
    """Error del módulo de inspección de contenido sospechoso."""


class ScanError(METAForgeError):
    """Error general de análisis/escaneo."""

__all__ = [
    "METAForgeError",
    "InvalidPathError",
    "FileTooLargeError",
    "UnsupportedFormatError",
    "ReadOnlySourceError",
    "ConfigError",
    "CryptoError",
    "DetectionError",
    "ScanError",
]
