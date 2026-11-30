"""Pruebas de integración del flujo completo de edición."""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.metadata_analyzer import analyze_file  # noqa: E402
from modules.metadata_editor import FileEditWorkflow  # noqa: E402


def test_full_edit_cycle_document():
    src = os.path.join(os.path.dirname(__file__), "..", "samples", "oikos.docx")
    info = analyze_file(src)
    assert info["type"] == "document"

    original_sha = None
    wf = FileEditWorkflow(src)
    assert wf.context.original_sha256
    original_sha = wf.context.original_sha256

    wf.add("title", "Reporte final - QA")
    wf.add("subject", "Audit")
    wf.set_val("author", "Analista QA")

    preview = wf.preview()
    assert preview["edited_metadata"]["title"] == "Reporte final - QA"

    out = os.path.join(os.path.dirname(__file__), "..", "samples", "oikos.qa.out.docx")
    result = wf.save(out)

    assert result["modified_sha256"] != original_sha
    assert os.path.exists(out)
    assert result["format"] == ".docx"

    # Volver a leer la copia para corroborar persisted.
    from modules.metadata_editor import load_original  # noqa: F401
    reloaded = load_original(out)
    assert reloaded["properties"]["title"] == "Reporte final - QA"


def test_file_editor_without_changes_raises():
    from modules.metadata_editor import FileEdit
    from core import METAForgeError

    wf = FileEditWorkflow(
        os.path.join(os.path.dirname(__file__), "..", "samples", "sample.pdf")
    )
    try:
        wf.save("/tmp/no-op.docx")
        raise AssertionError("No se lanzó excepción con cambios vacíos")
    except METAForgeError:
        pass
