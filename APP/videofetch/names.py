"""File names: which one each video gets and what happens when it is taken.

License: GPL-3.0-or-later (see LICENSE).
"""
import re
from contextlib import suppress

from .history import rename_history

MEDIA_EXT = "mp4|mkv|webm|mov|m4a|mp3|opus|ogg|wav|aac|flac"
FILE_RE = re.compile(
    rf"^(?P<stem>.+?)(?:\.f\d+(?:-\d+)?)?\.(?P<ext>{MEDIA_EXT})(?P<partial>(?:\.part|\.ytdl|\.temp)+)?$",
    re.IGNORECASE,
)

_WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def make_safe_stem(name):
    """Avoids Windows reserved device names and trailing dots or spaces."""
    name = str(name).rstrip(" .")
    if name.split(".")[0].strip().upper() in _WINDOWS_RESERVED:
        name = "_" + name
    return name or "video"


def _find_account(info):
    """Name of the account on social media, or None on other sites."""
    key = (info.get("extractor_key") or "").lower()
    if key.startswith("tiktok"):
        return info.get("uploader") or info.get("channel")
    if key.startswith("instagram"):
        match = re.match(r"(?:Video|Post|Reel) by (.+)", info.get("title") or "")
        return info.get("channel") or (match.group(1) if match else None)
    if key.startswith("twitter"):
        return info.get("uploader_id")
    if key.startswith(("facebook", "threads")):
        return info.get("uploader")
    return None


def choose_base_name(info):
    """YouTube and others: the video title. TikTok, Instagram and X: @username."""
    import yt_dlp
    account = _find_account(info)
    name = "@" + str(account).strip().lstrip("@") if account else (info.get("title") or info.get("id") or "video")
    return make_safe_stem(shorten_title(yt_dlp.utils.sanitize_filename(str(name), restricted=False)))


def shorten_title(name, limit=110):
    """Shortens long names at a whole word, without leaving stray punctuation at the end."""
    if len(name) > limit:
        cut = name[:limit]
        name = cut[:cut.rfind(" ")] if " " in cut[limit // 2:] else cut
    return name.rstrip(" .,;:-–—(¡¿[{").rstrip()


def clean_name(text):
    """Name typed by the user, without characters Windows does not allow."""
    import yt_dlp
    text = re.sub(r'[\\/:*?"<>|]+', "-", str(text)).strip()
    return make_safe_stem(yt_dlp.utils.sanitize_filename(text, restricted=False)[:120])


def escape_glob(text):
    return re.sub(r"([*?\[])", r"[\1]", text)


def _list_names_in_use(output, kind, reserved):
    """Returns the taken names and the finished files of that kind ("audio" or "video"):
    name -> [(path, where the name ends)]. The MP3 and the MP4 of a video can share a name."""
    occupied, finals = set(reserved), {}
    for path in output.iterdir() if output.exists() else ():
        match = FILE_RE.match(path.name)
        if not match:
            continue
        stem = match["stem"].casefold()
        same_kind = kind == ("audio" if match["ext"].lower() == "mp3" else "video")
        if match["partial"] or same_kind:
            occupied.add(stem)
        if same_kind and not match["partial"]:
            finals.setdefault(stem, []).append((path, match.end("stem")))
    return occupied, finals


def _rename_if_free(path, target):
    """Renames the file unless the new name is taken. Returns whether it did it."""
    if target.exists():
        return False
    try:
        path.rename(target)
    except OSError:
        return False
    return True


def _number_first(path, stem_end, renamed):
    """The existing "name" becomes "name_01", and its .srt subtitles follow it."""
    stem = path.name[:stem_end]
    target = path.with_name(stem + "_01" + path.name[stem_end:])
    if not _rename_if_free(path, target):
        return
    renamed[path] = target
    escaped = escape_glob(stem)
    for sub in [*path.parent.glob(escaped + ".srt"), *path.parent.glob(escaped + ".*.srt")]:
        _rename_if_free(sub, sub.with_name(stem + "_01" + sub.name[len(stem):]))


def _delete_leftover(path):
    """Deletes the file only if it is empty or half downloaded."""
    with suppress(OSError):
        if path.name.endswith((".part", ".ytdl", ".temp")) or path.stat().st_size == 0:
            path.unlink()


def choose_name(output, base, audio, reserved, renamed=None):
    """Returns a free name.

    First file with that name: "name". If another one arrives, the existing one becomes
    "name_01" and the new one is saved as "name_02", then "name_03"...
    If given, "renamed" receives the old and new path of the existing file.
    """
    occupied, finals = _list_names_in_use(output, "audio" if audio else "video", reserved)
    key = base.casefold()
    numbered = re.compile(re.escape(key) + r"_(\d+)$")
    numbers = [int(match.group(1)) for stem in occupied if (match := numbered.match(stem))]
    if key not in occupied and not numbers:
        return base
    if key in occupied:
        for path, stem_end in finals.get(key, []):
            _number_first(path, stem_end, {} if renamed is None else renamed)
        numbers.append(1)
    number = max(numbers) + 1
    while f"{key}_{number:02d}" in occupied:
        number += 1
    return f"{base}_{number:02d}"


class NameBook:
    """Remembers the name given to each video so a retry uses the same one."""

    def __init__(self):
        self.assigned = {}
        self.reserved = set()
        self.renamed = {}  # old path -> new path of files that gave up their name

    def get_name(self, info, output, audio=False, custom_name=None):
        """Name of that video: the one it already had or a new free one."""
        identity = (info.get("extractor_key"), info.get("id"))
        if identity not in self.assigned:
            base = clean_name(custom_name) if custom_name else choose_base_name(info)
            renamed = {}
            name = choose_name(output, base, audio, self.reserved, renamed)
            for old, new in renamed.items():
                rename_history(old, new)
            self.renamed.update(renamed)
            self.assigned[identity] = name
            self.reserved.add(name.casefold())
        return self.assigned[identity]

    def remove_leftovers(self, output):
        """Before retrying, deletes empty or partial leftovers from the failed attempt
        (e.g. "The downloaded file is empty"), so the retry starts clean."""
        for name in self.assigned.values():
            for path in output.glob(escape_glob(name) + ".*"):
                _delete_leftover(path)
