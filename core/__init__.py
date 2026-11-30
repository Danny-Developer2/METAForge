"""Núcleo de METAForge.

Puntos de acceso públicos del módulo ``core``.
"""

from .config import Config
from .constants import DEFAULT_MAX_SIZE, LOG_FILE, SUPPORTED_DOC_EXT, SUPPORTED_HASH_ALGOS, SUPPORTED_IMAGE_EXT
from .exceptions import (
    ConfigError,
    CryptoError,
    DetectionError,
    FileTooLargeError,
    InvalidPathError,
    METAForgeError,
    ReadOnlySourceError,
    ScanError,
    UnsupportedFormatError,
)
from .hasher import Hasher, HashError
from .logging import setup_logger
from .paths import safe_join, within
from .safe_io import SafeIO

__all__ = [
    "Config",
    "ConfigError",
    "CryptoError",
    "DEFAULT_MAX_SIZE",
    "DetectionError",
    "FileTooLargeError",
    "HashError",
    "InvalidPathError",
    "LOG_FILE",
    "METAForgeError",
    "ReadOnlySourceError",
    "SafeIO",
    "ScanError",
    "setup_logger",
    "sha256",
    "within",
    "safe_join",
    "SUPPORTED_DOC_EXT",
    "SUPPORTED_HASH_ALGOS",
    "SUPPORTED_IMAGE_EXT",
    "UnsupportedFormatError",
]
__version__ = "0.1.0"


def sha256_file(path: str) -> str:
    """SHA-256 de un archivo dentro del root configurado."""
    return Hasher(("sha256",)).file_hash(path)["sha256"]
