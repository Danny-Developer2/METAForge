"""Cálculo de hashes (sha256, sha1, md5) para archivos grandes.

Los archivos se leen por bloques para no consumir memoria excesiva.
"""

import hashlib

from .exceptions import METAForgeError


class HashError(METAForgeError):
    """Error del módulo de hashing."""


class Hasher:
    """Calcula hashes de archivos o de bytes, por algoritmo solicitado."""

    STREAM_CHUNK = 1024 * 1024  # 1 MiB

    def __init__(self, algorithms: tuple[str, ...] = ("sha256", "sha1", "md5")):
        self.algorithms = list(algorithms)

    def _new(self, algo: str):
        try:
            return hashlib.new(algo)
        except ValueError:
            raise HashError(f"Algoritmo de hash no soportado: {algo!r}") from None

    def file_hash(self, path: str, chunk_size: int = STREAM_CHUNK) -> dict[str, str]:
        """Lector de hashes de un archivo, por bloques."""
        hashes: dict[str, hashlib._Hash] = {}
        with open(path, "rb") as fh:
            while True:
                chunk = fh.read(chunk_size)
                if not chunk:
                    break
                for algo in self.algorithms:
                    if algo not in hashes:
                        hashes[algo] = self._new(algo)
                    hashes[algo].update(chunk)

        return {algo: h.hexdigest() for algo, h in hashes.items()}

    @staticmethod
    def bytes_hash(data: bytes, algorithms: tuple[str, ...] = ("sha256",)) -> dict[str, str]:
        """Hashes de un objeto ``bytes``."""
        return {algo: hashlib.new(algo, data).hexdigest() for algo in algorithms}

    def file_lines(self, path: str):
        """Generador que entrega el contenido de un archivo en bloques."""
        with open(path, "rb") as fh:
            while True:
                chunk = fh.read(self.STREAM_CHUNK)
                if not chunk:
                    break
                yield chunk
