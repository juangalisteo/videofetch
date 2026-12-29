"""Everything that talks the language of yt-dlp: its options and its steps after a download.

yt-dlp is imported inside the functions because it may not be installed yet.

License: GPL-3.0-or-later (see LICENSE).
"""
from pathlib import Path

from .config import SHORT_SIDES
from .ffmpeg import find_tool
from .names import NameBook


def can_impersonate():
    try:
        import curl_cffi  # noqa: F401
        return True
    except Exception:
        return False


def _make_audio_options():
    """MP3 with the video thumbnail as cover art."""
    return {
        "writethumbnail": True,
        "postprocessors": [
            {"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"},
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "0"},
            {"key": "FFmpegMetadata", "add_metadata": True},
            {"key": "EmbedThumbnail", "already_have_thumbnail": False},
        ],
    }


def _make_tool_options():
    options = {}
    ffmpeg = find_tool("ffmpeg")
    if ffmpeg:
        options["ffmpeg_location"] = str(Path(ffmpeg).parent)
    if find_tool("node"):
        options["js_runtimes"] = {"node": {}}
    return options


def _make_incognito_options():
    """ "Incognito mode": no cache or stored cookies and, if curl_cffi is installed,
    acting like a normal Chrome browser."""
    options = {"cachedir": False, "sleep_interval_requests": 1}
    if can_impersonate():
        from yt_dlp.networking.impersonate import ImpersonateTarget
        options["impersonate"] = ImpersonateTarget.from_str("chrome")
    return options


def make_options(request, names=None, incognito=False, youtube_clients=None):
    """Options of yt-dlp for that request."""
    names = names or NameBook()

    def assign_name(info, *, incomplete=False):
        if not incomplete and info.get("_type") not in ("playlist", "multi_video"):
            info["videofetch_name"] = names.get_name(info, request.output, request.audio, request.custom_name)

    # Quality is chosen by the short side of the picture, so it works the same for
    # horizontal (YouTube: 1280x720) and vertical videos (TikTok, Instagram: 720x1280).
    # "res:720" = the largest up to 720p; if the video has nothing that small,
    # the lowest quality available (it never fails for lack of a format).
    resolution = f"res:{request.quality}" if request.quality in SHORT_SIDES else "res"
    options = {
        "format": "ba/b" if request.audio else "bv*+ba/b",
        # First the highest allowed resolution (720p, 1080p or the maximum) and, if tied,
        # H.264 + AAC (editor friendly). Resolution always wins.
        # If another format arrives, it is converted to H.264 + AAC at the end (see editor_fix.py).
        "format_sort": ["acodec:aac"] if request.audio else [resolution, "fps", "vcodec:h264", "acodec:aac"],
        "postprocessor_args": {"merger": ["-movflags", "+faststart"]},
        "outtmpl": str(request.output / "%(videofetch_name)s.%(ext)s"),
        "match_filter": assign_name,
        "windowsfilenames": True,
        "merge_output_format": "mp4",
        "noplaylist": not request.playlist,
        "continuedl": True,
        "retries": 3,
        "fragment_retries": 3,
        "socket_timeout": 30,
        "concurrent_fragment_downloads": 4,
        # Check the actual destination file instead of a permanent ID archive:
        # deleting a video must allow downloading it again.
        "overwrites": False,
        "remote_components": ["ejs:github"],
        **_make_tool_options(),
    }
    if request.audio:
        options.update(_make_audio_options())
    if youtube_clients:
        options["extractor_args"] = {"youtube": {"player_client": list(youtube_clients)}}
    if incognito:
        options.update(_make_incognito_options())
    return options


def make_step(downloader, action):
    """A step after the download: yt-dlp calls action(info) with the data of each file."""
    from yt_dlp.postprocessor.common import PostProcessor

    class Step(PostProcessor):
        def run(self, info):
            action(info)
            return [], info

    return Step(downloader)


def make_recorder(files):
    """Remembers the final path and page URL of each downloaded file (after conversions and moves)."""
    def record(info):
        if info.get("filepath"):
            files.append((Path(info["filepath"]), info.get("webpage_url") or info.get("original_url")))
    return record
