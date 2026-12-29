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

try:
    import tkinter  # noqa: F401
    import interfaz  # noqa: E402
    IMPORT_ERROR = None
except Exception as exc:  # tkinter or yt-dlp missing on some test runners
    interfaz = None
    IMPORT_ERROR = exc


@unittest.skipIf(interfaz is None, f"interfaz could not be imported: {IMPORT_ERROR}")
class TestInterfazHelpers(unittest.TestCase):
    def test_fix_link(self):
        self.assertEqual(interfaz.fix_link("https://youtu.be/abc"), "https://youtu.be/abc")
        self.assertEqual(interfaz.fix_link("http://example.com/v"), "http://example.com/v")
        self.assertEqual(interfaz.fix_link("youtube.com/watch?v=abc"), "https://youtube.com/watch?v=abc")
        self.assertEqual(interfaz.fix_link("youtu.be/abc"), "https://youtu.be/abc")
        self.assertEqual(interfaz.fix_link("HTTPS://Youtu.be/AbC"), "https://Youtu.be/AbC")
        self.assertIsNone(interfaz.fix_link("texto sin enlace"))
        self.assertIsNone(interfaz.fix_link(""))

    def test_keep_failed_lines(self):
        text = ("https://a.com/1\nyoutube.com/watch?v=2\nhttps://a.com/1\n"
                "https://b.com/3\nno es enlace\n")
        self.assertEqual(interfaz.keep_failed_lines(text, {"https://youtube.com/watch?v=2"}),
                         ["youtube.com/watch?v=2"])
        self.assertEqual(interfaz.keep_failed_lines(text, {"https://a.com/1", "https://b.com/3"}),
                         ["https://a.com/1", "https://a.com/1", "https://b.com/3"])
        self.assertEqual(interfaz.keep_failed_lines(text, set()), [])

    def test_extract_links(self):
        text = "[27/11/2026 12:53] Juan: https://youtu.be/abc https://x.com/user/status/1,"
        self.assertEqual(interfaz.extract_links(text),
                         ["https://youtu.be/abc", "https://x.com/user/status/1"])
        self.assertEqual(interfaz.extract_links("Mira [vídeo](https://example.com/v)."),
                         ["https://example.com/v"])
        self.assertEqual(interfaz.extract_links("HTTPS://a.com/1,https://b.com/2;fin"),
                         ["https://a.com/1", "https://b.com/2"])
        self.assertEqual(interfaz.extract_links("sin enlaces"), [])

    def test_links_from_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "links.txt"
            path.write_text("\ufeffyoutube.com/watch?v=1\nhttps://example.com/v\n"
                            "[27/11/2026] Juan: https://youtu.be/abc\nno es enlace\n",
                            encoding="utf-8")
            self.assertEqual(interfaz.links_from_file(path),
                             ["https://youtube.com/watch?v=1", "https://example.com/v",
                              "https://youtu.be/abc"])
            self.assertEqual(interfaz.links_from_file(Path(temp) / "missing.txt"), [])
            empty = Path(temp) / "empty.txt"
            empty.write_text("sin enlaces", encoding="utf-8")
            self.assertEqual(interfaz.links_from_file(empty), [])
            utf16 = Path(temp) / "utf16.txt"
            utf16.write_text("https://example.com/utf16\n", encoding="utf-16")
            self.assertEqual(interfaz.links_from_file(utf16), ["https://example.com/utf16"])

    def test_unique_link_lines(self):
        lines = ["youtube.com/watch?v=1", "https://youtube.com/watch?v=1",
                 "HTTPS://example.com/v", "https://example.com/v", "no es enlace"]
        self.assertEqual(interfaz.unique_link_lines(lines),
                         ["youtube.com/watch?v=1", "HTTPS://example.com/v", "no es enlace"])

    def test_short_link(self):
        self.assertEqual(interfaz.short_link("https://www.example.com/a", 30), "example.com/a")
        self.assertEqual(interfaz.short_link("https://example.com", 30), "example.com")
        shortened = interfaz.short_link("https://example.com/" + "x" * 50, 20)
        self.assertEqual(len(shortened), 20)
        self.assertTrue(shortened.endswith("…"))

    def test_short_name(self):
        self.assertEqual(interfaz.short_name("corto", 60), "corto")
        long_name = "a" * 40 + "b" * 40
        shortened = interfaz.short_name(long_name, 60)
        self.assertEqual(len(shortened), 60)
        self.assertIn("…", shortened)

    def test_subtitle_language(self):
        self.assertEqual(interfaz.subtitle_language("en", "es"), "en")
        self.assertEqual(interfaz.subtitle_language(None, "es"), "es")
        self.assertEqual(interfaz.subtitle_language("fr", "en"), "en")
        self.assertEqual(interfaz.subtitle_language("fr", "fr"), "en")

    def test_whisper_model_setting(self):
        self.assertEqual(interfaz.WHISPER_KEYS, list(interfaz.core.WHISPER_MODELS))
        self.assertEqual(interfaz.saved_whisper_model("medium"), "medium")
        self.assertEqual(interfaz.saved_whisper_model("fr"), "small")
        self.assertEqual(interfaz.saved_whisper_model(None), "small")

    def test_browser_options(self):
        self.assertEqual(interfaz.BROWSER_KEYS, [*interfaz.core.BROWSERS, "none"])
        self.assertEqual(len(interfaz.browser_hints()), len(interfaz.BROWSER_KEYS))
        self.assertEqual(len(interfaz.browser_labels()), len(interfaz.BROWSER_KEYS))

    def test_themes_have_readable_contrast(self):
        def luminance(hex_color):
            rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
            return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

        def contrast(a, b):
            high, low = sorted((luminance(a), luminance(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        for name, palette in interfaz.THEMES.items():
            for foreground, background in (
                ("TEXT", "BG"), ("TEXT", "SURFACE"), ("MUTED", "SURFACE"),
                ("FAINT", "SURFACE"), ("FAINT", "BG"), ("ACCENT_TEXT", "SURFACE"),
                ("ON_ACCENT", "ACCENT"),
            ):
                self.assertGreaterEqual(
                    contrast(palette[foreground], palette[background]), 4.5,
                    f"{name}: {foreground}/{background}",
                )
        self.assertEqual(interfaz.saved_theme("light"), "light")
        self.assertEqual(interfaz.saved_theme("amoled"), "amoled")
        self.assertEqual(interfaz.saved_theme("unknown"), "dark")

    def test_update_outcome(self):
        self.assertEqual(interfaz.update_outcome(1, "1.4.0", "1.4.0"), "failed")
        self.assertEqual(interfaz.update_outcome(0, "1.4.0", "1.4.0"), "latest")
        self.assertEqual(interfaz.update_outcome(0, "1.4.0", "1.5.0"), "updated")
        self.assertEqual(interfaz.update_outcome(0, None, None), "updated")

    def test_parse_geometry(self):
        self.assertEqual(interfaz.parse_geometry("900x700+100+50", 1920, 1080),
                         (900, 700, 100, 50))
        self.assertIsNone(interfaz.parse_geometry("", 1920, 1080))
        self.assertIsNone(interfaz.parse_geometry("bad", 1920, 1080))
        self.assertIsNone(interfaz.parse_geometry("500x400+0+0", 1920, 1080))
        self.assertIsNone(interfaz.parse_geometry("900x700-1+0", 1920, 1080))
        self.assertIsNone(interfaz.parse_geometry("900x700+1500+0", 1920, 1080))
        self.assertIsNone(interfaz.parse_geometry("900x700+0+800", 1920, 1080))

    def test_destination_text(self):
        class Dummy:
            destination = interfaz.DOWNLOADS

        self.assertEqual(interfaz.App.destination_text(Dummy()), "VIDEOFETCH \\ DOWNLOADS")
        Dummy.destination = Path("carpeta de videos") / "otra"
        self.assertEqual(interfaz.App.destination_text(Dummy()),
                         interfaz.short_name(str(Dummy.destination), 56))


class FakeWidget:
    """Stands in for a text variable or a button, so no window is needed."""

    def __init__(self, value=""):
        self.value = value
        self.state = "normal"

    def get(self):
        return self.value

    def set(self, value):
        self.value = value

    def configure(self, state):
        self.state = state


@unittest.skipIf(interfaz is None, f"interfaz could not be imported: {IMPORT_ERROR}")
class TestReduceLoading(unittest.TestCase):
    def setUp(self):
        class Screen(interfaz.ReduceScreen):
            def r_show_video(self, path, details, png):
                self.shown.append((path.name, png))

        screen = self.screen = Screen()
        screen.shown = []
        screen.events = queue.Queue()
        screen.r_area = object()
        screen.reducing = screen.running = screen.r_loading = False
        screen.r_load_token = 0
        screen.r_status = FakeWidget("before")
        screen.r_start = FakeWidget()

        self.release = threading.Event()
        self.addCleanup(self.release.set)

        def slow_details(path):
            self.release.wait(5)
            return {"video": "h264" if "good" in path.name else None, "duration": 1.0}

        for target, name, value in (
                (interfaz.core, "tool_path", lambda name: name),
                (interfaz.core, "video_details", slow_details),
                (interfaz.core, "video_thumbnail", lambda *args, **kwargs: b"png"),
                (interfaz, "px", lambda value: value)):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(interfaz.messagebox, "showinfo")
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
        self.screen.r_event(*self.screen.events.get(timeout=5))

    def test_video_is_read_without_blocking(self):
        self.screen.r_load(self.video("good.mp4"))
        # r_load is back although the video is still being read.
        self.assertTrue(self.screen.events.empty())
        self.assertTrue(self.screen.r_loading)
        self.assertEqual(self.screen.r_start.state, "disabled")
        self.release.set()
        self.deliver()
        self.assertEqual(self.screen.shown, [("good.mp4", b"png")])
        self.assertFalse(self.screen.r_loading)
        self.assertEqual(self.screen.r_start.state, "normal")

    def test_only_the_last_chosen_video_is_shown(self):
        self.screen.r_load(self.video("good1.mp4"))
        self.screen.r_load(self.video("good2.mp4"))
        self.release.set()
        self.deliver()
        self.deliver()
        self.assertEqual([name for name, _ in self.screen.shown], ["good2.mp4"])
        self.assertFalse(self.screen.r_loading)

    def test_invalid_file_restores_the_screen(self):
        self.release.set()
        for path in (self.video("bad.mp4"), self.video("good.txt"), self.base / "good_missing.mp4"):
            self.screen.r_load(path)
            self.deliver()
            self.assertEqual(self.screen.r_status.get(), "before")
            self.assertEqual(self.screen.r_start.state, "normal")
        self.assertEqual(self.message.call_count, 3)
        self.assertEqual(self.screen.shown, [])


if __name__ == "__main__":
    unittest.main()
