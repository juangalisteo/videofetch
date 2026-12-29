"""Downloading one link, trying again in other ways if the site refuses.

License: GPL-3.0-or-later (see LICENSE).
"""
from dataclasses import dataclass

from idiomas import translate

from .config import BROWSERS, YOUTUBE_DOWNLOAD_CLIENTS, YOUTUBE_FALLBACK_CLIENTS
from .editor_fix import EditorFix
from .links import is_social, is_youtube
from .names import NameBook
from .request import DownloadResult
from .subtitles import SubtitleMaker, fetch_site_subtitles
from .ytdlp import can_impersonate, make_options, make_recorder, make_step


def is_retryable_youtube_error(message):
    text = str(message).lower()
    return any(part in text for part in (
        "http error 429", "too many requests", "rate limit", "rate-limit",
        "sign in to confirm", "not a bot", "use --cookies", "cookies-from-browser",
        "cookies for the authentication", "cookie",
    ))


@dataclass(frozen=True)
class Attempt:
    """One way of downloading the link."""

    first: bool = False
    incognito: bool = False
    cookies: bool = False
    fallback_clients: bool = False


def plan_attempts(request):
    """1. Normal attempt.
    2. Social media: retry in incognito mode.
    3. If a browser was chosen: retry with your session (cookies) from that browser,
       for protected, age-restricted or members-only videos.
    4. YouTube: retry pretending to be other apps."""
    attempts = [Attempt(first=True)]
    if is_social(request.url):
        attempts.append(Attempt(incognito=True))
    if request.browser in BROWSERS:
        attempts.append(Attempt(cookies=True))
    if is_youtube(request.url):
        attempts.append(Attempt(fallback_clients=True))
    return attempts


class LinkDownload:
    """The download of one link. ``extra`` are options for yt-dlp, such as its logger."""

    def __init__(self, request, notify, cancelled, extra=None):
        self.request, self.notify, self.cancelled, self.extra = request, notify, cancelled, extra or {}
        self.names = NameBook()
        self.last_error = ""
        self.unsupported = False
        self.give_up = False  # stopped by the user or DRM: no more attempts

    def run(self):
        for attempt in plan_attempts(self.request):
            if self.give_up or self.cancelled():
                return DownloadResult(False)
            if not self.worth_trying(attempt):
                continue
            self.announce(attempt)
            if not attempt.first:
                self.names.remove_leftovers(self.request.output)
            files = self.try_attempt(attempt)
            if files is not None:
                return DownloadResult(True, files)
        if self.unsupported and not self.give_up:
            self.notify("log", translate("unsupported"))
        return DownloadResult(False)

    def try_attempt(self, attempt):
        """Returns the downloaded files, or None if it did not work."""
        try:
            return self.download_files(attempt)
        except Exception as exc:
            if self.cancelled():
                self.give_up = True
            else:
                self.explain(exc, attempt)
            return None

    def worth_trying(self, attempt):
        if attempt.cookies:
            return not self.unsupported
        if attempt.fallback_clients:
            return not self.last_error or is_retryable_youtube_error(self.last_error)
        return True

    def announce(self, attempt):
        if attempt.incognito:
            self.notify("incognito", translate("retry_incognito"))
            if not can_impersonate():
                self.notify("log", translate("tip_update"))
        elif attempt.fallback_clients:
            self.notify("incognito", translate("retry_youtube_clients"))
        elif attempt.cookies:
            self.notify("incognito", translate("retry_cookies", browser=BROWSERS[self.request.browser]))

    def build_options(self, attempt):
        clients = None
        if is_youtube(self.request.url):
            clients = YOUTUBE_FALLBACK_CLIENTS if attempt.fallback_clients else YOUTUBE_DOWNLOAD_CLIENTS
        options = make_options(self.request, self.names, attempt.incognito, clients)
        if attempt.cookies:
            options["cookiesfrombrowser"] = (self.request.browser,)
        return {**options, **self.extra}

    def download_files(self, attempt):
        """Returns the downloaded files, or None if yt-dlp says it did not work."""
        import yt_dlp
        options = self.build_options(attempt)
        recorded = []
        with yt_dlp.YoutubeDL(options) as downloader:
            if not self.request.audio:
                fix = EditorFix(self.notify, self.request.quality, self.cancelled)
                downloader.add_post_processor(make_step(downloader, fix), when="post_process")
            downloader.add_post_processor(make_step(downloader, make_recorder(recorded)), when="after_move")
            if downloader.download([self.request.url]):
                return None
            # In a playlist, a later video may have renamed an earlier one.
            recorded = [(self.names.renamed.get(media, media), page) for media, page in recorded]
            if self.request.subtitles:
                self.add_subtitles(recorded, options)
            if attempt.fallback_clients:
                self.notify("log", translate("youtube_fallback_used"))
        return [media for media, _ in recorded]

    def add_subtitles(self, recorded, options):
        lang = self.request.subtitles
        maker = SubtitleMaker(lang, self.notify, self.cancelled, self.request.subtitle_model)
        pages = {}
        for media, page in recorded:
            pages.setdefault(media, page or self.request.url)
        for media, page in pages.items():
            if self.cancelled():
                break
            maker.make(media, lambda media=media, page=page: fetch_site_subtitles(page, media, lang, options))

    def explain(self, exc, attempt):
        """Keeps the reason of the failure and tells the user what yt-dlp has not said."""
        import yt_dlp
        message = self.last_error = str(exc)
        if "Unsupported URL" in message:
            self.unsupported = True
        if "DRM" in message:
            self.give_up = True
            self.notify("log", translate("drm"))
        elif attempt.cookies and self.request.browser == "chrome" and (
                "DPAPI" in message or any(word in message.lower() for word in ("cookie", "decrypt"))):
            self.notify("log", translate("chrome_locked", browser=BROWSERS[self.request.browser]))
        elif not isinstance(exc, yt_dlp.utils.DownloadError):
            self.notify("log", message)


def download(request, notify=lambda kind, text="": None, cancelled=lambda: False, extra=None):
    """Downloads one link. Returns a DownloadResult."""
    return LinkDownload(request, notify, cancelled, extra).run()
