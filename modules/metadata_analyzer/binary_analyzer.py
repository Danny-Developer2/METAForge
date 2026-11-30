"""Inspección forense por *magic bytes* y medida de entropía.

Este módulo existe para cubrir el caso en el que la extensión no es fiable o el
archivo no pertenece a una de las categorías soportadas. Una filename no es una
fuente confiable: aquí se decide el tipo real por los bytes iniciales, se
mide la entropía (indicador de compresión/cifrado) y se detectan firmas
conocidas de archivos sospechosos (por ejemplo, un ELF/RAR/EXE encima de una
firma PDF).
"""

from __future__ import annotations

import math
import os

from core import exceptions as exc

# Firmas conocidas de bytes iniciales (en orden de prioridad de inspección).
MAGIC_SIGNATURES: list[tuple[bytes, str]] = [
    (b"\x89PNG\r\n\x1a\n", "PNG"),
    (b"\xff\xd8\xff\xe0", "JPEG (baseline)"),
    (b"\xff\xd8\xff\xe1", "JPEG (APP1 / EXIF)"),
    (b"GIF87a", "GIF"),
    (b"GIF89a", "GIF"),
    (b"%PDF", "PDF"),
    (b"PK\x03\x04", "ZIP / DOCX / PPTX / XLSX / ODT (contenedor)"),
    (b"MZ", "PE / EXE / DLL (Windows)"),
    (b"\x7fELF", "ELF (Linux / BSD / macOS)"),
    (b"\xcf\xfa\xed\xfe", "Mach-O 64-bit (bytes XOR)"),
    (b"\xca\xfe\xba\xbe", "Mach-O 64-bit (LE)"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "OLE2 (DOC / XLS / PPT antiguos)"),
    (b"RIFF", "RIFF (WAV / AVI / WebM)"),
    (b"II\x2a\x00", "TIFF (little endian)"),
    (b"MM\x00\x2a", "TIFF (big endian)"),
    (b"BM", "BMP (Windows)"),
    (b"\x00\x00\x01\x00", "PSD (Photoshop)"),
]

# Extensión declarada vs firma conocida (para cruzar verificación de extensión).
EXT_MINOR = {
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".png": b"\x89PNG\r\n\x1a\n",
    ".gif": b"GIF8",
    ".tif": b"II*\x00",
    ".tiff": b"II\x2a\x00",
    ".webp": b"\x52\x49\x46\x46",  # RIFF
    ".bmp": b"BM",
}


def _shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    probabilities = {}
    for byte in data:
        probabilities[byte] = probabilities.get(byte, 0) + 1
    length = len(data)
    return -sum(
        (count / length) * math.log2(count / length)
        for count in probabilities.values()
    )


def _detect_magic(data: bytes) -> tuple[str | None, list[str]]:
    """Devuelve (tipo detectado, lista de firmas satisfechas)."""
    matched = []
    for signature, name in MAGIC_SIGNATURES:
        if data.startswith(signature):
            matched.append(name)
    return (matched[0] if matched else None, matched)


def magic_bytes(path: str) -> dict:
    """Inspecciona la cabecera de un archivo y devuelve su tipo real."""
    with open(path, "rb") as fh:
        data = fh.read(512)
    detected, matched = _detect_magic(data)
    declared_ext = os.path.splitext(path)[1].lower()
    minor = EXT_MINOR.get(declared_ext)
    return {
        "path": os.path.abspath(path),
        "size": os.path.getsize(path),
        "magic": data[:16].hex(),
        "magic_text": data[:16],
        "declared_extension": declared_ext,
        "detected_type": detected,
        "signatures_matched": matched,
        "extension_consistent": minor is None or data.startswith(minor),
        "preview": (data[:16]).hex(),
    }


def entropy(data: bytes) -> float:
    """Entropía de Shannon (bits por símbolo) del archivo.
    Valores altos (>7.5) sugieren compresión o cifrado."""
    return _shannon_entropy(data)


def analyze(path: str) -> dict:
    """Inspección completa de un archivo de tipo desconocido."""
    info = magic_bytes(path)
    size = info["size"]
    try:
        with open(path, "rb") as fh:
            data = fh.read(min(size, MAX_SCAN_SIZE))
    except Exception as exc:
        raise exc.ScanError(f"No se pudo inspeccionar {path!r}: {exc}") from exc

    ent = entropy(data)
    detected, matched = _detect_magic(data)
    low = data.lower()
    suspicious = []
    # PDF que contenga algo de otro formato tras la firma PDF.
    if detected == "PDF":
        payload = data
        if b"MZ" in payload or b"PK\x03\x04" in payload:
            suspicious.append("contenido extraño tras PDF: ejecutable/objeto")
    # Archivo ELF/EXE/PNG/PDF que no empieza por sus firmas.
    if detected is None and len(data) >= 4:
        suspicious.append("firmas no reconocidas para la cabecera")
    # Entropía muy alta: compresión o cifrado.
    if ent > 7.5:
        suspicious.append("entropía alta (>7.5): posible compresión/cifrado")
    info["detected_type"] = detected
    info["signatures_matched"] = matched
    info["entropy"] = round(ent, 3)
    info["suspicious"] = bool(suspicious)
    info["imprints"] = (
        [{"rule": s, "reason": "contenido no PDF"} for s in suspicious]
        if suspicious
        else []
    )
    info["structure"] = "binario"
    return info


MAX_SCAN_SIZE = 256 * 1024  # bytes
