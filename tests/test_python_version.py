"""Testes da checagem de versao Python no Windows."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from scripts.check_python_windows import check_message, python_version_ok


class PythonVersionTests(unittest.TestCase):
    def test_312_ok(self):
        with patch("scripts.check_python_windows.sys.version_info", (3, 12, 0, "final", 0)):
            self.assertTrue(python_version_ok())
            self.assertIsNone(check_message())

    def test_314_not_ok(self):
        with patch("scripts.check_python_windows.sys.version_info", (3, 14, 0, "final", 0)):
            self.assertFalse(python_version_ok())
            msg = check_message()
            self.assertIsNotNone(msg)
            self.assertIn("3.14", msg)
            self.assertIn("kivy_deps", msg)


if __name__ == "__main__":
    unittest.main()
