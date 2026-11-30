"""Punto de entrada principal de METAForge.

Ejecución:
    python3 main.py

La aplicación inicia el menú interactivo con colores. Todas las operaciones
se ejecutan localmente y nunca requieren servicios externos.
"""

from __future__ import annotations

import os
import sys

# Asegurar que el directorio raíz del proyecto (donde viven core/ e interface/)
# esté disponible sin importar la ruta de ejecución.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from interface.menu import menu_principal  # noqa: E402


def main() -> None:
    menu_principal()


if __name__ == "__main__":
    main()
