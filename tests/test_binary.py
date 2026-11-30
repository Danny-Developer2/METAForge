"""Pruebas de inspección binaria (magic bytes, entropía, contenido sospechoso)."""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.metadata_analyzer.binary_analyzer import (
    analyze,
    entropy,
    magic_bytes,
)  # noqa: E402


def test_magic_pdf():
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "sample.pdf")
    info = magic_bytes(path)
    assert info["detected_type"] == "PDF"
    assert info["extension_consistent"] is True
    assert info["size"] > 0


def test_magic_elf():
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "sample_elf")
    info = magic_bytes(path)
    assert "ELF" in info["detected_type"]
    assert info["declared_extension"] == ""


def test_magic_pe():
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "sample_mz")
    info = magic_bytes(path)
    assert info["detected_type"] == "PE / EXE / DLL (Windows)"


def test_tampered_pdf_is_suspicious():
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "sample_tampered.pdf")
    info = analyze(path)
    assert info["suspicious"] is True
    rules = [i["rule"] for i in info["imprints"]]
    assert any("ejecutable/objeto" in r for r in rules)


def test_entropy_scale():
    low = entropy(b"The quick brown fox jumps over the lazy dog " * 20)
    high = entropy(bytes(range(256)))  # los 256 bytes posibles -> entropía máxima
    assert low < high


def test_entropy_zero_on_empty():
    assert entropy(b"") == 0.0
