"""Creates the portable Windows zip with forward-slash paths.

Usage: python windows/make_zip.py package/VideoFetch dist/VideoFetch-2.0.0-windows-x64.zip
"""
import sys
import zipfile
from pathlib import Path


def main():
    source = Path(sys.argv[1]).resolve()
    target = Path(sys.argv[2]).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(source.rglob("*")):
            arcname = path.relative_to(source.parent).as_posix()
            if path.is_dir():
                archive.writestr(arcname.rstrip("/") + "/", "")
            else:
                archive.write(path, arcname)
    print(f"{target} ({target.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
