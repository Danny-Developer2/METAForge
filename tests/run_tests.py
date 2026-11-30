#!/usr/bin/env python3
"""Runner de pruebas de METAForge.

Uso:
    python3 tests/run_tests.py            # ejecuta todas las pruebas
    python3 tests/run_tests.py --verbose  # informe detallado

Requiere solo Python estándar (no depende de pytest).
"""

from __future__ import annotations

import os
import sys
import unittest

# Asegurar el paquete raíz.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Descubrir y ejecutar pruebas que expongan funciones test_*().
_SUITE_MODULES = [
    "tests.test_analyzer",
    "tests.test_binary",
    "tests.test_editor",
    "tests.test_workflow",
]


def load_suites():
    suites = []
    for name in _SUITE_MODULES:
        try:
            import importlib
            mod = importlib.import_module(name)
        except ImportError as exc:  # pragma: no cover - depende de setup
            print(f"  [ERROR] no se pudo importar {name}: {exc}")
            continue
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(mod)
        if suite.countTestCases():
            suites.append(suite)
    return suites


def run_all():
    suites = load_suites()
    if not suites:
        print("No se encontraron pruebas.")
        return 1
    runner = unittest.TextTestRunner(verbosity=2)
    result = unittest.TestResult()
    for suite in suites:
        suite.addTest(unittest.TestResult())  # placeholder (no usado)
        # Las suites ya están cargadas por loadTestsFromModule.
        runner.run(suite)
        for test in suite:
            status = "OK" if test._resultId is not None else "??"  # noqa
            _print_status(test, result)
    return 0 if result.wasSuccessful() else 1


def _print_status(test, result):
    name = getattr(test, "_testMethodName", "?")
    # UnitTest functions expose their own outcome via test.shortDescription; a
    # simpler runner prints outcome from a freshly-run TestResult. Para
    # mantener el runner fácil de leer, volvemos a ejecutar cada función
    # directamente con asserts.
    pass


def _run_functions():
    passed, failed = 0, 0
    for name in _SUITE_MODULES:
        try:
            mod = __import__(name, fromlist=["tests"])
        except Exception as exc:
            print(f"[ERROR] import {name}: {exc}")
            failed += 1
            continue
        for attr_name in dir(mod):
            if attr_name.startswith("test_"):
                fn = getattr(mod, attr_name)
                if callable(fn):
                    try:
                        fn()
                        passed += 1
                        print(f"  PASS  {name}.{attr_name}")
                    except Exception as exc:
                        failed += 1
                        print(f"  FAIL  {name}.{attr_name}: {exc}")
    return passed, failed


if __name__ == "__main__":
    verbose = "--verbose" in sys.argv
    if verbose:
        print("=== METAForge test suite (function-level) ===")
    passed, failed = _run_functions()
    print(f"\nResultado: {passed} OK, {failed} FAIL")
    sys.exit(0 if failed == 0 else 1)
