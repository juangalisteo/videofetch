"""Subtitles: from the site or, if it has none, created with AI and translated.

License: GPL-3.0-or-later (see LICENSE).
"""
from idiomas import translate

from .config import SUB_CODES, WHISPER_MODEL
from .names import escape_glob
from .whisper import whisper

MAX_TRANSLATION = 3500  # characters sent to the translator at once


def format_srt_time(seconds):
    ms = int(round(max(0.0, seconds) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(path, cues):
    lines = []
    for number, (start, end, text) in enumerate(cues, 1):
        lines += [str(number), f"{format_srt_time(start)} --> {format_srt_time(end)}", text, ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def _split_in_chunks(lines, size):
    """Groups of lines that do not go over that number of characters."""
    chunk, length = [], 0
    for line in lines:
        if chunk and length + len(line) > size:
            yield chunk
            chunk, length = [], 0
        chunk.append(line)
        length += len(line) + 1
    if chunk:
        yield chunk


def translate_lines(lines, target):
    """Translates the subtitle lines (Google Translate, needs Internet). Keeps the line count."""
    from deep_translator import GoogleTranslator
    translator = GoogleTranslator(source="auto", target=target)  # auto: safer than Whisper's codes
    result = []
    for chunk in _split_in_chunks(lines, MAX_TRANSLATION):
        parts = (translator.translate("\n".join(chunk)) or "").split("\n")
        if len(parts) != len(chunk):  # the lines got mixed up: one by one
            parts = [translator.translate(item) or item for item in chunk]
        result += [part.strip() for part in parts]
    return result


def fetch_site_subtitles(url, media, lang, options):
    """Second pass, only for subtitles: if the site refuses them, the video is already saved."""
    import yt_dlp
    not_needed = ("match_filter", "postprocessors", "writethumbnail", "progress_hooks")
    options = {key: value for key, value in options.items() if key not in not_needed}
    options.update({
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,  # automatic ones too, including YouTube's automatic translation
        "subtitleslangs": SUB_CODES.get(lang, [lang, lang + "-.*"]),
        "subtitlesformat": "srt/vtt/best",
        "postprocessors": [{"key": "FFmpegSubtitlesConvertor", "format": "srt", "when": "before_dl"}],
        "outtmpl": str(media.parent / (media.stem.replace("%", "%%") + ".%(ext)s")),
        "ignoreerrors": True,
        "quiet": True,
        "noprogress": True,
    })
    with yt_dlp.YoutubeDL(options) as downloader:
        downloader.download([url])


class SubtitleMaker:
    """Leaves name.srt next to the video: from the site if it gives them; if not, with Whisper."""

    def __init__(self, lang, notify, cancelled, model_name=WHISPER_MODEL):
        self.lang, self.notify, self.cancelled, self.model_name = lang, notify, cancelled, model_name

    def make(self, media, fetch):
        """fetch() asks the site for them."""
        target = media.with_name(media.stem + ".srt")
        try:
            fetch()
        except Exception as exc:  # no subtitles from the site: Whisper will make them
            self.notify("log", translate("warning") + str(exc)[-200:])
        if self.keep_site_file(media, target):
            self.notify("log", translate("subs_from_site", file=target.name))
            return
        cues = self.listen(media)
        if cues:
            write_srt(target, cues)
            self.notify("progress", 100)
            self.notify("log", translate("subs_ready", file=target.name))

    @staticmethod
    def keep_site_file(media, target):
        """Leaves only one of the files the site gave, called name.srt. False if there is none."""
        found = sorted(media.parent.glob(escape_glob(media.stem) + ".*.srt"))
        if not found:
            return False
        keep = target if target in found else found[0]
        for extra in found:
            if extra != keep:
                extra.unlink(missing_ok=True)
        if keep != target:
            keep.replace(target)
        return True

    def listen(self, media):
        """Lines made with AI in the chosen language, or None if there are none."""
        try:
            import faster_whisper  # noqa: F401
        except Exception:
            self.notify("log", translate("ai_missing"))
            return None
        self.notify("log", translate("subs_with_ai"))
        self.notify("status", translate("subs_ai_status"))
        self.notify("progress", 0)
        try:
            result = whisper.transcribe(media, self.notify, self.cancelled, self.model_name)
        except Exception as exc:
            self.notify("log", translate("subs_failed") + str(exc)[-300:])
            return None
        if result is None:
            return None
        spoken, cues = result
        if not cues:
            self.notify("log", translate("subs_no_speech"))
            return None
        return self.translate(cues) if spoken and spoken != self.lang else cues

    def translate(self, cues):
        """The same lines in the chosen language; if it fails, they stay as they were."""
        self.notify("status", translate("subs_translating"))
        self.notify("log", translate("subs_translating"))
        try:
            texts = translate_lines([text for _, _, text in cues], self.lang)
            return [(start, end, text) for (start, end, _), text in zip(cues, texts, strict=False)]
        except Exception as exc:
            self.notify("log", translate("subs_no_translation") + str(exc)[-200:])
            return cues
