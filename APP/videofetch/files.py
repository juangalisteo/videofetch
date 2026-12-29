"""Reading and writing small JSON files, and temporary files.

License: GPL-3.0-or-later (see LICENSE).
"""
import json
import os
import tempfile
from contextlib import suppress
from pathlib import Path


def read_json(path, max_bytes):
    """Content of a JSON file, or None if it is missing, too big or invalid."""
    try:
        if path.stat().st_size > max_bytes:
            return None
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def write_json(path, data, prefix, **options):
    """Writes the file whole or not at all: first to a temporary one, then it takes its place."""
    fd, temp_name = tempfile.mkstemp(prefix=prefix, suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, **options)
        os.replace(temp_name, path)
    except BaseException:
        with suppress(OSError):
            os.unlink(temp_name)
        raise


def make_temp_path(near, suffix):
    """Creates a private temporary file next to ``near`` and returns its path."""
    fd, name = tempfile.mkstemp(prefix=".vf-", suffix=suffix, dir=str(Path(near).parent))
    os.close(fd)
    return Path(name)


def prepare_destination(path):
    """Returns the folder, creating it if needed. Raises OSError if unusable."""
    path = Path(path).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    if not path.is_dir():
        raise OSError(f"Not a folder: {path}")
    return path
