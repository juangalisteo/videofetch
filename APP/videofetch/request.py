"""What to download and how: everything the user chose for one link.

License: GPL-3.0-or-later (see LICENSE).
"""
from dataclasses import dataclass, field
from pathlib import Path

from .config import WHISPER_MODEL


@dataclass(frozen=True)
class DownloadRequest:
    """One link with its options.

    browser: browser whose session (cookies) is used if the site asks for it (see config.BROWSERS).
    subtitles: "es" or "en" to leave name.srt next to the video, or None.
    playlist: download every entry of a playlist instead of only one video.
    """

    url: str
    output: Path
    quality: str = "original"
    audio: bool = False
    custom_name: str | None = None
    browser: str | None = None
    playlist: bool = False
    subtitles: str | None = None
    subtitle_model: str = WHISPER_MODEL


@dataclass
class DownloadResult:
    """How it ended and the files it left."""

    ok: bool
    files: list = field(default_factory=list)
