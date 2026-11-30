"""Pruebas de edición de metadatos (DOCX y JPEG), hash original vs final."""

import sys
import os
import hashlib

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.metadata_editor import FileEditWorkflow  # noqa: E402


def _sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def test_docx_add_property_and_hash():
    src = os.path.join(os.path.dirname(__file__), "..", "samples", "test.docx")
    wf = FileEditWorkflow(src)
    before = _sha256(src)

    # Añadir comentario
    wf.add("comments", "Generado por METAForge tests")
    wf.add("subject", "QA")
    after = wf.preview()
    assert after["changes"]

    out = os.path.join(os.path.dirname(__file__), "..", "samples", "test.docx.mod")
    if os.path.exists(out):
        os.remove(out)
    result = wf.save(out)

    assert result["modified_sha256"] != before
    assert os.path.exists(out)
    import docx
    doc = docx.Document(out)
    assert doc.core_properties.comments == "Generado por METAForge tests"


def test_docx_set_property():
    src = os.path.join(os.path.dirname(__file__), "..", "samples", "oikos.docx")
    wf = FileEditWorkflow(src)
    before = _sha256(src)

    wf.add("title", "Título QA modificado")
    assert wf.context.edited_metadata["title"] == "Título QA modificado"

    out = os.path.join(os.path.dirname(__file__), "..", "samples", "oikos.qa.docx")
    result = wf.save(out)
    assert result["modified_sha256"] != before
    assert os.path.exists(out)
