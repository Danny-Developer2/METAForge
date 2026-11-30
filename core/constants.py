"""Constantes globales del proyecto."""

DEFAULT_MAX_SIZE = 256 * 1024 * 1024  # 256 MiB

LOG_FILE = "METAForge.log"

SUPPORTED_IMAGE_EXT = {
    ".jpg", ".jpeg", ".png", ".tiff", ".tif", ".webp", ".gif", ".bmp",
    ".heic", ".heif",
}

SUPPORTED_DOC_EXT = {".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".odt"}

SUPPORTED_HASH_ALGOS = ("sha256", "sha1", "md5")
