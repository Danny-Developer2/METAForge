"""Pruebas unitarias del módulo de análisis de metadatos.

Tipo: ``pytest`` (o ejecutar con ``python3 -m pytest tests`` / el runner
``tests/run_tests.py``).
"""

import sys
import os

# Asegurar que el paquete METAForge esté importable.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.metadata_analyzer import analyze_file  # noqa: E402
from modules.metadata_analyzer.binary_analyzer import analyze as binary_analyze  # noqa: E402


def test_image_exif_extraction():
    """El EXIF de una imagen real se extrae correctamente."""
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "test.jpg")
    info = analyze_file(path)
    assert info["type"] == "image"
    assert info["format"] == "JPEG"
    assert "exif" in info
    assert "Software" in info["exif"] or "Make" in info["exif"]


def test_document_properties_extraction():
    """Las propiedades de un DOCX se extraen correctamente."""
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "test.docx")
    info = analyze_file(path)
    assert info["type"] == "document"
    assert info["extension"] == ".docx"
    props = info["properties"]
    assert props.get("author") == "Carlos Ruiz"
    assert props.get("title") == "Reporte de Q3 2026"


def test_document_edit_properties():
    """El DOCX modificado conserva la extensión y cambia autor."""
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "oikos.docx")
    info = analyze_file(path)
    assert info["type"] == "document"
    assert info["properties"]["author"] == "Carles L."


def test_unknown_file_binary_inspection():
    """Un archivo sin extensión documentada se inspecciona por magic bytes."""
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "sample.pdf")
    info = binary_analyze(path)
    assert info["detected_type"] == "PDF"
    assert info["suspicious"] is False


def test_extension_not_trusted():
    """La extensión no es la fuente única de verdad: un ELF declarado .pdf."""
    path = os.path.join(
        os.path.dirname(__file__), "..", "samples", "elf_pdf.pdf"
    )
    info = binary_analyze(path)
    assert "ELF" in info["detected_type"], "la extensión .pdf no es fiable"
    assert info["declared_extension"] == ".pdf"
