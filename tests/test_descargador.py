import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "APP"
sys.path.insert(0, str(APP))

import idiomas  # noqa: E402
from videofetch import history as history_module, names as names_module, updates  # noqa: E402
from videofetch.config import (  # noqa: E402
    HISTORY_LIMIT, RELEASE_API, RELEASE_PAGE, YOUTUBE_DOWNLOAD_CLIENTS, YOUTUBE_FALLBACK_CLIENTS,
)
from videofetch.downloader import download, is_retryable_youtube_error  # noqa: E402
from videofetch.files import prepare_destination  # noqa: E402
from videofetch.history import (  # noqa: E402
    add_history, clear_history, load_history, remove_history, rename_history, save_history,
)
from videofetch.links import is_social, is_youtube, normalize_link  # noqa: E402
from videofetch.names import FILE_RE, NameBook, choose_base_name, choose_name, clean_name, escape_glob, shorten_title  # noqa: E402
from videofetch.reduce import plan_reduction, make_reduce_scale_filter, build_video_args  # noqa: E402
from videofetch.request import DownloadRequest  # noqa: E402
from videofetch.subtitles import format_srt_time, write_srt  # noqa: E402
from videofetch.texts import format_download_stats, format_duration, format_remaining_time, format_size, format_speed  # noqa: E402
from videofetch.updates import (  # noqa: E402
    get_ytdlp_version, is_newer, fetch_latest_release, describe_tools, update, update_ytdlp, parse_version,
)
from videofetch.whisper import choose_whisper_model  # noqa: E402
from videofetch.ytdlp import make_options, make_recorder, make_step  # noqa: E402

try:
    import yt_dlp  # noqa: F401
    HAVE_YTDLP = True
except Exception:
    HAVE_YTDLP = False


class TempDirMixin:
    def make_dir(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        return Path(temp.name)


class LanguageMixin:
    def setUp(self):
        old = idiomas.get_language()
        self.addCleanup(idiomas.set_language, old)


class TestFileNames(TempDirMixin, unittest.TestCase):
    def test_free_name_is_kept(self):
        output = self.make_dir()
        self.assertEqual(choose_name(output, "Mi vídeo", audio=False, reserved=set()), "Mi vídeo")

    def test_existing_video_is_renamed_and_new_gets_next_number(self):
        output = self.make_dir()
        old = output / "name.mp4"
        old.write_text("old", encoding="utf-8")

        self.assertEqual(choose_name(output, "name", audio=False, reserved=set()), "name_02")
        self.assertFalse(old.exists())
        self.assertEqual((output / "name_01.mp4").read_text(encoding="utf-8"), "old")

    def test_existing_numbered_file_gets_next_number(self):
        output = self.make_dir()
        (output / "name_01.mp4").write_text("old", encoding="utf-8")
        self.assertEqual(choose_name(output, "name", audio=False, reserved=set()), "name_02")

    def test_audio_and_video_can_share_name(self):
        output = self.make_dir()
        (output / "name.mp3").write_text("audio", encoding="utf-8")
        self.assertEqual(choose_name(output, "name", audio=False, reserved=set()), "name")
        self.assertTrue((output / "name.mp3").exists())

    def test_video_does_not_block_audio_name(self):
        output = self.make_dir()
        (output / "name.mp4").write_text("video", encoding="utf-8")
        self.assertEqual(choose_name(output, "name", audio=True, reserved=set()), "name")
        self.assertTrue((output / "name.mp4").exists())

    def test_partial_file_is_not_overwritten(self):
        output = self.make_dir()
        (output / "name.mp4.part").write_text("partial", encoding="utf-8")
        name = choose_name(output, "name", audio=False, reserved=set())
        self.assertNotEqual(name, "name")
        self.assertTrue(name.startswith("name_"))
        self.assertTrue((output / "name.mp4.part").exists())

    def test_subtitles_follow_renamed_video(self):
        output = self.make_dir()
        for name in ("name.mp4", "name.srt", "name.es.srt"):
            (output / name).write_text(name, encoding="utf-8")

        self.assertEqual(choose_name(output, "name", audio=False, reserved=set()), "name_02")
        for name in ("name_01.mp4", "name_01.srt", "name_01.es.srt"):
            self.assertTrue((output / name).exists(), name)
        self.assertFalse((output / "name.mp4").exists())
        self.assertFalse((output / "name.srt").exists())

    def test_shorten_cuts_at_word_and_cleans_punctuation(self):
        self.assertEqual(shorten_title("Corto"), "Corto")
        self.assertEqual(shorten_title("fin..."), "fin")
        self.assertEqual(len(shorten_title("x" * 150)), 110)
        long_name = "palabra " * 20
        shortened = shorten_title(long_name)
        self.assertLessEqual(len(shortened), 110)
        self.assertFalse(shortened.endswith(" "))
        self.assertIn(shortened, long_name)

    def test_srt_time(self):
        self.assertEqual(format_srt_time(0), "00:00:00,000")
        self.assertEqual(format_srt_time(1.5), "00:00:01,500")
        self.assertEqual(format_srt_time(3661.005), "01:01:01,005")

    def test_write_srt(self):
        output = self.make_dir()
        target = output / "video.srt"
        write_srt(target, [(0, 1.5, "Hola"), (2.25, 3, "Mundo")])
        expected = (
            "1\n00:00:00,000 --> 00:00:01,500\nHola\n\n"
            "2\n00:00:02,250 --> 00:00:03,000\nMundo\n"
        )
        self.assertEqual(target.read_text(encoding="utf-8"), expected)

    def test_file_regex(self):
        match = FILE_RE.match("video.f137-140.mp4.part")
        self.assertIsNotNone(match)
        self.assertEqual(match["stem"], "video")
        self.assertEqual(match["ext"], "mp4")
        self.assertEqual(match["partial"], ".part")
        self.assertIsNone(FILE_RE.match("video.srt"))

    def test_glob_escape(self):
        self.assertEqual(escape_glob("a*b?c[d]"), "a[*]b[?]c[[]d]")
        output = self.make_dir()
        (output / "a[1].mp4").write_text("x", encoding="utf-8")
        matches = list(output.glob(escape_glob("a[1]") + ".mp4"))
        self.assertEqual([p.name for p in matches], ["a[1].mp4"])

    def test_is_social(self):
        self.assertTrue(is_social("https://www.tiktok.com/@a/video/1"))
        self.assertTrue(is_social("https://mobile.twitter.com/a/status/1"))
        self.assertTrue(is_social("https://fb.watch/abc"))
        self.assertFalse(is_social("https://www.youtube.com/watch?v=1"))
        self.assertFalse(is_social("https://notx.com/video"))

    def test_is_youtube(self):
        self.assertTrue(is_youtube("https://www.youtube.com/watch?v=abc"))
        self.assertTrue(is_youtube("https://youtu.be/abc"))
        self.assertTrue(is_youtube("https://music.youtube.com/watch?v=abc"))
        self.assertTrue(is_youtube("https://m.youtube.com/watch?v=abc"))
        self.assertFalse(is_youtube("https://youtube.com.example/watch?v=abc"))
        self.assertFalse(is_youtube("https://www.tiktok.com/@a/video/1"))

    def test_retryable_youtube_errors(self):
        self.assertTrue(is_retryable_youtube_error("ERROR: [youtube] x: Sign in to confirm you're not a bot"))
        self.assertTrue(is_retryable_youtube_error("ERROR: HTTP Error 429: Too Many Requests"))
        self.assertFalse(is_retryable_youtube_error("ERROR: Video unavailable"))

    def test_size_text_and_duration_text(self):
        idiomas.set_language("es")
        self.assertEqual(format_size(1024 ** 3), "1,00 GB")
        self.assertEqual(format_size(850 * 1024 ** 2), "850 MB")
        idiomas.set_language("en")
        self.assertEqual(format_size(1024 ** 3), "1.00 GB")
        self.assertEqual(format_duration(0), "0 s")
        self.assertEqual(format_duration(59), "59 s")
        self.assertEqual(format_duration(65), "1 min 05 s")
        self.assertEqual(format_duration(365), "6 min 05 s")
        self.assertEqual(format_duration(3600), "1 h 00 min")
        self.assertEqual(format_duration(3661), "1 h 01 min")


class TestReducePlanning(unittest.TestCase):
    def details(self, **values):
        base = {
            "bytes": 100_000_000,
            "duration": 100.0,
            "width": 1080,
            "height": 1920,
            "fps": 30.0,
            "video": "h264",
            "sound": "aac",
            "video_kbps": 5000.0,
            "audio_kbps": 128.0,
        }
        base.update(values)
        return base

    def test_vertical_video_uses_short_side(self):
        compatible = plan_reduction(self.details(), "compatible")
        maximum = plan_reduction(self.details(), "max")
        self.assertEqual(compatible["video_kbps"], 4000)
        self.assertEqual(maximum["video_kbps"], 2400)

    def test_audio_is_copied_when_small_aac_or_missing(self):
        self.assertTrue(plan_reduction(self.details(), "max")["copy_audio"])
        self.assertFalse(plan_reduction(self.details(sound="opus"), "max")["copy_audio"])
        self.assertFalse(plan_reduction(self.details(audio_kbps=192.0), "max")["copy_audio"])
        no_sound = plan_reduction(self.details(sound=None, audio_kbps=0.0), "max")
        self.assertTrue(no_sound["copy_audio"])
        self.assertEqual(no_sound["audio_kbps"], 0)

    def test_high_fps_raises_target(self):
        plan = plan_reduction(self.details(fps=60.0, video_kbps=10000.0), "compatible")
        self.assertAlmostEqual(plan["video_kbps"], 4000 * 1.4)

    def test_source_bitrate_caps_result(self):
        plan = plan_reduction(self.details(video_kbps=1000.0), "compatible")
        self.assertAlmostEqual(plan["video_kbps"], 900.0)
        plan = plan_reduction(self.details(video_kbps=1000.0), "max")
        self.assertAlmostEqual(plan["video_kbps"], 800.0)

    def test_estimate_and_small_warning_are_capped(self):
        plan = plan_reduction(self.details(bytes=1_000_000), "compatible")
        self.assertEqual(plan["estimate"], 1_000_000)
        self.assertTrue(plan["small"])
        self.assertFalse(plan["measured"])

    def test_resolution_scaling_filters(self):
        self.assertEqual(make_reduce_scale_filter({"width": 1920, "height": 1080}, "720"),
                         ["-vf", "scale=-2:720"])
        self.assertEqual(make_reduce_scale_filter({"width": 1080, "height": 1920}, "720"),
                         ["-vf", "scale=720:-2"])
        self.assertEqual(make_reduce_scale_filter({"width": 2560, "height": 1440}, "1080"),
                         ["-vf", "scale=-2:1080"])
        self.assertEqual(make_reduce_scale_filter({"width": 1920, "height": 1080}, "1080"), [])
        self.assertEqual(make_reduce_scale_filter({"width": 640, "height": 360}, "720"), [])
        self.assertEqual(make_reduce_scale_filter({"width": 1920, "height": 1080}, "original"), [])

    def test_resolution_changes_target_bitrate(self):
        hd = self.details(width=1920, height=1080)
        self.assertEqual(plan_reduction(hd, "compatible", "1080")["video_kbps"], 4000)
        self.assertEqual(plan_reduction(hd, "compatible", "720")["video_kbps"], 2000)
        self.assertEqual(plan_reduction(hd, "max", "720")["video_kbps"], 1200)
        small = self.details(width=640, height=360, video_kbps=5000.0)
        self.assertEqual(plan_reduction(small, "compatible", "1080")["video_kbps"], 750)

    def test_video_encode_args(self):
        plan = {"video_kbps": 1000}
        qsv = build_video_args("h264_qsv", ["-c:v", "h264_qsv"], plan)
        self.assertNotIn("-maxrate", qsv)
        nvenc = build_video_args("h264_nvenc", ["-c:v", "h264_nvenc"], plan)
        self.assertEqual(nvenc[-4:], ["-maxrate", "1150k", "-bufsize", "2300k"])


class TestIdiomas(unittest.TestCase):
    def setUp(self):
        self.old_language = idiomas.get_language()
        self.addCleanup(idiomas.set_language, self.old_language)

    def test_texts_have_both_languages(self):
        self.assertEqual(list(idiomas.TEXTS), idiomas.LANGUAGES)
        spanish, english = idiomas.TEXTS["es"], idiomas.TEXTS["en"]
        self.assertEqual(list(spanish), list(english))
        for key, text in spanish.items():
            self.assertEqual(self.describe(text), self.describe(english[key]), key)

    def describe(self, text):
        """Forms (singular and plural) of a text and the {values} each one needs."""
        forms = text if isinstance(text, dict) else {"other": text}
        self.assertIn("other", forms)
        return {form: sorted(re.findall(r"{(\w+)}", words)) for form, words in forms.items()}

    def test_literal_keys_used_in_code_exist(self):
        import ast
        keys = set()
        for path in (APP / "descargador.py", APP / "interfaz.py", *(APP / "videofetch").rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == "translate" and node.args):
                    first = node.args[0]
                    if isinstance(first, ast.Constant) and isinstance(first.value, str):
                        keys.add(first.value)
        self.assertTrue(keys)
        self.assertEqual(sorted(k for k in keys if k not in idiomas.TEXTS["es"]), [])

    def test_plural_and_placeholders(self):
        idiomas.set_language("es")
        self.assertEqual(idiomas.translate("videos", count=1), "1 vídeo")
        self.assertEqual(idiomas.translate("videos", count=2), "2 vídeos")
        self.assertEqual(idiomas.translate("repeated", count=2), "2 repetidos")
        self.assertEqual(idiomas.translate("status_failed", done="1 descargado", errors="1 con error"),
                         "Terminado · 1 descargado · 1 con error. Mira la actividad para ver el motivo.")
        idiomas.set_language("en")
        self.assertEqual(idiomas.translate("videos", count=1), "1 video")
        self.assertEqual(idiomas.translate("videos", count=2), "2 videos")
        self.assertEqual(idiomas.translate("repeated", count=2), "2 duplicates")

    def test_saved_language_ignores_invalid_values(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        settings = Path(temp.name) / "settings.json"
        old_settings = idiomas.SETTINGS
        idiomas.SETTINGS = settings
        self.addCleanup(setattr, idiomas, "SETTINGS", old_settings)
        self.assertIsNone(idiomas.read_saved_language())
        settings.write_text('{"language": "en"}', encoding="utf-8")
        self.assertEqual(idiomas.read_saved_language(), "en")
        settings.write_text('{"language": "fr"}', encoding="utf-8")
        self.assertIsNone(idiomas.read_saved_language())
        settings.write_text("not json", encoding="utf-8")
        self.assertIsNone(idiomas.read_saved_language())


@unittest.skipUnless(HAVE_YTDLP, "yt-dlp is not installed")
class TestOptions(unittest.TestCase):
    def make_dir(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        return Path(temp.name)

    def test_clean_name(self):
        self.assertEqual(clean_name('a/b:c*d?e"f<g>h|i'), "a-b-c-d-e-f-g-h-i")
        self.assertEqual(clean_name("  nombre.  "), "nombre")
        self.assertEqual(clean_name(""), "video")
        self.assertEqual(clean_name("..."), "video")
        self.assertLessEqual(len(clean_name("x" * 200)), 120)

    def test_base_name(self):
        self.assertEqual(choose_base_name({"extractor_key": "Youtube", "id": "x", "title": "Mi vídeo"}),
                         "Mi vídeo")
        self.assertEqual(choose_base_name({"extractor_key": "Youtube", "title": "", "id": "abc"}), "abc")
        self.assertEqual(choose_base_name({"extractor_key": "Twitter", "id": "1", "uploader_id": "@juan"}), "@juan")
        self.assertEqual(choose_base_name({"extractor_key": "TikTok", "id": "1", "uploader": "user"}), "@user")

    def test_quality_and_format_options(self):
        output = self.make_dir()
        video = make_options(DownloadRequest("", output, "720"))
        self.assertEqual(video["format"], "bv*+ba/b")
        self.assertEqual(video["format_sort"], ["res:720", "fps", "vcodec:h264", "acodec:aac"])
        self.assertEqual(video["outtmpl"], str(output / "%(videofetch_name)s.%(ext)s"))
        self.assertTrue(video["windowsfilenames"])
        self.assertTrue(video["noplaylist"])
        self.assertNotIn("writethumbnail", video)
        self.assertNotIn("postprocessors", video)

        best = make_options(DownloadRequest("", output))
        self.assertEqual(best["format_sort"], ["res", "fps", "vcodec:h264", "acodec:aac"])
        hd = make_options(DownloadRequest("", output, "1080"))
        self.assertEqual(hd["format_sort"][0], "res:1080")

    def test_playlist_option(self):
        output = self.make_dir()
        self.assertTrue(make_options(DownloadRequest("", output, "720"))["noplaylist"])
        self.assertFalse(make_options(DownloadRequest("", output, "720", playlist=True))["noplaylist"])

    def test_youtube_client_options(self):
        output = self.make_dir()
        default = make_options(DownloadRequest("", output, "720"), youtube_clients=YOUTUBE_DOWNLOAD_CLIENTS)
        self.assertEqual(default["extractor_args"], {"youtube": {"player_client": ["default", "ios_producer"]}})
        fallback = make_options(DownloadRequest("", output, "720"), youtube_clients=YOUTUBE_FALLBACK_CLIENTS)
        self.assertEqual(fallback["extractor_args"],
                         {"youtube": {"player_client": ["web_embedded", "ios_producer", "tv", "mweb"]}})
        self.assertNotIn("extractor_args", make_options(DownloadRequest("", output, "720")))

    def test_recorder_keeps_path_and_url(self):
        output = self.make_dir()
        media = output / "video.mp4"
        media.write_text("x", encoding="utf-8")
        with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
            files = []
            make_step(ydl, make_recorder(files)).run({"filepath": str(media), "webpage_url": "https://example.com/v"})
        self.assertEqual(files, [(media, "https://example.com/v")])

    def test_audio_options(self):
        output = self.make_dir()
        options = make_options(DownloadRequest("", output, "720", audio=True))
        self.assertEqual(options["format"], "ba/b")
        self.assertEqual(options["format_sort"], ["acodec:aac"])
        self.assertTrue(options["writethumbnail"])
        keys = [p["key"] for p in options["postprocessors"]]
        self.assertEqual(keys, ["FFmpegThumbnailsConvertor", "FFmpegExtractAudio",
                                "FFmpegMetadata", "EmbedThumbnail"])

    def test_incognito_options(self):
        output = self.make_dir()
        options = make_options(DownloadRequest("", output, "720"), incognito=True)
        self.assertIs(options["cachedir"], False)
        self.assertEqual(options["sleep_interval_requests"], 1)

    def test_assign_name_tracks_identity_and_reserved_names(self):
        output = self.make_dir()
        options = make_options(DownloadRequest("", output, "720"))
        assign = options["match_filter"]

        first = {"extractor_key": "Youtube", "id": "1", "title": "Mi video"}
        self.assertIsNone(assign(first))
        self.assertEqual(first["videofetch_name"], "Mi video")

        same = {"extractor_key": "Youtube", "id": "1", "title": "Otro"}
        assign(same)
        self.assertEqual(same["videofetch_name"], "Mi video")

        second = {"extractor_key": "Youtube", "id": "2", "title": "Mi video"}
        assign(second)
        self.assertEqual(second["videofetch_name"], "Mi video_02")

        incomplete = {"extractor_key": "Youtube", "id": "3", "title": "Mi video"}
        self.assertIsNone(assign(incomplete, incomplete=True))
        self.assertNotIn("videofetch_name", incomplete)

    def test_custom_name(self):
        output = self.make_dir()
        options = make_options(DownloadRequest("", output, "720", custom_name="Mi/Nombre?"))
        info = {"extractor_key": "Youtube", "id": "1", "title": "Titulo"}
        options["match_filter"](info)
        self.assertEqual(info["videofetch_name"], "Mi-Nombre-")


class TestStats(LanguageMixin, unittest.TestCase):
    def test_speed_text(self):
        idiomas.set_language("en")
        self.assertEqual(format_speed(None), "")
        self.assertEqual(format_speed(0), "")
        self.assertEqual(format_speed(512), "512 B/s")
        self.assertEqual(format_speed(2048), "2 kB/s")
        self.assertEqual(format_speed(2.5 * 1024 ** 2), "2.5 MB/s")
        idiomas.set_language("es")
        self.assertEqual(format_speed(2.5 * 1024 ** 2), "2,5 MB/s")

    def test_eta_text(self):
        self.assertEqual(format_remaining_time(None), "")
        self.assertEqual(format_remaining_time(0), "")
        self.assertEqual(format_remaining_time(9), "9 s")
        self.assertEqual(format_remaining_time(65), "1 min 05 s")
        self.assertEqual(format_remaining_time(3661), "1 h 01 min")

    def test_download_stats(self):
        idiomas.set_language("en")
        self.assertEqual(format_download_stats(None, None), "")
        self.assertEqual(format_download_stats(1024 ** 2, 65), "1.0 MB/s · 1 min 05 s")
        self.assertEqual(format_download_stats(None, 30), "30 s")


class TestBrowserCookies(TempDirMixin, unittest.TestCase):
    def attempts(self, url, browser):
        """Browser session used in each attempt of a download that always fails."""
        import yt_dlp
        used = []

        class FailingDownloader:
            def __init__(self, options):
                used.append(options.get("cookiesfrombrowser"))

            def __enter__(self):
                raise yt_dlp.utils.DownloadError("Sign in to confirm your age")

            def __exit__(self, *args):
                return False

        with mock.patch.object(yt_dlp, "YoutubeDL", FailingDownloader):
            self.assertFalse(download(DownloadRequest(url, self.make_dir(), browser=browser)).ok)
        return used

    def test_session_is_only_used_when_a_browser_is_chosen(self):
        for url in ("https://youtu.be/abc", "https://www.instagram.com/p/abc", "https://example.com/v"):
            with self.subTest(url=url):
                self.assertIn(("firefox",), self.attempts(url, "firefox"))
                for browser in ("none", None):
                    used = self.attempts(url, browser)
                    self.assertTrue(used)
                    self.assertEqual(set(used), {None})


class TestHistory(TempDirMixin, unittest.TestCase):
    def test_missing_and_invalid_history(self):
        base = self.make_dir()
        self.assertEqual(load_history(base / "missing.json"), [])
        bad = base / "bad.json"
        bad.write_text("not json", encoding="utf-8")
        self.assertEqual(load_history(bad), [])
        bad.write_text('{"file": "x"}', encoding="utf-8")
        self.assertEqual(load_history(bad), [])
        bad.write_text('[{"file": "x"}, "bad", {"url": "no file"}]', encoding="utf-8")
        self.assertEqual(load_history(bad), [{"file": "x", "url": "", "time": ""}])

    def test_add_history_newest_first_and_deduped(self):
        base = self.make_dir()
        history = base / "history.json"
        first = base / "a.mp4"
        second = base / "b.mp4"
        add_history([first], "u1", time="2026-01-01T10:00:00", path=history)
        add_history([second], "u2", time="2026-01-01T11:00:00", path=history)
        entries = load_history(history)
        self.assertEqual([entry["file"] for entry in entries], [str(second), str(first)])
        self.assertEqual(entries[0], {"file": str(second), "url": "u2", "time": "2026-01-01T11:00:00"})
        entries = add_history([first], "u3", time="2026-01-01T12:00:00", path=history)
        self.assertEqual([entry["file"] for entry in entries], [str(first), str(second)])
        self.assertEqual(entries[0]["url"], "u3")

    def test_history_limit(self):
        base = self.make_dir()
        history = base / "history.json"
        entries = [{"file": f"f{i}.mp4", "url": "", "time": ""} for i in range(HISTORY_LIMIT + 5)]
        save_history(entries, history)
        loaded = load_history(history)
        self.assertEqual(len(loaded), HISTORY_LIMIT)
        self.assertEqual(loaded[0]["file"], "f0.mp4")

    def test_remove_and_clear_history(self):
        base = self.make_dir()
        history = base / "history.json"
        first = base / "a.mp4"
        second = base / "b.mp4"
        add_history([first], "u1", time="t1", path=history)
        add_history([second], "u2", time="t2", path=history)
        entries = remove_history(first, history)
        self.assertEqual([entry["file"] for entry in entries], [str(second)])
        self.assertEqual(load_history(history), entries)
        self.assertEqual(clear_history(history), [])
        self.assertEqual(load_history(history), [])

    def test_rename_history(self):
        base = self.make_dir()
        history = base / "history.json"
        add_history([base / "a_01.mp4"], "stale", time="t0", path=history)
        add_history([base / "a.mp4"], "u1", time="t1", path=history)
        add_history([base / "b.mp4"], "u2", time="t2", path=history)
        rename_history(base / "a.mp4", base / "a_01.mp4", history)
        self.assertEqual(load_history(history), [
            {"file": str(base / "b.mp4"), "url": "u2", "time": "t2"},
            {"file": str(base / "a_01.mp4"), "url": "u1", "time": "t1"},
        ])
        before = load_history(history)
        self.assertEqual(rename_history(base / "other.mp4", base / "x.mp4", history), before)

    def test_history_follows_video_renamed_by_new_download(self):
        output = self.make_dir()
        history = output / "history.json"
        old = output / "@user.mp4"
        old.write_text("old", encoding="utf-8")
        names = NameBook()
        with mock.patch.object(history_module, "HISTORY_FILE", history), \
                mock.patch.object(names_module, "choose_base_name", return_value="@user"):
            add_history([old], "u1", time="t1")
            info = {"extractor_key": "X", "id": "2"}
            make_options(DownloadRequest("", output), names)["match_filter"](info)
            entries = load_history()
        self.assertEqual(info["videofetch_name"], "@user_02")
        self.assertEqual([entry["file"] for entry in entries], [str(output / "@user_01.mp4")])
        self.assertTrue(Path(entries[0]["file"]).exists())
        self.assertEqual(names.renamed, {old: output / "@user_01.mp4"})

    def test_add_empty_files_returns_current(self):
        base = self.make_dir()
        history = base / "history.json"
        add_history([base / "a.mp4"], "u1", time="t1", path=history)
        entries = add_history([], "u2", path=history)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["url"], "u1")


class TestLinks(unittest.TestCase):
    def test_normalize_link(self):
        self.assertEqual(normalize_link("HTTPS://Example.com/Video"), "https://Example.com/Video")
        self.assertEqual(normalize_link("  HtTp://example.com  "), "http://example.com")
        self.assertIsNone(normalize_link("youtube.com/watch?v=1"))
        self.assertIsNone(normalize_link(""))


class TestWhisperModels(unittest.TestCase):
    def test_valid_whisper_model(self):
        self.assertEqual(choose_whisper_model("medium"), "medium")
        self.assertEqual(choose_whisper_model("base"), "base")
        self.assertEqual(choose_whisper_model("unknown"), "small")
        self.assertEqual(choose_whisper_model(None), "small")


class TestInstalledYtDlp(unittest.TestCase):
    def test_installed_version_is_readable(self):
        version = get_ytdlp_version()
        if HAVE_YTDLP:
            self.assertTrue(version)


class TestTools(unittest.TestCase):
    def test_tool_status_reports_missing_and_found_tools(self):
        def fake_which(name):
            return "/bin/ffmpeg" if name == "ffmpeg" else None
        with mock.patch("shutil.which", side_effect=fake_which):
            lines = describe_tools()
        self.assertTrue(lines[0].startswith(idiomas.translate("c_tool") + " "))
        self.assertIn("ffmpeg: /bin/ffmpeg", lines)
        self.assertIn("ffprobe: " + idiomas.translate("c_not_found"), lines)
        self.assertIn("node: " + idiomas.translate("c_not_found"), lines)


class TestDestination(TempDirMixin, unittest.TestCase):
    def test_creates_nested_destination(self):
        base = self.make_dir()
        target = base / "videos" / "pendientes"
        self.assertEqual(prepare_destination(target), target)
        self.assertTrue(target.is_dir())

    def test_accepts_existing_folder_and_string_path(self):
        base = self.make_dir()
        self.assertEqual(prepare_destination(str(base)), base)
        self.assertEqual(prepare_destination(base), base)

    def test_rejects_file_as_destination(self):
        base = self.make_dir()
        file_path = base / "no_es_carpeta"
        file_path.write_text("x", encoding="utf-8")
        with self.assertRaises(OSError):
            prepare_destination(file_path)


class TestUpdates(unittest.TestCase):
    def test_version_tuple_and_comparison(self):
        self.assertEqual(parse_version("v1.2.3"), (1, 2, 3))
        self.assertEqual(parse_version("1.3.0-beta"), (1, 3, 0))
        self.assertEqual(parse_version("sin version"), ())
        self.assertTrue(is_newer("v1.4.0", "1.3.0"))
        self.assertTrue(is_newer("1.10.0", "1.9.9"))
        self.assertTrue(is_newer("1.3.0.1", "1.3.0"))
        self.assertFalse(is_newer("1.3.0", "1.3.0"))
        self.assertFalse(is_newer("1.2.9", "1.3.0"))
        self.assertFalse(is_newer("invalid", "1.3.0"))
        self.assertFalse(is_newer("1.4.0", "invalid"))

    def test_latest_release_reads_github_api(self):
        response = io.BytesIO(
            b'{"tag_name": "v1.4.0", "html_url": "https://github.com/x/y/releases/tag/v1.4.0"}'
        )
        with mock.patch("urllib.request.urlopen", return_value=response) as urlopen:
            self.assertEqual(fetch_latest_release(),
                             ("v1.4.0", "https://github.com/x/y/releases/tag/v1.4.0"))
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, RELEASE_API)
        self.assertEqual(request.get_header("User-agent"), "VideoFetch")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 10)

    def test_latest_release_rejects_bad_url_and_missing_tag(self):
        for payload in (b'{"tag_name": "v1.4.0", "html_url": "javascript:alert(1)"}',
                        b'{"html_url": "https://example.com"}'):
            response = io.BytesIO(payload)
            with mock.patch("urllib.request.urlopen", return_value=response):
                result = fetch_latest_release()
            if b"tag_name" in payload:
                self.assertEqual(result, ("v1.4.0", RELEASE_PAGE))
            else:
                self.assertIsNone(result)

    def test_latest_release_offline_returns_none(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("offline")):
            self.assertIsNone(fetch_latest_release())

    def test_update_ytdlp_installs_only_yt_dlp_and_reports_log(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        log_path = Path(temp.name) / "update.log"
        patcher = mock.patch.object(updates, "UPDATE_LOG", log_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        output = ["Collecting yt-dlp\n", "Successfully installed yt-dlp\n"]

        class FakeProcess:
            def __init__(self):
                self.stdout = iter(output)

            def wait(self):
                return 0

        seen = []
        with mock.patch("subprocess.Popen", return_value=FakeProcess()) as popen:
            code = update_ytdlp(log=seen.append)
        self.assertEqual(code, 0)
        self.assertEqual(seen, output)
        command = popen.call_args.args[0]
        self.assertEqual(command[:4], [sys.executable, "-m", "pip", "install"])
        self.assertIn("--upgrade", command)
        self.assertEqual(command[-1], "yt-dlp[default,curl-cffi]")
        self.assertNotIn("faster-whisper", command)
        log_text = log_path.read_text(encoding="utf-8")
        self.assertIn("Successfully installed yt-dlp", log_text)
        self.assertIn("exit code 0", log_text)

    def test_update_installs_all_packages(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        log_path = Path(temp.name) / "update.log"
        patcher = mock.patch.object(updates, "UPDATE_LOG", log_path)
        patcher.start()
        self.addCleanup(patcher.stop)

        class FakeProcess:
            stdout = iter(())

            def wait(self):
                return 1

        with mock.patch("subprocess.Popen", return_value=FakeProcess()) as popen:
            code = update()
        self.assertEqual(code, 1)
        command = popen.call_args.args[0]
        self.assertIn("yt-dlp[default,curl-cffi]", command)  # always the latest version
        for package in ("faster-whisper==", "deep-translator==", "tkinterdnd2==", "pillow=="):
            self.assertTrue(any(item.startswith(package) for item in command), package)
        self.assertIn("exit code 1", log_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
