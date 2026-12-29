"""History of downloaded files (APP\\videofetch_historial.json).

License: GPL-3.0-or-later (see LICENSE).
"""
import datetime
import os
from contextlib import suppress
from pathlib import Path

from .config import HISTORY_FILE, HISTORY_LIMIT
from .files import read_json, write_json

MAX_BYTES = 2_000_000


def load_history(path=None):
    """Returns saved downloads (newest first). Missing or invalid file gives []."""
    data = read_json(Path(path or HISTORY_FILE), MAX_BYTES)
    if not isinstance(data, list):
        return []
    entries = [{"file": str(item["file"]), "url": str(item.get("url") or ""), "time": str(item.get("time") or "")}
               for item in data if isinstance(item, dict) and item.get("file")]
    return entries[:HISTORY_LIMIT]


def save_history(entries, path=None):
    """Saves the download history safely."""
    with suppress(OSError):
        write_json(Path(path or HISTORY_FILE), entries[:HISTORY_LIMIT], ".history-", ensure_ascii=False)


def add_history(files, url="", time=None, path=None):
    """Adds downloaded files to the history (newest first), removing duplicates."""
    if not files:
        return load_history(path)
    stamp = time or datetime.datetime.now().isoformat(timespec="seconds")
    new_files = [str(Path(item)) for item in files]
    current = [entry for entry in load_history(path) if entry.get("file") not in set(new_files)]
    entries = [{"file": item, "url": url or "", "time": stamp} for item in new_files] + current
    entries = entries[:HISTORY_LIMIT]
    save_history(entries, path)
    return entries


def remove_history(file, path=None):
    """Removes one file from the history and returns the remaining entries."""
    entries = [entry for entry in load_history(path) if entry.get("file") != str(file)]
    save_history(entries, path)
    return entries


def rename_history(old, new, path=None):
    """Updates the history after a downloaded file gets a new name."""
    def key(file):
        return os.path.normcase(os.path.abspath(file))

    old_key, new_key = key(old), key(new)
    entries = load_history(path)
    if not any(key(entry["file"]) == old_key for entry in entries):
        return entries
    entries = [entry for entry in entries if key(entry["file"]) != new_key]
    for entry in entries:
        if key(entry["file"]) == old_key:
            entry["file"] = str(new)
    save_history(entries, path)
    return entries


def clear_history(path=None):
    """Clears the whole download history."""
    save_history([], path)
    return []
