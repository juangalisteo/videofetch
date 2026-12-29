"""VideoFetch · language of the program.

The texts are not here: they are in APP\\textos (es.json and en.json). To change a
sentence, change it in those files. translate("key") returns it in the chosen language.

Project:   VideoFetch v2.1.5
Authors:   Juan Bautista Galisteo Marqués (@juangalisteo)
           Juan Manuel Casado Triguero (@juanmacasado)
License:   GPL-3.0-or-later (see LICENSE)
Copyright (C) 2026 Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero.
This program is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License, version 3 or (at your option) any later version.
"""
import json
import locale
import sys
from contextlib import suppress

from videofetch.config import SETTINGS_FILE as SETTINGS, TEXTS_FOLDER

LANGUAGES = ["es", "en"]


def _read_texts(language):
    return json.loads((TEXTS_FOLDER / f"{language}.json").read_text(encoding="utf-8"))


TEXTS = {language: _read_texts(language) for language in LANGUAGES}  # language -> key -> text
_current = None


def _is_windows_in_spanish():
    import ctypes
    return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x0A


def detect_language():
    """Spanish if Windows (or the system) is in Spanish; otherwise English."""
    if sys.platform == "win32":
        with suppress(Exception):
            return "es" if _is_windows_in_spanish() else "en"
    try:
        name = (locale.getlocale()[0] or "").lower()
    except Exception:
        return "en"
    return "es" if name.startswith(("es", "spanish")) else "en"


def read_saved_language():
    """The language chosen in the settings, or None."""
    try:
        value = json.loads(SETTINGS.read_text(encoding="utf-8")).get("language")
    except Exception:
        return None
    return value if value in LANGUAGES else None


def get_language():
    global _current
    if _current is None:
        _current = read_saved_language() or detect_language()
    return _current


def set_language(code):
    global _current
    if code in LANGUAGES:
        _current = code


def translate(key, count=None, **values):
    """Text of that key in the current language, with its {values} filled in.
    With count, texts that have both forms use the singular ("one") or the plural ("other")."""
    text = TEXTS[get_language()][key]
    if isinstance(text, dict):
        text = text["one" if count == 1 else "other"]
    if count is not None:
        values["count"] = count
    return text.format(**values) if values else text
