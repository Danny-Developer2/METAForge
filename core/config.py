"""Carga y guarda la configuración del proyecto (archivo JSON)."""

import json
import logging
import os

from .exceptions import ConfigError

DEFAULTS = {
    "project_root": os.path.expanduser("~/Proyectos/METAForge"),
    "logs_dir": "logs",
    "max_file_size": 256 * 1024 * 1024,
    "max_file_size_mb": 256,
    "max_extraction": 64 * 1024 * 1024,  # límite para extraer strings
}


class Config:
    """Guarda y carga la configuración del usuario."""

    def __init__(self, config_path=None):
        self.path = os.path.abspath(
            config_path
            or os.path.join(os.path.dirname(__file__), "..", "config", "METAForge.json")
        )
        self.log = logging.getLogger("METAForge.config")
        self._data = {}
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as fh:
                    raw = json.load(fh)
                if isinstance(raw, dict):
                    self._data = raw
            except Exception as exc:
                raise ConfigError(f"No se pudo leer la configuración {self.path}: {exc}") from exc
        self._merge_defaults()

    def _merge_defaults(self):
        for key, value in DEFAULTS.items():
            self._data.setdefault(key, value)
        try:
            self._data["max_file_size"] = int(self._data.get("max_file_size", DEFAULTS["max_file_size"]))
            if self._data["max_file_size"] <= 0:
                raise ValueError
        except (ValueError, TypeError):
            self.log.warning("max_file_size inválido; usa %d bytes", DEFAULTS["max_file_size"])
            self._data["max_file_size"] = DEFAULTS["max_file_size"]

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(self._data, fh, indent=2, ensure_ascii=False)

    def get(self, key, default=None):
        return self._data.get(key, default)

    def __getitem__(self, key):
        return self._data[key]
