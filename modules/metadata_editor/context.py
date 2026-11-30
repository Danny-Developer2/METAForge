"""Trayectoria/cambios de METAForge. Representa un archivo abierto para edición."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Change:
    key: str
    old_value: Any
    new_value: Any
    action: str = "modify"
    action_desc: str = "modificado"


@dataclass
class EditContext:
    """Estado de una operación de edición en curso."""

    original_path: str
    original_sha256: str
    edited_metadata: dict
    changes: list[Change] = field(default_factory=list)
    operations: list[str] = field(default_factory=list)

    def record(self, change: Change) -> None:
        self.changes.append(change)
