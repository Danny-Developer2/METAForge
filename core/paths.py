"""Validación segura de rutas (prevención de path traversal)."""

import os

from .exceptions import InvalidPathError, FileTooLargeError

DEFAULT_MAX_SIZE = 256 * 1024 * 1024  # 256 MiB

_DEFAULT_ROOT = os.path.realpath(os.path.expanduser("~/Proyectos/METAForge"))


def _real(path: str | os.PathLike) -> str:
    return os.path.realpath(os.path.abspath(str(path)))


def safe_join(root: str | os.PathLike, user_path: str) -> str:
    """Junta ``root`` con ``user_path`` y garantiza que la ruta resultante
    permanezca dentro de ``root``. Lanza :class:`InvalidPathError` en caso
    contrario."""
    root_real = _real(root)
    candidate = _real(os.path.join(root, user_path))
    try:
        inside = os.path.commonpath([root_real, candidate]) == root_real
    except ValueError:
        inside = False
    if not inside:
        raise InvalidPathError(
            f"Acceso restringido al archivo solicitado: {user_path!r}"
        )
    return candidate


def within(root: str | os.PathLike, path: str | os.PathLike) -> bool:
    """``True`` si ``path`` pertenece al directorio ``root``."""
    try:
        root_real = _real(root)
        cand = _real(path)
        return os.path.commonpath([root_real, cand]) == root_real
    except Exception:
        return False


def size_ok(path: str, max_size: int = DEFAULT_MAX_SIZE) -> bool:
    """``True`` si ``path`` existe y no supera ``max_size`` bytes."""
    try:
        return os.path.getsize(path) <= max_size
    except OSError:
        return False
