"""Stops the Windows build if an installed package is not the one in constraints.txt.

Usage: python windows/check_versions.py
"""
import re
import sys
from importlib.metadata import distributions
from pathlib import Path

CONSTRAINTS = Path(__file__).resolve().parent / "constraints.txt"
IGNORED = {"pip"}  # comes with Python and is not packed


def normalize(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def read_versions(path=CONSTRAINTS):
    """Returns {package: version} from the lines "package==version"."""
    versions = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            name, version = line.split("==")
            versions[normalize(name.split("[")[0])] = version.strip()
    return versions


def differences(installed, expected):
    """Installed packages whose version is not the expected one."""
    return [f"{name} {version} (expected {expected.get(name, 'none: add it to constraints.txt')})"
            for name, version in sorted(installed.items())
            if name not in IGNORED and expected.get(name) != version]


def main():
    installed = {normalize(item.metadata["Name"]): item.version for item in distributions()}
    wrong = differences(installed, read_versions())
    for line in wrong:
        print("Unexpected version:", line)
    print(f"{len(installed)} packages checked, {len(wrong)} unexpected")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
