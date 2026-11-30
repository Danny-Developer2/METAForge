"""Workflow de edición: carga -> edición -> vista previa -> guardado -> reporte.

Este módulo representa el único flujo de trabajo público del módulo de
edición. Se encarga de coordinar un :class:`EditContext` y de entregar los
resultados finales (copia modificada, SHA256 y reporte de operaciones).
"""

from __future__ import annotations

from pathlib import Path

from core import METAForgeError, sha256_file

from .context import EditContext, Change
from .editor import FileEdit
from .reader import load_original


class FileEditWorkflow:
    """Orquesta el ciclo completo de edición de un archivo."""

    def __init__(self, original_path: str, metadata: dict | None = None):
        self.original_path = str(Path(original_path).resolve())
        self.original = load_original(self.original_path)
        self.context = EditContext(
            original_path=self.original_path,
            original_sha256=sha256_file(self.original_path),
            edited_metadata={},
            changes=[],
            operations=[],
        )
        self.metadata = dict(metadata or {})
        self._sync_metadata()

    # ------------------------------------------------------------------
    def _sync_metadata(self) -> None:
        """Sincroniza el diccionario de edición con la superficie de edición."""
        props = self.metadata.get("properties", {})
        for key, value in props.items():
            self.context.edited_metadata[str(key)] = value

    # ------------------------------------------------------------------
    def add(self, key: str, value) -> None:
        """Añade/sobreescribe una propiedad."""
        from .mutations import add_entry

        add_entry(self.context, key, value)

    def set_val(self, key: str, value) -> None:
        """Actualiza un valor existente."""
        from .mutations import set_entry

        set_entry(self.context, key, value)

    def remove(self, key: str) -> None:
        """Elimina una propiedad."""
        from .mutations import remove_entry

        remove_entry(self.context, key)

    def preview(self) -> dict:
        """Devuelve una vista previa del estado de la edición."""
        return {
            "original_path": self.context.original_path,
            "original_sha256": self.context.original_sha256,
            "operations": list(self.context.operations),
            "changes": [c.__dict__ for c in self.context.changes],
            "edited_metadata": dict(self.context.edited_metadata),
        }

    # ------------------------------------------------------------------
    def save(self, dst: str) -> dict:
        """Aplica y guarda la copia modificada en ``dst``."""
        if not self.context.edited_metadata and not self.context.operations:
            raise METAForgeError("No hay cambios que aplicar.")
        editor = FileEdit(self.original_path, self.context.edited_metadata)
        return editor.save(dst)

    # ------------------------------------------------------------------
    def report(self, dst: str) -> dict:
        """Guarda el reporte de modificaciones en ``dst`` y lo devuelve."""
        summary = self.save(dst)
        summary.update(
            {
                "operations": self.context.operations,
                "changes": [c.__dict__ for c in self.context.changes],
                "source": self.original_path,
            }
        )
        return summary
