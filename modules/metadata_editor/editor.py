"""Mapeador de ediciones: recibe un EditContext y produce bytes modificados + SHA256.

El objetivo es mantener el archivo original íntegro y guardar solo la
información de metadatos cambiada.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from core import METAForgeError, sha256_file

from .context import Change, EditContext
from .handlers import (
    apply_docx_bytes,
    apply_jpg_bytes,
    apply_odt_bytes,
    apply_pdf_bytes,
    apply_png_bytes,
    apply_pptx_bytes,
    apply_txt_bytes,
    apply_xlsx_bytes,
)

# Extensión -> funcion que transforma bytes originales -> bytes modificados.
HANDLER_BY_EXT = {
    ".jpg": apply_jpg_bytes,
    ".jpeg": apply_jpg_bytes,
    ".png": apply_png_bytes,
    ".docx": apply_docx_bytes,
    ".pptx": apply_pptx_bytes,
    ".xlsx": apply_xlsx_bytes,
    ".pdf": apply_pdf_bytes,
    ".odt": apply_odt_bytes,
    ".txt": apply_txt_bytes,
}

# Formatos donde los metadatos no se modifican directamente se pasan intactos.
HANDLER_PASSTHROUGH = frozenset(
    {".tif", ".tiff", ".gif", ".bmp", ".webp"}
)


class FileEdit:
    """Aplica una edición a un archivo y produce la copia resultante.

    Nunca sobrescribe el archivo original por defecto; la salida se guarda
    siempre en una ruta explícita indicada por el usuario.
    """

    def __init__(self, original_path: str, metadata: dict | None = None):
        self.original_path = str(Path(original_path).resolve())
        self.original_sha256 = sha256_file(self.original_path)
        self.edited_metadata = dict(metadata or {})
        self.changes: list[Change] = []
        self.operations: list[str] = []

    def apply(self) -> dict:
        """Aplica la edición sobre los bytes y devuelve la copia modificada."""
        ext = Path(self.original_path).suffix.lower()
        handler = HANDLER_BY_EXT.get(ext)
        if handler is None:
            raise METAForgeError(
                f"No hay escritor de metadatos para la extensión {ext}"
            )
        with open(self.original_path, "rb") as fh:
            raw = fh.read()
        modified = handler(raw, self.edited_metadata)
        self.operations.append(f"editado: {ext}")
        return {
            "format": ext,
            "original_sha256": self.original_sha256,
            "modified_sha256": None,
            "bytes": modified,
            "modified_at": datetime.now(timezone.utc).isoformat(),
        }

    def save(self, dst: str) -> dict:
        """Guarda la copia modificada en ``dst`` y devuelve el resumen."""
        result = self.apply()
        out = Path(dst)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(result.pop("bytes"))
        result["modified_sha256"] = sha256_file(str(out))
        result["saved_path"] = str(out)
        result["modified_at"] = datetime.now(timezone.utc).isoformat()
        self.operations.append(f"guardado: {out}")
        return result
