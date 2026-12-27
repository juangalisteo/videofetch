import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestVersion(unittest.TestCase):
    def test_version_is_synced_in_all_sites(self):
        source = (ROOT / "APP" / "interfaz.py").read_text(encoding="utf-8")
        match = re.search(r'^APP_VERSION\s*=\s*"([^"]+)"', source, re.MULTILINE)
        self.assertIsNotNone(match)
        version = match.group(1)

        places = [
            "APP/descargador.py",
            "APP/idiomas.py",
            "APP/interfaz.py",
            "README.md",
            "README.es.md",
            "CHANGELOG.md",
            "CHANGELOG.es.md",
            "docs/banner.svg",
            "docs/banner.es.svg",
            "00_LEEME.txt",
            "00_README_EN.txt",
        ]
        for relative in places:
            text = (ROOT / relative).read_text(encoding="utf-8")
            self.assertIn(version, text, relative)


if __name__ == "__main__":
    unittest.main()
