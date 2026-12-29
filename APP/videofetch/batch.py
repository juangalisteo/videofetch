"""Downloading a list of links in the background, telling the window how it goes.

License: GPL-3.0-or-later (see LICENSE).
"""
import time
from dataclasses import dataclass, field

from idiomas import translate

from .downloader import download
from .history import add_history


@dataclass
class BatchResult:
    completed: int = 0
    failures: int = 0
    stopped: bool = False
    failed: list = field(default_factory=list)  # links that did not work


class _Logger:
    """Receives the messages of yt-dlp."""

    def __init__(self, put):
        self.put = put

    def debug(self, message):
        if not message.startswith("[debug]"):
            self.put("log", message)

    def warning(self, message):
        self.put("log", translate("warning") + message)

    def error(self, message):
        self.put("log", message)


class BatchDownload:
    """put(kind, value) sends each piece of news to the window."""

    def __init__(self, requests, put, cancelled):
        self.requests, self.put, self.cancelled = requests, put, cancelled
        self.audio = False
        self.result = BatchResult()
        self.pending = None  # link being downloaded
        self.last_progress_at = 0.0

    def run(self):
        try:
            for index, request in enumerate(self.requests, 1):
                if self.cancelled():
                    break
                self._download_one(index, request)
        except Exception as exc:
            self.result.failures += 1
            if self.pending:
                self.result.failed.append(self.pending)
            self.put("log", str(exc))
        finally:
            self.result.stopped = self.cancelled()
            self.put("done", self.result)

    def _download_one(self, index, request):
        self.pending, self.audio = request.url, request.audio
        self.put("status", translate("downloading", index=index, count=len(self.requests)))
        self.restart_progress()
        done = download(request, self.notify, self.cancelled, self.make_ytdlp_options())
        if self.cancelled():
            return
        if done.ok:
            self.result.completed += 1
            add_history(done.files, request.url)
        else:
            self.result.failures += 1
            self.result.failed.append(request.url)
        self.pending = None

    def make_ytdlp_options(self):
        return {"logger": _Logger(self.put), "progress_hooks": [self.on_progress], "noprogress": True, "quiet": True}

    def restart_progress(self):
        self.put("progress", 0)
        self.put("stats", (None, None))

    def on_progress(self, data):
        """yt-dlp calls it many times a second; the window hears about it ten at most."""
        if self.cancelled():
            import yt_dlp
            raise yt_dlp.utils.DownloadError(translate("stopped_by_user"))
        if data["status"] == "downloading":
            now = time.monotonic()
            if now - self.last_progress_at < 0.1:
                return
            self.last_progress_at = now
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            if total:
                self.put("progress", min(100, data.get("downloaded_bytes", 0) / total * 100))
            self.put("stats", (data.get("speed"), data.get("eta")))
        elif data["status"] == "finished":
            self.last_progress_at = 0.0
            self.put("stats", (None, None))
            self.put("status", translate("to_mp3") if self.audio else translate("merging"))

    def notify(self, kind, text=""):
        """News from the download itself (see downloader.py)."""
        if kind in ("status", "progress"):
            self.put(kind, text)
        elif kind == "note":
            self.put("note", text)
            self.put("log", translate("quality_log") + text)
        elif kind == "incognito":
            self.put("status", text)
            self.put("log", "— " + text)
            self.restart_progress()
        else:
            self.put("log", text)
