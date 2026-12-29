import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RegistryTests(unittest.TestCase):
    def test_registry_validator(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_registry.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Registry valid:", result.stdout)


if __name__ == "__main__":
    unittest.main()
