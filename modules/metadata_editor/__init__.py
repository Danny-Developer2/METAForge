"""Módulo de edición de metadatos: edición segura de imágenes y documentos.

Eleva las funcionalidades principales sin exponer la implementación interna.
"""

from .context import Change, EditContext
from .editor import FileEdit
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
from .mutations import add_entry, remove_entry, set_entry
from .reader import load_original
from .workflow import FileEditWorkflow

__all__ = [
    "Change",
    "EditContext",
    "FileEdit",
    "FileEditWorkflow",
    "add_entry",
    "remove_entry",
    "set_entry",
    "load_original",
    "apply_jpg_bytes",
    "apply_png_bytes",
    "apply_docx_bytes",
    "apply_pptx_bytes",
    "apply_xlsx_bytes",
    "apply_pdf_bytes",
    "apply_odt_bytes",
    "apply_txt_bytes",
]

__version__ = "0.2.0"
