"""Análisis de metadatos de imágenes.

Soporte: JPG/JPEG, PNG, TIFF, WEBP, GIF, BMP, HEIC (si pillow-heif está).

No modifica el archivo: solo lee y devuelve un diccionario con la
información presente.
"""

import os

from PIL import Image
from PIL.ExifTags import TAGS as _EXIF_TAGS
from PIL.TiffTags import TAGS as _TIFF_TAGS

from core import exceptions as exc
from core.constants import SUPPORTED_IMAGE_EXT

_IMAGE_EXTENSIONS = SUPPORTED_IMAGE_EXT


def _tag_name(tags, tag_id):
    return tags.get(tag_id, tag_id)


def _exif_to_dict(exif):
    """Convierte un objeto Exif en un diccionario {nombre: valor}."""
    data = {}
    if exif is None:
        return data
    for tag_id, value in exif.items():
        data[str(_tag_name(_EXIF_TAGS, tag_id))] = value
    return data


def _gps_to_dict(gps):
    """Convierte la sub-ifd GPS a un diccionario."""
    data = {}
    if gps is None:
        return data
    for tag_id, value in gps.items():
        data[str(_tag_name(_TIFF_TAGS, tag_id))] = value
    return data


def image_info(path: str) -> dict:
    """Devuelve la información técnica y metadatos de una imagen."""
    info = {
        "type": "image",
        "path": os.path.abspath(path),
        "extension": os.path.splitext(path)[1].lower(),
    }
    try:
        with Image.open(path) as img:
            info["format"] = img.format
            info["size"] = img.size
            info["mode"] = img.mode
            info["has_alpha"] = img.mode in {"RGBA", "LA"} or "A" in img.mode
            info["icc_profile"] = "presente" if img.info.get("icc_profile") else None
            info["bits_per_pixel"] = img.bits_per_pixel if hasattr(img, "bits_per_pixel") else None

            exif = img.getexif()
            info["exif"] = _exif_to_dict(exif)
            gps_ifd = exif.get_ifd(0x8825)
            if gps_ifd is not None:
                info["gps"] = _gps_to_dict(gps_ifd)

            info["software"] = img.info.get("software")
            info["comment"] = img.info.get("comment")
            info["dpi"] = img.info.get("dpi")
            info["resolution_unit"] = (img.info.get("resolution_unit"),)
    except Exception as _orig:  # pragma: no cover - solo para rutas inválidas
        raise exc.ScanError(f"No se pudo analizar la imagen {path!r}: {_orig}") from _orig
    return info
