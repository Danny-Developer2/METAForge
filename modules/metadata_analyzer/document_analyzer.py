"""Análisis de metadatos de documentos.

Soporte: PDF (pikepdf), DOCX (python-docx), XLSX (openpyxl), PPTX
(python-pptx), TXT (conteo de líneas/codificación) y ODT (odfpy).

Solo lectura: devuelve las propiedades detectadas sin modificar el
archivo.
"""

import os
from pathlib import Path

from core import exceptions as exc

_DOC_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".odt"}


def _pdf_properties(path: str) -> dict:
    """Extrae las propiedades básicas de un PDF (pikepdf, si está)."""
    props = {"producer": None, "creator": None, "title": None, "author": None,
             "subject": None, "meta": {}}
    try:
        import pikepdf
    except Exception:  # pragma: no cover - si no está instalado
        return props
    try:
        with pikepdf.open(path) as pdf:
            if "/Info" in pdf:
                info = pdf["/Info"]
                props["title"] = info.get("/Title")
                props["author"] = info.get("/Author")
                props["subject"] = info.get("/Subject")
                props["creator"] = info.get("/Creator")
                props["producer"] = info.get("/Producer")
            props["meta"] = dict(pdf.metadata)
    except Exception:
        pass
    return props


def _docx_properties(path: str) -> dict:
    try:
        import docx as _docx
    except Exception:
        return {}
    try:
        document = _docx.Document(path)
        core = document.core_properties
        return {
            "author": core.author,
            "created": core.created,
            "modified": core.modified,
            "title": core.title,
            "subject": core.subject,
            "comments": getattr(core, "comments", None),
            "application": getattr(core, "application", None),
            "last_modified_by": core.last_modified_by,
        }
    except Exception:
        return {}


def _xlsx_properties(path: str) -> dict:
    try:
        import openpyxl
    except Exception:
        return {}
    try:
        wb = openpyxl.load_workbook(path, read_only=True)
        props = {}
        for name in ("title", "creator", "description", "subject", "keywords"):
            if hasattr(wb, "_properties") and getattr(wb, "_properties", None) is not None:
                p = getattr(wb._properties, name, None)
                if p is not None:
                    props[name] = str(p)
        wb.close()
        return props
    except Exception:
        return {}


def _pptx_properties(path: str) -> dict:
    try:
        from pptx import Presentation
    except Exception:
        return {}
    try:
        prs = Presentation(path)
        return {"slides": len(prs.slides)}
    except Exception:
        return {}


def _txt_info(path: str) -> dict:
    info = {"type": "text", "lines": 0, "words": 0, "bytes": 0,
            "encoding": None, "first_lines": []}
    try:
        with open(path, "rb") as fh:
            raw = fh.read(65536)
            info["bytes"] = len(raw)
        try:
            text = raw.decode("utf-8")
            info["encoding"] = "utf-8"
        except UnicodeDecodeError:
            info["encoding"] = "binary/ascii-latin1"
        text = raw.decode("utf-8", errors="replace")
        info["lines"] = text.count("\n")
        info["words"] = len(text.split())
        info["first_lines"] = [l for l in text.splitlines()[:3] if l.strip()]
    except Exception as exc:
        raise exc.ScanError(f"No se pudo leer TXT {path!r}: {exc}")
    return info


def _odt_properties(path: str) -> dict:
    props = {"creator": None, "title": None, "subject": None, "description": None, "keywords": None, "language": None}
    try:
        import odf.opendocument as od
    except Exception:
        return props
    try:
        doc = od.OpenDocument(path)
        meta = getattr(doc, "meta", None)
        if meta is not None:
            props["creator"] = meta.get("creator")
            props["title"] = meta.get("title")
            props["subject"] = meta.get("subject")
            props["description"] = meta.get("description")
            props["keywords"] = meta.get("keywords")
            props["language"] = meta.get("language")
        return props
    except Exception:
        return {}


def document_info(path: str) -> dict:
    """Devuelve la información de un documento."""
    ext = os.path.splitext(path)[1].lower()
    info = {"type": "document", "path": os.path.abspath(path),
            "extension": ext, "properties": {}}

    if ext in {".pdf"}:
        info["properties"] = _pdf_properties(path)
    elif ext in {".docx"}:
        info["properties"] = _docx_properties(path)
    elif ext in {".xlsx"}:
        info["properties"] = _xlsx_properties(path)
    elif ext in {".pptx"}:
        info["properties"] = {"slides": _pptx_properties(path).get("slides")}
    elif ext == ".txt":
        info["properties"] = _txt_info(path)
    elif ext in {".odt"}:
        info["properties"] = _odt_properties(path)
    return info
