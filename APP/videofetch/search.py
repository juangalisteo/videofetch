"""Searching videos on YouTube.

License: GPL-3.0-or-later (see LICENSE).
"""
import re
import urllib.request

from .texts import format_clock

RESULTS = 12
MAX_THUMBNAIL = 2_000_000


def _download_thumbnail(video_id):
    """Small picture of the video, or None."""
    request = urllib.request.Request(f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg",
                                     headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            data = response.read(MAX_THUMBNAIL + 1)
    except Exception:
        return None
    return data if len(data) <= MAX_THUMBNAIL else None


def _parse_entry(entry):
    """What the window shows of a video, or None if yt-dlp's data is not valid."""
    video_id = entry.get("id")
    title = (entry.get("title") or "").strip()
    if not isinstance(video_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id) or not title:
        return None
    return {
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "title": title,
        "channel": (entry.get("channel") or entry.get("uploader") or "").strip(),
        "duration": format_clock(entry.get("duration")),
        "thumbnail": _download_thumbnail(video_id),
    }


def search_videos(query):
    import yt_dlp
    options = {"quiet": True, "no_warnings": True, "extract_flat": True, "playlistend": RESULTS,
               "skip_download": True, "socket_timeout": 15}
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(f"ytsearch{RESULTS}:{query}", download=False)
    results = [_parse_entry(entry) for entry in (info or {}).get("entries") or []]
    return [result for result in results if result]
