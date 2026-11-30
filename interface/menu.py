"""Interfaz de usuario en consola: menú principal con colores y navegación.

Presentación profesional para METAForge. Todos los comandos disponibles se
muestran en un menú numerado y el usuario navega por él; las acciones se
conectan con los módulos de análisis y edición de metadatos.
"""

from __future__ import annotations

import os
import sys

from modules.metadata_analyzer import analyze_file  # noqa: E402
from modules.metadata_analyzer.binary_analyzer import analyze as binary_analyze  # noqa: E402

# --------------------------------------------------------------- colores ---
COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
}

# --------------------------------------------------------------- utilidades --
def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def line(char: str = "-", width: int = 56) -> str:
    return char * width


def prompt(text: str = "") -> str:
    return input(text)


# --------------------------------------------------------------- menú -------
def print_header(title: str, subtitle: str = "") -> None:
    clear()
    print()
    print(COLORS["bold"] + COLORS["cyan"] + line("=") + COLORS["reset"])
    print(
        f"\t{COLORS['bold']}{COLORS['cyan']}"
        f"  {title}"
        f"{COLORS['reset']}"
    )
    if subtitle:
        print(
            f"\t{COLORS['dim']}{subtitle}"
            f"{COLORS['reset']}"
        )
    print(COLORS["bold"] + COLORS["cyan"] + line("=") + COLORS["reset"])
    print()


def print_menu(options: list[str], title: str = "MENÚ PRINCIPAL") -> int | None:
    """Imprime el menú y devuelve la opción elegida (None si se sale)."""
    print_header(title, os.path.basename(sys.argv[0]) or "METAForge")
    for i, opt in enumerate(options, start=1):
        print(f"  [{i}] {opt}")
    print(f"  [0] Salir")
    print()

    raw = prompt(COLORS["blue"] + "Elija una opción: " + COLORS["reset"])
    if raw.strip() in ("", "0", "q", "Q"):
        return None
    try:
        return int(raw)
    except ValueError:
        print(COLORS["red"] + "Opción no válida." + COLORS["reset"])
        return None


# ------------------------------------------------------------- sub-menús -----
def menu_analyze() -> None:
    path = prompt(COLORS["blue"] + "Ruta del archivo: " + COLORS["reset"])
    if not os.path.exists(path):
        print(COLORS["red"] + "El archivo no existe." + COLORS["reset"])
        return
    try:
        info = analyze_file(path)
        print(COLORS["green"] + "\n=== RESULTADO ===" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Tipo: {info.get('type')}" + COLORS["reset"])
        if info.get("format"):
            print(COLORS["cyan"] + f"  Formato: {info['format']}" + COLORS["reset"])
        if info.get("extension"):
            print(COLORS["cyan"] + f"  Extensión: {info['extension']}" + COLORS["reset"])
        if info.get("size"):
            print(COLORS["cyan"] + f"  Tamaño: {info['size']} bytes" + COLORS["reset"])
        if info.get("exif"):
            print(COLORS["cyan"] + "  EXIF:" + COLORS["reset"])
            for k, v in info["exif"].items():
                print(f"    {k}: {v}")
        if info.get("gps"):
            print(COLORS["cyan"] + "  GPS:" + COLORS["reset"])
            for k, v in info["gps"].items():
                print(f"    {k}: {v}")
        if info.get("technical"):
            print(COLORS["cyan"] + "  Técnica:" + COLORS["reset"])
            for k, v in info["technical"].items():
                print(f"    {k}: {v}")
        if info.get("properties"):
            print(COLORS["cyan"] + "  Propiedades:" + COLORS["reset"])
            for k, v in info["properties"].items():
                print(f"    {k}: {v}")
        if info.get("detected_type") and info.get("signatures_matched"):
            print(
                COLORS["cyan"]
                + f"  Tipo detectado: {info['detected_type']}"
                + COLORS["reset"]
            )
        if info.get("entropy") is not None:
            print(
                COLORS["cyan"] + f"  Entropía: {info['entropy']}" + COLORS["reset"]
            )
        print(COLORS["green"] + "  (análisis completado, sin modificar el archivo)" + COLORS["reset"])
    except Exception as exc:  # pragma: no cover - rutas erróneas
        print(COLORS["red"] + f"Error: {exc}" + COLORS["reset"])


def menu_edit() -> None:
    path = prompt(COLORS["blue"] + "Ruta del archivo: " + COLORS["reset"])
    if not os.path.exists(path):
        print(COLORS["red"] + "El archivo no existe." + COLORS["reset"])
        return
    try:
        info = analyze_file(path)
        print(COLORS["cyan"] + f"  Material: {info.get('type')}" + COLORS["reset"])
        if info.get("properties"):
            print(COLORS["cyan"] + "  Propiedades actuales:" + COLORS["reset"])
            for k, v in info["properties"].items():
                print(f"    {k}: {v}")
    except Exception as exc:
        print(COLORS["yellow"] + f"  (no se pudieron leer propiedades: {exc})" + COLORS["reset"])
        info = {}

    op = prompt(COLORS["blue"] + "Opción (1=Añadir, 2=Eliminar, 3=Guardar copia): " + COLORS["reset"])
    if op == "1":
        key = prompt(COLORS["blue"] + "Clave: " + COLORS["reset"])
        value = prompt(COLORS["blue"] + "Valor: " + COLORS["reset"])
        from modules.metadata_editor import FileEditWorkflow

        wf = FileEditWorkflow(path, metadata=info)
        wf.add(key, value)
        print(COLORS["green"] + f"  Añadido. {wf.preview()}" + COLORS["reset"])
    elif op == "2":
        key = prompt(COLORS["blue"] + "Clave a eliminar: " + COLORS["reset"])
        from modules.metadata_editor import FileEditWorkflow

        wf = FileEditWorkflow(path, metadata=info)
        wf.remove(key)
        print(COLORS["green"] + f"  Eliminado. {wf.preview()}" + COLORS["reset"])
    elif op == "3":
        dst = prompt(COLORS["blue"] + "Ruta de la copia modificada: " + COLORS["reset"])
        from modules.metadata_editor import FileEditWorkflow

        wf = FileEditWorkflow(path, metadata=info)
        try:
            result = wf.save(dst)
            print(
                COLORS["green"]
                + f"  Copia guardada en {result['saved_path']}"
                + f" | SHA256 original: {result['original_sha256']}"
                + f" | SHA256 modificado: {result['modified_sha256']}"
                + COLORS["reset"]
            )
        except Exception as exc:
            print(COLORS["red"] + f"Error al guardar: {exc}" + COLORS["reset"])


# ------------------------------------------------------------ menú principal
def menu_principal() -> None:
    options = [
        "Analizar metadatos (imágenes y documentos)",
        "Editar metadatos (añadir / eliminar / guardar copia)",
        "Comparar archivos original vs modificado (SHA256)",
        "Inspeccionar estructura binaria (magic bytes)",
        "Detectar contenido sospechoso",
    ]
    while True:
        choice = print_menu(options, "METAForge — Analizador y Editor de Metadatos")
        if choice is None:
            print(COLORS["green"] + "\n¡Hasta luego!\n" + COLORS["reset"])
            break
        if choice == 1:
            menu_analyze()
        elif choice == 2:
            menu_edit()
        elif choice == 3:
            menu_compare()
        elif choice == 4:
            menu_binary()
        elif choice == 5:
            menu_suspicious()
        else:
            break


# ----------------------------------------------------------- sub-menús ----
def menu_compare() -> None:
    a = prompt(COLORS["blue"] + "Archivo original: " + COLORS["reset"])
    b = prompt(COLORS["blue"] + "Archivo modificado: " + COLORS["reset"])
    for p in (a, b):
        if not os.path.exists(p):
            print(COLORS["red"] + f"El archivo {p} no existe." + COLORS["reset"])
            return
    import hashlib

    ha = hashlib.sha256(open(a, "rb").read()).hexdigest()
    hb = hashlib.sha256(open(b, "rb").read()).hexdigest()
    print(COLORS["green"] + "\n=== Comparación SHA256 ===" + COLORS["reset"])
    print(COLORS["cyan"] + f"  {a}\n    {ha}\n" + COLORS["reset"])
    print(COLORS["cyan"] + f"  {b}\n    {hb}\n" + COLORS["reset"])
    print(
        COLORS["green"]
        + "  IGUALES" if ha == hb
        else "  DISTINTOS"
        + COLORS["reset"]
    )


def menu_binary() -> None:
    path = prompt(COLORS["blue"] + "Ruta del archivo: " + COLORS["reset"])
    if not os.path.exists(path):
        print(COLORS["red"] + "El archivo no existe." + COLORS["reset"])
        return
    try:
        info = binary_analyze(path)
        print(COLORS["green"] + "\n=== Estructura binaria ===" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Tipo detectado: {info.get('detected_type')}" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Tamaño: {info.get('size')} bytes" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Magic bytes: {info.get('magic_text')!r}" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Extensión declarada: {info.get('declared_extension')}" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Firmas encontradas: {info.get('signatures_matched')}" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Entropía: {info.get('entropy')}" + COLORS["reset"])
        if info.get("suspicious"):
            print(COLORS["red"] + "  [!] Contenido Sospechoso:" + COLORS["reset"])
            for i in info["imprints"]:
                print(COLORS["red"] + f"      - {i['rule']}: {i['reason']}" + COLORS["reset"])
        else:
            print(COLORS["green"] + "  Contenido no sospechoso." + COLORS["reset"])
    except Exception as exc:
        print(COLORS["red"] + f"Error: {exc}" + COLORS["reset"])


def menu_suspicious() -> None:
    path = prompt(COLORS["blue"] + "Ruta del archivo: " + COLORS["reset"])
    if not os.path.exists(path):
        print(COLORS["red"] + "El archivo no existe." + COLORS["reset"])
        return
    try:
        info = binary_analyze(path)
        print(COLORS["green"] + "\n=== Contenido sospechoso ===" + COLORS["reset"])
        print(COLORS["cyan"] + f"  Tipo detectado: {info.get('detected_type')}" + COLORS["reset"])
        if info.get("suspicious"):
            print(COLORS["red"] + "  Hallazgos:" + COLORS["reset"])
            for i in info["imprints"]:
                print(COLORS["red"] + f"      - {i['rule']}: {i['reason']}" + COLORS["reset"])
        else:
            print(COLORS["green"] + "  No se detectaron indicios de contenido sospechoso." + COLORS["reset"])
    except Exception as exc:
        print(COLORS["red"] + f"Error: {exc}" + COLORS["reset"])


def main() -> None:
    menu_principal()


if __name__ == "__main__":
    main()
