"""Escritura de metadatos por formato.

Cada escritor recibe los bytes originales y el diccionario de metadatos
editado, y devuelve / escribe los bytes modificados. El objetivo es mantener
el archivo original íntegro y solo alterar la información de metadatos.
"""

from __future__ import annotations

import io
import os
import shutil

from PIL import Image

try:  # piexif es opcional
    import piexif
except Exception:  # pragma: no cover - si no está, el jpg usa Pillow
    piexif = None

try:  # python-docx
    import docx
except Exception:
    docx = None

try:  # openpyxl
    import openpyxl
except Exception:
    openpyxl = None

try:  # python-pptx
    from pptx import Presentation
except Exception:
    Presentation = None

try:  # pikepdf
    import pikepdf
except Exception:
    pikepdf = None

try:  # odfpy
    import odf.opendocument as od
    import odf.text as ot
except Exception:
    od, ot = None, None

from core.constants import SUPPORTED_IMAGE_EXT

JPG_EXT = (".jpg", ".jpeg")


def _name_to_id_reverse():
    from PIL.ExifTags import TAGS as _EXIF_TAGS
    return {v: k for k, v in _EXIF_TAGS.items()}


_EXIF_NAME_TO_ID = _name_to_id_reverse()


def _apply_exif_to_jpg(src: str, dst: str, metadata: dict) -> None:
    """Reescribe EXIF, Software y Comment de un JPG mediante piexif + Pillow."""
    import piexif as _px

    with open(src, "rb") as fh:
        raw = fh.read()
    with Image.open(io.BytesIO(raw)) as img:
        exif_bytes = _px.load(raw)
        for name, value in metadata.get("exif", {}).items():
            tag_id = _EXIF_NAME_TO_ID.get(name)
            if tag_id is None:
                continue
            if 0x8769 < tag_id < 0x8825:
                exif_bytes.setdefault("Exif", {})[tag_id] = value
            elif tag_id >= 0x8825:
                exif_bytes.setdefault("GPS", {})[tag_id] = value
            else:
                exif_bytes.setdefault("0th", {}).setdefault(tag_id, value)
        # Software / Comment (0x0131 / 0x0132)
        info = metadata.get("info", {})
        if info.get("software"):
            exif_bytes.setdefault("0th", {})[0x0131] = bytes(str(info["software"]), "utf-8")
        if info.get("comment"):
            exif_bytes.setdefault("0th", {})[0x0132] = bytes(str(info["comment"]), "utf-8")
        new_exif = _px.dump(exif_bytes)
        img.save(dst, exif=new_exif, format="JPEG", quality=95)


# ---------------------------------------------------------------------------
# Handlers de bytes (edición, no sobreescribe el original por defecto).
# ---------------------------------------------------------------------------
from PIL import PngImagePlugin
from core import METAForgeError


def apply_jpg_bytes(raw: bytes, metadata: dict) -> bytes:
    """JPG: reescribe EXIF, Software y Comment sobre bytes (sin fichero intermedio)."""
    if piexif is None:
        raise METAForgeError("piexif no está instalado; no se puede editar JPG.")
    exif_bytes = _px.load(raw)
    for name, value in metadata.get("exif", {}).items():
        tag_id = _EXIF_NAME_TO_ID.get(name)
        if tag_id is None:
            continue
        if 0x8769 < tag_id < 0x8825:
            exif_bytes.setdefault("Exif", {})[tag_id] = value
        elif tag_id >= 0x8825:
            exif_bytes.setdefault("GPS", {})[tag_id] = value
        else:
            exif_bytes.setdefault("0th", {}).setdefault(tag_id, value)
    info = metadata.get("info", {})
    if info.get("software"):
        exif_bytes.setdefault("0th", {})[0x0131] = bytes(str(info["software"]), "utf-8")
    if info.get("comment"):
        exif_bytes.setdefault("0th", {})[0x0132] = bytes(str(info["comment"]), "utf-8")
    new_exif = _px.dump(exif_bytes)
    img = Image.open(io.BytesIO(raw))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=new_exif, quality=95)
    return buf.getvalue()


def apply_png_bytes(raw: bytes, metadata: dict) -> bytes:
    """PNG: añade/cambia chunk tEXt (comment) sobre bytes."""
    img = Image.open(io.BytesIO(raw))
    png = PngImagePlugin.PngInfo()
    if metadata.get("comment"):
        png.add_text("Comment", str(metadata["comment"]))
    buf = io.BytesIO()
    img.save(buf, format="PNG", pnginfo=png)
    return buf.getvalue()


def apply_docx_bytes(raw: bytes, metadata: dict) -> bytes:
    """DOCX: reescribe core properties (author/title/comments/subject)."""
    if docx is None:
        raise METAForgeError("python-docx no instalado; no se puede editar DOCX.")
    document = docx.Document(io.BytesIO(raw))
    core = document.core_properties
    core.author = metadata.get("author", core.author)
    core.title = metadata.get("title", core.title)
    core.subject = metadata.get("subject", core.subject)
    core.comments = metadata.get("comments", core.comments)
    core.last_modified_by = metadata.get("last_modified_by", core.last_modified_by)
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def apply_pptx_bytes(raw: bytes, metadata: dict) -> bytes:
    """PPTX: reescribe core properties de la presentación."""
    if Presentation is None:
        raise METAForgeError("python-pptx no instalado; no se puede editar PPTX.")
    prs = Presentation(io.BytesIO(raw))
    cp = prs.core_properties
    cp.author = metadata.get("author", cp.author)
    cp.title = metadata.get("title", cp.title)
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def apply_xlsx_bytes(raw: bytes, metadata: dict) -> bytes:
    """XLSX: reescribe core properties mediante openpyxl."""
    if openpyxl is None:
        raise METAForgeError("openpyxl no instalado; no se puede editar XLSX.")
    wb = openpyxl.load_workbook(io.BytesIO(raw))
    p = wb.properties
    p.author = metadata.get("author", p.author)
    p.title = metadata.get("title", p.title)
    p.description = metadata.get("subject", p.description)
    p.keywords = metadata.get("keywords", p.keywords)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def apply_pdf_bytes(raw: bytes, metadata: dict) -> bytes:
    """PDF: reescribe el diccionario /Info (Author/Title/Subject)."""
    if pikepdf is None:
        raise METAForgeError("pikepdf no instalado; no se puede editar PDF.")
    pdf = pikepdf.open(io.BytesIO(raw))
    info = pdf.get("/Info", {})
    info["Author"] = metadata.get("author", info.get("Author"))
    info["Title"] = metadata.get("title", info.get("Title"))
    info["Subject"] = metadata.get("subject", info.get("Subject"))
    pdf.set("/Info", info)
    buf = io.BytesIO()
    pdf.save(buf)
    return buf.getvalue()


def apply_odt_bytes(raw: bytes, metadata: dict) -> bytes:
    """ODT: reescribe metadatos OpenDocument (creator/title)."""
    if od is None:
        raise METAForgeError("odfpy no instalado; no se puede editar ODT.")
    document = od.OpenDocument.load(io.BytesIO(raw))
    meta = document.meta
    meta.set("creator", metadata.get("author", meta.get("creator")))
    meta.set("title", metadata.get("title", meta.get("title")))
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def apply_txt_bytes(raw: bytes, metadata: dict) -> bytes:
    """TXT: no modifica el contenido; se devuelven los bytes originales."""
    return raw
