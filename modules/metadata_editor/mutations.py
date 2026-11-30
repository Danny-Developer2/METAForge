"""Cambios elementales aplicables sin tocar la ruta de almacenamiento."""

from __future__ import annotations

from .context import Change, EditContext


def add_entry(ctx: EditContext, key: str, value: Any) -> None:
    if key in ctx.edited_metadata:
        return
    ctx.edited_metadata[key] = value
    ctx.changes.append(
        Change(key=key, old_value=None, new_value=value, action="add")
    )
    ctx.operations.append(f"añadido: {key}")


def remove_entry(ctx: EditContext, key: str) -> None:
    if key not in ctx.edited_metadata:
        return
    old = ctx.edited_metadata.pop(key)
    ctx.changes.append(Change(key=key, old_value=old, new_value=None, action="delete"))
    ctx.operations.append(f"eliminado: {key}")


def set_entry(ctx: EditContext, key: str, value: Any) -> None:
    old = ctx.edited_metadata.get(key)
    if old == value:
        return
    ctx.edited_metadata[key] = value
    ctx.changes.append(
        Change(key=key, old_value=old, new_value=value, action="set")
    )
    ctx.operations.append(f"actualizado: {key}")
