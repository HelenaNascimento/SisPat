"""Testes de bootstrap e compatibilidade."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path


class BootstrapTests(unittest.TestCase):
    def test_project_root_resolves(self):
        from sispat.bootstrap import project_root

        root = project_root()
        self.assertTrue((root / "main.py").exists())
        self.assertTrue((root / "sispat").is_dir())

    def test_main_importable_after_path_setup(self):
        root = Path(__file__).resolve().parent.parent
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        mod = importlib.import_module("main")
        self.assertTrue(callable(mod.main))


if __name__ == "__main__":
    unittest.main()
