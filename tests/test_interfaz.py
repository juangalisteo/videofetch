import json
import queue
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "APP"
sys.path.insert(0, str(APP))

import idiomas  # noqa: E402
from videofetch.config import BROWSERS, DOWNLOADS, WHISPER_MODELS  # noqa: E402
from videofetch.links import (  # noqa: E402
    extract_links, fix_link, keep_failed_lines, read_links_file, shorten_link, remove_repeated_links,
)
from videofetch.preferences import THEME_NAMES, Choice, Preferences, SettingsStore  # noqa: E402
from videofetch.texts import fit_name, shorten_name  # noqa: E402

try:
    import interfaz  # noqa: F401
    from videofetch.ui import reduce_page, reduce_work, scrolling
    from videofetch.ui.app import App, AppState, Events
    from videofetch.ui.destination_card import describe_destination
    from videofetch.ui.download_page import DownloadPage
    from videofetch.ui.theme import THEMES
    from videofetch.ui.tool_updates import classify_update
    from videofetch.ui.window import parse_geometry
    IMPORT_ERROR = None
except Exception as exc:  # tkinter or yt-dlp missing on some test runners
    IMPORT_ERROR = exc


@unittest.skipIf(IMPORT_ERROR, f"the window could not be imported: {IMPORT_ERROR}")
class TestInterfazHelpers(unittest.TestCase):
    def test_fix_link(self):
        self.assertEqual(fix_link("https://youtu.be/abc"), "https://youtu.be/abc")
        self.assertEqual(fix_link("http://example.com/v"), "http://example.com/v")
        self.assertEqual(fix_link("youtube.com/watch?v=abc"), "https://youtube.com/watch?v=abc")
        self.assertEqual(fix_link("youtu.be/abc"), "https://youtu.be/abc")
        self.assertEqual(fix_link("HTTPS://Youtu.be/AbC"), "https://Youtu.be/AbC")
        self.assertIsNone(fix_link("texto sin enlace"))
        self.assertIsNone(fix_link(""))

    def test_keep_failed_lines(self):
        text = ("https://a.com/1\nyoutube.com/watch?v=2\nhttps://a.com/1\n"
                "https://b.com/3\nno es enlace\n")
        self.assertEqual(keep_failed_lines(text, {"https://youtube.com/watch?v=2"}),
                         ["youtube.com/watch?v=2"])
        self.assertEqual(keep_failed_lines(text, {"https://a.com/1", "https://b.com/3"}),
                         ["https://a.com/1", "https://a.com/1", "https://b.com/3"])
        self.assertEqual(keep_failed_lines(text, set()), [])

    def test_extract_links(self):
        text = "[27/11/2026 12:53] Juan: https://youtu.be/abc https://x.com/user/status/1,"
        self.assertEqual(extract_links(text),
                         ["https://youtu.be/abc", "https://x.com/user/status/1"])
        self.assertEqual(extract_links("Mira [vídeo](https://example.com/v)."),
                         ["https://example.com/v"])
        self.assertEqual(extract_links("HTTPS://a.com/1,https://b.com/2;fin"),
                         ["https://a.com/1", "https://b.com/2"])
        self.assertEqual(extract_links("sin enlaces"), [])

    def test_links_from_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "links.txt"
            path.write_text("\ufeffyoutube.com/watch?v=1\nhttps://example.com/v\n"
                            "[27/11/2026] Juan: https://youtu.be/abc\nno es enlace\n",
                            encoding="utf-8")
            self.assertEqual(read_links_file(path),
                             ["https://youtube.com/watch?v=1", "https://example.com/v",
                              "https://youtu.be/abc"])
            self.assertEqual(read_links_file(Path(temp) / "missing.txt"), [])
            empty = Path(temp) / "empty.txt"
            empty.write_text("sin enlaces", encoding="utf-8")
            self.assertEqual(read_links_file(empty), [])
            utf16 = Path(temp) / "utf16.txt"
            utf16.write_text("https://example.com/utf16\n", encoding="utf-16")
            self.assertEqual(read_links_file(utf16), ["https://example.com/utf16"])

    def test_unique_link_lines(self):
        lines = ["youtube.com/watch?v=1", "https://youtube.com/watch?v=1",
                 "HTTPS://example.com/v", "https://example.com/v", "no es enlace"]
        self.assertEqual(remove_repeated_links(lines),
                         ["youtube.com/watch?v=1", "HTTPS://example.com/v", "no es enlace"])

    def test_short_link(self):
        self.assertEqual(shorten_link("https://www.example.com/a", 30), "example.com/a")
        self.assertEqual(shorten_link("https://example.com", 30), "example.com")
        shortened = shorten_link("https://example.com/" + "x" * 50, 20)
        self.assertEqual(len(shortened), 20)
        self.assertTrue(shortened.endswith("…"))

    def test_short_name(self):
        self.assertEqual(shorten_name("corto", 60), "corto")
        long_name = "a" * 40 + "b" * 40
        shortened = shorten_name(long_name, 60)
        self.assertEqual(len(shortened), 60)
        self.assertIn("…", shortened)

    def test_name_fits_in_the_room_there_is(self):
        name = "Un vídeo con un título larguísimo (oficial)_02.mp4"
        self.assertEqual(fit_name(name, len(name), len), name)
        for width in range(13, len(name)):
            self.assertEqual(len(fit_name(name, width, len)), width)
            self.assertTrue(fit_name(name, width, len).endswith(name[-11:]))
        self.assertEqual(len(fit_name(name, 1, len)), 13)  # no room at all, before the window is drawn
        self.assertEqual(fit_name("corto.mp4", 1, len), "corto.mp4")

    def preferences(self, language="es", **saved):
        """The preferences of a user with that settings file."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "settings.json"
            path.write_text(json.dumps(saved), encoding="utf-8")
            self.addCleanup(idiomas.set_language, idiomas.get_language())
            idiomas.set_language(language)
            return Preferences(SettingsStore(path))

    def test_subtitle_language(self):
        for saved, window, expected in (("en", "es", "en"), (None, "es", "es"), ("fr", "en", "en")):
            preferences = self.preferences(window, subtitle_lang=saved)
            self.assertEqual(preferences.subtitle_lang.value, expected)
        with mock.patch("videofetch.preferences.get_language", return_value="fr"):
            self.assertEqual(self.preferences(subtitle_lang="fr").subtitle_lang.value, "en")

    def test_whisper_model_setting(self):
        self.assertEqual(self.preferences().whisper_model.values, WHISPER_MODELS)
        for saved, expected in (("medium", "medium"), ("fr", "small"), (None, "small")):
            self.assertEqual(self.preferences(whisper_model=saved).whisper_model.value, expected)

    def test_browser_options(self):
        self.assertEqual(self.preferences().browser.values, (*BROWSERS, "none"))

    def test_every_value_has_its_text(self):
        for name, choice in vars(self.preferences()).items():
            if isinstance(choice, Choice):
                self.assertEqual(len(choice.texts()), len(choice.values), name)
                self.assertIn(choice.value, choice.values, name)

    def test_choices_are_saved(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SettingsStore(Path(temp) / "settings.json")
            preferences = Preferences(store)
            preferences.quality.select(0)
            preferences.playlists.set(True)
            again = Preferences(store)
            self.assertEqual((again.quality.value, again.playlists.value), ("720", True))

    def test_themes_have_readable_contrast(self):
        def luminance(hex_color):
            rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
            return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

        def contrast(a, b):
            high, low = sorted((luminance(a), luminance(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        for name, palette in THEMES.items():
            for foreground, background in (
                ("TEXT", "BG"), ("TEXT", "SURFACE"), ("MUTED", "SURFACE"),
                ("FAINT", "SURFACE"), ("FAINT", "BG"), ("ACCENT_TEXT", "SURFACE"),
                ("ON_ACCENT", "ACCENT"),
            ):
                self.assertGreaterEqual(
                    contrast(palette[foreground], palette[background]), 4.5,
                    f"{name}: {foreground}/{background}",
                )
        self.assertEqual(set(THEMES), set(THEME_NAMES))
        for saved, expected in (("light", "light"), ("amoled", "amoled"), ("unknown", "dark")):
            self.assertEqual(self.preferences(theme=saved).theme.value, expected)

    def test_update_outcome(self):
        self.assertEqual(classify_update(1, "1.4.0", "1.4.0"), "failed")
        self.assertEqual(classify_update(0, "1.4.0", "1.4.0"), "latest")
        self.assertEqual(classify_update(0, "1.4.0", "1.5.0"), "updated")
        self.assertEqual(classify_update(0, None, None), "updated")

    def test_parse_geometry(self):
        self.assertEqual(parse_geometry("900x700+100+50", 1920, 1080),
                         (900, 700, 100, 50))
        self.assertIsNone(parse_geometry("", 1920, 1080))
        self.assertIsNone(parse_geometry("bad", 1920, 1080))
        self.assertIsNone(parse_geometry("500x400+0+0", 1920, 1080))
        self.assertIsNone(parse_geometry("900x700-1+0", 1920, 1080))
        self.assertIsNone(parse_geometry("900x700+1500+0", 1920, 1080))
        self.assertIsNone(parse_geometry("900x700+0+800", 1920, 1080))

    def test_destination_text(self):
        self.assertEqual(describe_destination(DOWNLOADS), "VIDEOFETCH \\ DOWNLOADS")
        other = Path("carpeta de videos") / "otra"
        self.assertEqual(describe_destination(other), shorten_name(str(other), 56))


class FakeWidget:
    """Stands in for a text variable or a button, so no window is needed."""

    def __init__(self, value=""):
        self.value = value
        self.state = "normal"

    def get(self):
        return self.value

    def set(self, value):
        self.value = value

    def set_enabled(self, value):
        self.state = "normal" if value else "disabled"


class FakeStatus:
    """Stands in for the status line."""

    def __init__(self, text):
        self.text = FakeWidget(text)

    def show(self, text):
        self.text.set(text)


@unittest.skipIf(IMPORT_ERROR, f"the window could not be imported: {IMPORT_ERROR}")
class TestReduceLoading(unittest.TestCase):
    def setUp(self):
        class Screen(reduce_page.ReducePage):
            def show_video(self, path, _details, picture):
                self.shown.append((path.name, picture))

        self.events = Events()
        app = App(root=None, version="", store=None, preferences=None, state=AppState(), events=self.events)
        screen = self.screen = Screen(app, on_back=None, default_folder=None)
        screen.shown = []
        screen.status = FakeStatus("before")
        screen.start_button = FakeWidget()

        self.release = threading.Event()
        self.addCleanup(self.release.set)

        def slow_details(path):
            self.release.wait(5)
            return {"video": "h264" if "good" in path.name else None, "duration": 1.0}

        for target, name, value in (
                (reduce_page, "find_tool", lambda name: name),
                (reduce_work, "read_video_details", slow_details),
                (reduce_work, "read_thumbnail", lambda *args, **kwargs: b"png")):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(reduce_page.messagebox, "showinfo")
        self.message = patcher.start()
        self.addCleanup(patcher.stop)

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)

    def video(self, name):
        path = self.base / name
        path.write_bytes(b"x")
        return path

    def deliver(self):
        self.events.deliver(timeout=5)

    def test_video_is_read_without_blocking(self):
        self.screen.load(self.video("good.mp4"))
        # load is back although the video is still being read.
        with self.assertRaises(queue.Empty):
            self.events.deliver()
        self.assertTrue(self.screen.reader.reading)
        self.assertEqual(self.screen.start_button.state, "disabled")
        self.release.set()
        self.deliver()
        self.assertEqual(self.screen.shown, [("good.mp4", b"png")])
        self.assertFalse(self.screen.reader.reading)
        self.assertEqual(self.screen.start_button.state, "normal")

    def test_only_the_last_chosen_video_is_shown(self):
        self.screen.load(self.video("good1.mp4"))
        self.screen.load(self.video("good2.mp4"))
        self.release.set()
        self.deliver()
        self.deliver()
        self.assertEqual([name for name, _ in self.screen.shown], ["good2.mp4"])
        self.assertFalse(self.screen.reader.reading)

    def test_invalid_file_restores_the_screen(self):
        self.release.set()
        for path in (self.video("bad.mp4"), self.video("good.txt"), self.base / "good_missing.mp4"):
            self.screen.load(path)
            self.deliver()
            self.assertEqual(self.screen.status.text.get(), "before")
            self.assertEqual(self.screen.start_button.state, "normal")
        self.assertEqual(self.message.call_count, 3)
        self.assertEqual(self.screen.shown, [])


@unittest.skipIf(IMPORT_ERROR, f"the window could not be imported: {IMPORT_ERROR}")
class TestStartDownload(unittest.TestCase):
    def asks_for_links(self, **doing):
        """Ctrl+Enter while the program is doing that: does it go on to read the links?"""
        state = AppState()
        state.change(**doing)
        page = DownloadPage(App(None, "", None, None, state, Events()), on_reduce=None)
        with mock.patch.object(page, "_read_typed_links", return_value=None) as read:
            self.assertEqual(page._on_submit(), "break")
        return read.called

    def test_shortcut_waits_for_other_work(self):
        self.assertTrue(self.asks_for_links())
        for work in ("downloading", "updating", "reducing"):
            self.assertFalse(self.asks_for_links(**{work: True}), work)


@unittest.skipIf(IMPORT_ERROR, f"the window could not be imported: {IMPORT_ERROR}")
class TestMouseWheel(unittest.TestCase):
    def area(self, visible, exists=True):
        """A scroll area with no window behind."""
        area = mock.Mock(spec=scrolling.ScrollArea, canvas=mock.Mock(), bar=mock.Mock(everything_fits=False))
        area.winfo_exists.return_value = exists
        area.winfo_ismapped.return_value = visible
        return area

    def turn(self, area, widget=None):
        scrolling.ScrollArea._on_wheel(area, mock.Mock(widget=widget, delta=-120))

    def test_only_the_page_on_screen_moves(self):
        shown, hidden = self.area(visible=True), self.area(visible=False)
        for area in (shown, hidden):
            self.turn(area)
        shown.canvas.yview_scroll.assert_called_once_with(3, "units")
        hidden.canvas.yview_scroll.assert_not_called()

    def test_inner_list_moves_once(self):
        inner = mock.Mock(spec=scrolling.tk.Frame, wheel_target=mock.Mock())
        for visible in (True, False, False):
            self.turn(self.area(visible), inner)
        inner.wheel_target.yview_scroll.assert_called_once_with(1, "units")

    def test_replaced_area_is_ignored(self):
        old = self.area(visible=True, exists=False)
        self.turn(old)
        old.canvas.yview_scroll.assert_not_called()


if __name__ == "__main__":
    unittest.main()
