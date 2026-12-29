import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_versions", ROOT / "windows" / "check_versions.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class TestDependencies(unittest.TestCase):
    def test_every_requirement_has_an_exact_version(self):
        for name in ("requirements.txt", "windows/constraints.txt"):
            for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
                line = line.split("#")[0].strip()
                if line:
                    self.assertRegex(line, r"^[A-Za-z0-9._-]+(\[[a-z,-]+\])?==\d[\w.]*$", name)

    def test_requirements_match_the_versions_in_the_exe(self):
        constraints = check.read_versions()
        for package, version in check.read_versions(ROOT / "requirements.txt").items():
            self.assertEqual(constraints.get(package), version, package)

    def test_the_build_uses_the_exact_versions(self):
        build = (ROOT / ".github/workflows/windows-exe.yml").read_text(encoding="utf-8")
        self.assertIn("-c windows/constraints.txt", build)
        self.assertIn("python windows/check_versions.py", build)
        self.assertRegex(build, r"ffmpeg-\d[\d.]*-essentials_build\.zip")
        self.assertTrue(re.search(r'FFMPEG_SHA="[0-9a-f]{64}"', build))

    def test_the_check_finds_new_and_changed_packages(self):
        expected = {"pillow": "13.0.0", "numpy": "2.6.0"}
        self.assertEqual(check.differences({"pillow": "13.0.0", "pip": "99"}, expected), [])
        wrong = check.differences({"pillow": "13.1.0", "surprise": "1.0"}, expected)
        self.assertEqual(len(wrong), 2)
        self.assertIn("pillow 13.1.0 (expected 13.0.0)", wrong[0])
        self.assertIn("surprise 1.0", wrong[1])


if __name__ == "__main__":
    unittest.main()
