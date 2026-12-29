"""What the user chooses and is remembered (APP\\videofetch_ajustes.json).

License: GPL-3.0-or-later (see LICENSE).
"""
from contextlib import suppress

from idiomas import LANGUAGES, get_language, translate

from .config import BROWSERS, QUALITIES, REDUCE_MODES, REDUCE_RESOLUTIONS, SETTINGS_FILE, WHISPER_MODEL, WHISPER_MODELS
from .files import read_json, write_json

MAX_BYTES = 1_000_000
FORMATS = ("mp4", "mp3")
SUBTITLE_LANGUAGES = ("es", "en")
THEME_NAMES = ("light", "dark", "amoled")


class SettingsStore:
    """The settings file. If it cannot be read or written, the program still works."""

    def __init__(self, path=SETTINGS_FILE):
        self.path = path

    def load(self):
        data = read_json(self.path, MAX_BYTES)
        return data if isinstance(data, dict) else {}

    def get(self, key):
        return self.load().get(key)

    def save(self, **values):
        with suppress(Exception):
            self.path.parent.mkdir(parents=True, exist_ok=True)
            write_json(self.path, {**self.load(), **values}, ".settings-")


class Choice:
    """A setting with a fixed list of values. texts() gives how each one is called on screen."""

    def __init__(self, store, key, values, default, texts):
        self.store, self.key, self.values, self.texts = store, key, tuple(values), texts
        self._default = default if callable(default) else lambda: default
        self._chosen = store.get(key)

    @property
    def value(self):
        """The saved value or, if there is none or it is not valid, the default one."""
        return self._chosen if self._chosen in self.values else self._default()

    @property
    def index(self):
        return self.values.index(self.value)

    @property
    def text(self):
        return self.texts()[self.index]

    def select(self, index):
        self._chosen = self.values[index]
        self.store.save(**{self.key: self._chosen})


class Flag:
    """A setting that is on or off."""

    def __init__(self, store, key):
        self.store, self.key, self.value = store, key, bool(store.get(key))

    def set(self, value):
        self.value = bool(value)
        self.store.save(**{self.key: self.value})


def _list_format_texts():
    return [translate("format_mp4").replace("  ", " · "), translate("format_mp3").replace("  ", " · ")]


def _choose_subtitle_language():
    """The language of the window."""
    return get_language() if get_language() in SUBTITLE_LANGUAGES else "en"


class Preferences:
    """All the settings of the window."""

    def __init__(self, store):
        languages = lambda: [translate("lang_es"), translate("lang_en")]  # noqa: E731
        self.format = Choice(store, "format", FORMATS, "mp4", _list_format_texts)
        self.quality = Choice(store, "quality", QUALITIES, "original",
                              lambda: ["720p", "1080p", translate("quality_max")])
        self.subtitles = Flag(store, "subtitles")
        self.subtitle_lang = Choice(store, "subtitle_lang", SUBTITLE_LANGUAGES, _choose_subtitle_language, languages)
        self.whisper_model = Choice(store, "whisper_model", WHISPER_MODELS, WHISPER_MODEL,
                                    lambda: [translate("whisper_fast"), translate("whisper_normal"),
                                             translate("whisper_precise")])
        self.playlists = Flag(store, "playlists")
        self.open_when_done = Flag(store, "open_when_done")
        self.theme = Choice(store, "theme", THEME_NAMES, "dark",
                            lambda: [translate("theme_light"), translate("theme_dark"), translate("theme_amoled")])
        self.language = Choice(store, "language", LANGUAGES, get_language, languages)
        # "none": never retry with the browser session.
        self.browser = Choice(store, "browser", (*BROWSERS, "none"), "firefox",
                              lambda: [*BROWSERS.values(), translate("cookies_none")])
        self.reduce_mode = Choice(store, "reduce_mode", REDUCE_MODES, "compatible",
                                  lambda: [translate("mode_compatible"), translate("mode_max")])
        self.reduce_resolution = Choice(store, "reduce_resolution", REDUCE_RESOLUTIONS, "original",
                                        lambda: ["Original", "1080p", "720p"])

    @property
    def audio(self):
        return self.format.value == "mp3"

    def describe(self):
        """The choices for the next download in one line."""
        parts = [translate("format_mp3")] if self.audio else [translate("format_mp4"), self.quality.text]
        if self.subtitles.value:
            parts.append("SRT " + self.subtitle_lang.value.upper())
        if self.playlists.value:
            parts.append(translate("playlists"))
        return " · ".join(parts)
