"""Operaciones de E/S seguras, sustitución de hashes y copia controlada."""

import logging
import os
import shutil

from . import hasher as hasher_mod
from .constants import DEFAULT_MAX_SIZE
from .exceptions import (
    FileTooLargeError,
    InvalidPathError,
    METAForgeError,
    ReadOnlySourceError,
)
from .paths import safe_join, size_ok
from .hasher import Hasher

_DEFAULT_ROOT = os.path.realpath(os.path.expanduser("~/Proyectos/METAForge"))


class SafeIO:
    """Acceso a archivos y directorios siempre dentro de ``project_root``.

    Nunca sobrescribe el archivo original: cualquier operación de
    escritura apunta a una ruta explícita del usuario.
    """

    def __init__(self, project_root: str | None = None, max_size: int = None):
        self.project_root = os.path.realpath(
            os.path.expanduser(str(project_root or _DEFAULT_ROOT))
        )
        self.max_size = max_size or DEFAULT_MAX_SIZE
        self.log = logging.getLogger("METAForge.safe_io")

    def safe_path(self, user_path: str) -> str:
        """Devuelve la ruta absoluta y normalizada dentro de ``root``."""
        return safe_join(self.project_root, user_path)

    def read_bytes(self, user_path: str) -> bytes:
        path = safe_join(self.project_root, user_path)
        if not os.path.isfile(path):
            raise FileNotFoundError(f"No se encontró el archivo: {user_path!r}")
        if not size_ok(path, self.max_size):
            raise FileTooLargeError(
                f"El archivo supera el tamaño máximo ({self.max_size} bytes): {user_path!r}"
            )
        with open(path, "rb") as fh:
            return fh.read()

    def sha256_file(self, user_path: str) -> dict[str, str]:
        """Carga SHA-256 (y los demás algoritmos habilitados) de un archivo."""
        return Hasher().file_hash(self.safe_path(user_path))

    def copy_to_output(self, src: str, dst: str) -> str:
        """Copia ``src`` a ``dst`` dentro del root.

        Lanza :class:`ReadOnlySourceError` si la ruta destino coincide con
        el archivo original, respetando siempre el original.
        """
        src_real = safe_join(self.project_root, src)
        dst = safe_join(self.project_root, dst)
        if not os.path.isfile(src_real):
            raise FileNotFoundError(f"Fuente no encontrada: {src!r}")
        if os.path.abspath(dst) == os.path.abspath(src_real):
            raise ReadOnlySourceError(
                "La ruta destino coincide con el archivo original; no se sobrescribirá."
            )
        shutil.copy2(src_real, dst)
        self.log.info("Copia guardada: %s -> %s", src, dst)
        return dst
