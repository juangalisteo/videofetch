"""VideoFetch · download logic (also console mode).

Portable launcher: paths come from this file, never from the folder it is started from.

Project:   VideoFetch v2.1.4
Authors:   Juan Bautista Galisteo Marqués (@juangalisteo)
           Juan Manuel Casado Triguero (@juanmacasado)
License:   GPL-3.0-or-later (see LICENSE)
Copyright (C) 2026 Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero.
This program is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License, version 3 or (at your option) any later version.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

# Layout: VIDEOFETCH\APP (this file), VIDEOFETCH\SISTEMA (internal parts)
# and VIDEOFETCH\DOWNLOADS (the videos). Paths do not depend on where the folder is.
# When packed with PyInstaller, writable data lives beside VideoFetch.exe and
# bundled tools (ffmpeg, ffprobe, node) live in the bundle's tools folder.
FROZEN = bool(getattr(sys, "frozen", False))
_TOOLS = None
if FROZEN:
    ROOT = Path(sys.executable).resolve().parent
    APP = ROOT / "APP"
    APP.mkdir(parents=True, exist_ok=True)
    LIB = ROOT / "SISTEMA"
    DOWNLOADS = ROOT / "DOWNLOADS"
    _BUNDLE = Path(getattr(sys, "_MEIPASS", ROOT))
    _TOOLS = _BUNDLE / "tools"
    if _TOOLS.is_dir():
        os.environ["PATH"] = str(_TOOLS) + os.pathsep + os.environ.get("PATH", "")
    for _entry in (str(LIB), str(APP)):
        if _entry not in sys.path:
            sys.path.insert(0, _entry)
else:
    APP = Path(__file__).resolve().parent
    ROOT = APP.parent
    LIB = ROOT / "SISTEMA"
    DOWNLOADS = ROOT / "DOWNLOADS"


def tool_path(name):
    """Absolute path of a bundled or PATH tool, or None if it is not available."""
    if _TOOLS is not None:
        suffix = ".exe" if os.name == "nt" else ""
        candidate = _TOOLS / f"{name}{suffix}"
        if candidate.is_file():
            return str(candidate)
    return shutil.which(name)


def prepare_destination(value=None):
    """Returns a folder for downloads, creating it if needed. Raises OSError if unusable."""
    path = Path(value).expanduser() if value else DOWNLOADS
    path.mkdir(parents=True, exist_ok=True)
    if not path.is_dir():
        raise OSError(f"Not a folder: {path}")
    return path


def normalize_link(text):
    """Returns the link with a lowercase http(s) scheme, or None if it is not a full link."""
    text = str(text).strip()
    if len(text) > 2048 or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in text):
        return None
    match = re.match(r"^(https?://)", text, re.IGNORECASE)
    if not match:
        return None
    return match.group(1).lower() + text[match.end():]


HISTORY_FILE = APP / "videofetch_historial.json"
HISTORY_LIMIT = 50


def load_history(path=None):
    """Returns saved downloads (newest first). Missing or invalid file gives []."""
    path = Path(path) if path else HISTORY_FILE
    try:
        if path.stat().st_size > 2_000_000:
            return []
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    entries = []
    for item in data:
        if isinstance(item, dict) and item.get("file"):
            entries.append({"file": str(item["file"]), "url": str(item.get("url") or ""),
                            "time": str(item.get("time") or "")})
    return entries[:HISTORY_LIMIT]


def save_history(entries, path=None):
    """Saves the download history safely."""
    import tempfile
    path = Path(path) if path else HISTORY_FILE
    temp_name = None
    try:
        fd, temp_name = tempfile.mkstemp(prefix=".history-", suffix=".tmp", dir=str(path.parent))
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(entries[:HISTORY_LIMIT], file, ensure_ascii=False, indent=2)
        os.replace(temp_name, path)
        temp_name = None
    except OSError:
        pass
    finally:
        if temp_name:
            try:
                os.unlink(temp_name)
            except OSError:
                pass


def add_history(files, url="", time=None, path=None):
    """Adds downloaded files to the history (newest first), removing duplicates."""
    if not files:
        return load_history(path)
    import datetime
    stamp = time or datetime.datetime.now().isoformat(timespec="seconds")
    new_files = [str(Path(item)) for item in files]
    current = [entry for entry in load_history(path) if entry.get("file") not in set(new_files)]
    entries = [{"file": item, "url": url or "", "time": stamp} for item in new_files] + current
    entries = entries[:HISTORY_LIMIT]
    save_history(entries, path)
    return entries


def remove_history(file, path=None):
    """Removes one file from the history and returns the remaining entries."""
    entries = [entry for entry in load_history(path) if entry.get("file") != str(file)]
    save_history(entries, path)
    return entries


def rename_history(old, new, path=None):
    """Updates the history after a downloaded file gets a new name."""
    def key(file):
        return os.path.normcase(os.path.abspath(file))

    old_key, new_key = key(old), key(new)
    entries = load_history(path)
    if not any(key(entry["file"]) == old_key for entry in entries):
        return entries
    entries = [entry for entry in entries if key(entry["file"]) != new_key]
    for entry in entries:
        if key(entry["file"]) == old_key:
            entry["file"] = str(new)
    save_history(entries, path)
    return entries


def clear_history(path=None):
    """Clears the whole download history."""
    save_history([], path)
    return []
# Windows source installs keep their wheels in SISTEMA; frozen builds bundle them.
# On Linux tests run against the system Python packages.
if FROZEN or sys.platform == "win32":
    sys.path.insert(0, str(ROOT))  # in case the folder has not been reorganised yet
    sys.path.insert(0, str(LIB))
    sys.path.insert(0, str(APP))
else:
    sys.path.insert(0, str(APP))
from idiomas import t, set_language, get_language, LANGUAGES  # noqa: E402  (texts in Spanish and English)

# Social media: named as @username and, if they fail, retried in "incognito mode".
SOCIAL_DOMAINS = ("tiktok.com", "instagram.com", "x.com", "twitter.com", "facebook.com", "fb.watch", "threads.net")

MEDIA_EXT = "mp4|mkv|webm|mov|m4a|mp3|opus|ogg|wav|aac|flac"
FILE_RE = re.compile(
    rf"^(?P<stem>.+?)(?:\.f\d+(?:-\d+)?)?\.(?P<ext>{MEDIA_EXT})(?P<partial>(?:\.part|\.ytdl|\.temp)+)?$",
    re.IGNORECASE,
)


def section(title):
    print("\n" + "=" * 68)
    print("  " + title)
    print("=" * 68)


def collect_urls():
    section(t("c_step2"))
    print(t("c_paste"))
    print(t("c_more"))
    print(t("c_finish"))
    print(t("c_exit"))
    urls = []
    while True:
        label = t("c_link", n=len(urls) + 1)
        if urls:
            label += t("c_enter_download", n=len(urls))
        url = input(label + ": ").strip()
        if url.lower() in ("salir", "exit"):
            return []
        if not url:
            return urls
        url = normalize_link(url)
        if not url:
            print(t("c_invalid_link"))
            continue
        if url in urls:
            print(t("c_duplicate"))
            continue
        urls.append(url)
        print(t("c_added", n=len(urls)))
        print(t("c_another"))


# ── File names ────────────────────────────────────────────────────────────
def is_social(url):
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        return False
    return any(host == domain or host.endswith("." + domain) for domain in SOCIAL_DOMAINS)


YOUTUBE_HOSTS = ("youtube.com", "youtu.be", "youtube-nocookie.com")
YOUTUBE_DOWNLOAD_CLIENTS = ("default", "ios_producer")
YOUTUBE_FALLBACK_CLIENTS = ("web_embedded", "ios_producer", "tv", "mweb")


def is_youtube(url):
    try:
        host = (urlparse(url).hostname or "").lower().removeprefix("www.").removeprefix("m.")
    except ValueError:
        return False
    return any(host == domain or host.endswith("." + domain) for domain in YOUTUBE_HOSTS)


def is_retryable_youtube_error(message):
    text = str(message).lower()
    return any(part in text for part in (
        "http error 429", "too many requests", "rate limit", "rate-limit",
        "sign in to confirm", "not a bot", "use --cookies", "cookies-from-browser",
        "cookies for the authentication", "cookie",
    ))


_WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def safe_stem(name):
    """Avoids Windows reserved device names and trailing dots or spaces."""
    name = str(name).rstrip(" .")
    if name.split(".")[0].strip().upper() in _WINDOWS_RESERVED:
        name = "_" + name
    return name or "video"


def base_name(info):
    """YouTube and others: the video title. TikTok, Instagram and X: @username."""
    import yt_dlp

    key = (info.get("extractor_key") or "").lower()
    handle = None
    if key.startswith("tiktok"):
        handle = info.get("uploader") or info.get("channel")
    elif key.startswith("instagram"):
        handle = info.get("channel")
        if not handle:
            match = re.match(r"(?:Video|Post|Reel) by (.+)", info.get("title") or "")
            handle = match.group(1) if match else None
    elif key.startswith("twitter"):
        handle = info.get("uploader_id")
    elif key.startswith(("facebook", "threads")):
        handle = info.get("uploader")
    name = "@" + str(handle).strip().lstrip("@") if handle else (info.get("title") or info.get("id") or "video")
    name = shorten(yt_dlp.utils.sanitize_filename(str(name), restricted=False))
    return safe_stem(name)


def shorten(name, limit=110):
    """Shortens long names at a whole word, without leaving stray punctuation at the end."""
    if len(name) > limit:
        cut = name[:limit]
        name = cut[:cut.rfind(" ")] if " " in cut[limit // 2:] else cut
    return name.rstrip(" .,;:-–—(¡¿[{").rstrip()


def clean_name(text):
    """Name typed by the user, without characters Windows does not allow."""
    import yt_dlp
    text = re.sub(r'[\\/:*?"<>|]+', "-", str(text)).strip()
    return safe_stem(yt_dlp.utils.sanitize_filename(text, restricted=False)[:120])


def choose_name(output, base, audio, reserved, renamed=None):
    """Returns a free name.

    First file with that name: "name". If another one arrives, the existing one becomes
    "name_01" and the new one is saved as "name_02", then "name_03"...
    The MP3 and the MP4 of the same video can share a name.
    If given, "renamed" receives the old and new path of the existing file.
    """
    want = "audio" if audio else "video"
    occupied = set(reserved)
    finals = {}
    if output.exists():
        for path in output.iterdir():
            match = FILE_RE.match(path.name)
            if not match:
                continue
            stem = match["stem"].casefold()
            kind = "audio" if match["ext"].lower() == "mp3" else "video"
            if match["partial"] or kind == want:
                occupied.add(stem)
            if not match["partial"] and kind == want:
                finals.setdefault(stem, []).append((path, match.end("stem")))
    key = base.casefold()
    numbered = re.compile(re.escape(key) + r"_(\d+)$")
    numbers = [int(m.group(1)) for stem in occupied if (m := numbered.match(stem))]
    if key not in occupied and not numbers:
        return base
    if key in occupied:
        for path, stem_end in finals.get(key, []):
            target = path.with_name(path.name[:stem_end] + "_01" + path.name[stem_end:])
            if not target.exists():
                try:
                    path.rename(target)
                except OSError:
                    continue
                if renamed is not None:
                    renamed[path] = target
                # Its .srt subtitles (name.srt) follow it: name_01.srt
                old_stem = path.name[:stem_end]
                subs = list(output.glob(glob_escape(old_stem) + ".srt"))
                subs += list(output.glob(glob_escape(old_stem) + ".*.srt"))
                for sub in subs:
                    sub_target = sub.with_name(old_stem + "_01" + sub.name[len(old_stem):])
                    if sub_target.exists():
                        continue
                    try:
                        sub.rename(sub_target)
                    except OSError:
                        pass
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


# ── Download options ──────────────────────────────────────────────────────
def impersonation_available():
    try:
        import curl_cffi  # noqa: F401
        return True
    except Exception:
        return False


SUB_CODES = {"es": ["es", "es-.*", "spa.*"], "en": ["en", "en-.*", "eng.*"]}


def make_options(output, quality, audio=False, names=None, incognito=False, custom_name=None,
                 playlist=False, youtube_clients=None):
    names = names or NameBook()

    def assign_name(info, *, incomplete=False):
        if incomplete or info.get("_type") in ("playlist", "multi_video"):
            return None
        identity = (info.get("extractor_key"), info.get("id"))
        if identity not in names.assigned:
            base = clean_name(custom_name) if custom_name else base_name(info)
            renamed = {}
            name = choose_name(output, base, audio, names.reserved, renamed)
            for old, new in renamed.items():
                rename_history(old, new)
            names.renamed.update(renamed)
            names.assigned[identity] = name
            names.reserved.add(name.casefold())
        info["videofetch_name"] = names.assigned[identity]
        return None

    # Quality is chosen by the short side of the picture, so it works the same for
    # horizontal (YouTube: 1280x720) and vertical videos (TikTok, Instagram: 720x1280).
    # "res:720" = the largest up to 720p; if the video has nothing that small,
    # the lowest quality available (it never fails for lack of a format).
    formats = "ba/b" if audio else "bv*+ba/b"
    resolution = {"720": "res:720", "1080": "res:1080"}.get(quality, "res")
    options = {
        "format": formats,
        # First the highest allowed resolution (720p, 1080p or the maximum) and, if tied,
        # H.264 + AAC (editor friendly). Resolution always wins.
        # If another format arrives, it is converted to H.264 + AAC at the end (see make_editor_fix).
        "format_sort": ["acodec:aac"] if audio else [resolution, "fps", "vcodec:h264", "acodec:aac"],
        "postprocessor_args": {"merger": ["-movflags", "+faststart"]},
        "outtmpl": str(output / "%(videofetch_name)s.%(ext)s"),
        "match_filter": assign_name,
        "windowsfilenames": True,
        "merge_output_format": "mp4",
        "noplaylist": not playlist,
        "continuedl": True,
        "retries": 3,
        "fragment_retries": 3,
        "socket_timeout": 30,
        "concurrent_fragment_downloads": 4,
        # Check the actual destination file instead of a permanent ID archive:
        # deleting a video must allow downloading it again.
        "overwrites": False,
        "remote_components": ["ejs:github"],
    }

    if audio:
        # MP3 with the video thumbnail as cover art.
        options["writethumbnail"] = True
        options["postprocessors"] = [
            {"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"},
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "0"},
            {"key": "FFmpegMetadata", "add_metadata": True},
            {"key": "EmbedThumbnail", "already_have_thumbnail": False},
        ]
    if youtube_clients:
        options["extractor_args"] = {"youtube": {"player_client": list(youtube_clients)}}
    ffmpeg = tool_path("ffmpeg")
    if ffmpeg:
        options["ffmpeg_location"] = str(Path(ffmpeg).parent)
    if tool_path("node"):
        options["js_runtimes"] = {"node": {}}
    if incognito:
        # "Incognito mode": no cache or stored cookies and, if curl_cffi is installed,
        # acting like a normal Chrome browser.
        options["cachedir"] = False
        options["sleep_interval_requests"] = 1
        if impersonation_available():
            from yt_dlp.networking.impersonate import ImpersonateTarget
            options["impersonate"] = ImpersonateTarget.from_str("chrome")
    return options


def probe_info(path):
    """Codecs, number of audio tracks and resolution of the file."""
    import json
    result = subprocess.run(
        [tool_path("ffprobe") or "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height", "-of", "json",
         str(path)], capture_output=True, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    streams = json.loads(result.stdout or "{}").get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video"]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    first = videos[0] if videos else {}
    return {"video": first.get("codec_name"), "sound": audios[0].get("codec_name") if audios else None,
            "audios": len(audios), "width": first.get("width") or 0, "height": first.get("height") or 0}


VIDEO_ENCODERS = [
    # NVIDIA, Intel or AMD graphics card (much faster); otherwise, the CPU.
    ("h264_nvenc", ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-pix_fmt", "yuv420p"]),
    ("h264_qsv", ["-c:v", "h264_qsv", "-global_quality", "20", "-pix_fmt", "nv12"]),
    ("h264_amf", ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "18", "-qp_p", "20", "-pix_fmt", "yuv420p"]),
    ("libx264", ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p"]),
]
_available_encoders = None


def video_encoders():
    global _available_encoders
    if _available_encoders is None:
        listing = subprocess.run([tool_path("ffmpeg") or "ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        _available_encoders = [(name, args) for name, args in VIDEO_ENCODERS if f" {name} " in listing]
    return _available_encoders


def media_duration(path):
    result = subprocess.run([tool_path("ffprobe") or "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                            capture_output=True, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 0.0


def stop_process(process):
    """Stops a subprocess safely and waits for it."""
    try:
        if process.poll() is None:
            process.kill()
    except OSError:
        pass
    process.wait()


def run_ffmpeg(command, duration, notify, cancelled=None):
    """Runs FFmpeg reporting the percentage. Returns (ok, error message).
    If cancelled() becomes true, FFmpeg is stopped and the result is not ok."""
    import tempfile
    # Errors go to a temporary file: a full stderr pipe could freeze FFmpeg on long videos.
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as errors:
        process = subprocess.Popen(command + ["-progress", "pipe:1", "-nostats"], stdout=subprocess.PIPE,
                                   stderr=errors, text=True,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        stopped = False
        try:
            for line in process.stdout:
                if cancelled and cancelled():
                    stopped = True
                    break
                if line.startswith("out_time_us=") and duration:
                    try:
                        notify("progress", min(99.0, int(line.split("=", 1)[1]) / 1_000_000 / duration * 100))
                    except ValueError:
                        pass
        finally:
            # Stop FFmpeg on cancel and also on Ctrl+C or any read error.
            stop_process(process)
            code = process.returncode
        errors.seek(0)
        error = errors.read()
    return code == 0 and not stopped, error


def make_editor_fix(downloader, notify, quality="original", cancelled=None):
    """Last step: if the MP4 is not H.264 + AAC, converts it so video editors can read it."""
    from yt_dlp.postprocessor.common import PostProcessor

    class EditorCompat(PostProcessor):
        def run(self, info):
            path = info.get("filepath")
            if not path or not tool_path("ffprobe"):
                return [], info
            if cancelled and cancelled():
                return [], info
            path = Path(path)
            details = probe_info(path)
            video, sound = details["video"], details["sound"]
            if not video:
                return [], info
            self.report(info, details)
            # If the site only offered more quality than requested (e.g. a reel only in 1080p
            # when you chose 720p), it is scaled down so it takes the space you expect.
            wanted = {"720": 720, "1080": 1080}.get(quality)
            short = min(details["width"], details["height"])
            scale = []
            if wanted and short > wanted * 1.05:
                size = f"-2:{wanted}" if details["width"] >= details["height"] else f"{wanted}:-2"
                scale = ["-vf", f"scale={size}"]
                notify("log", t("reduced", short=short, wanted=wanted))
            fix_video = video != "h264" or bool(scale)
            fix_audio = sound not in (None, "aac")
            extra_audio = details["audios"] > 1
            is_mp4 = path.suffix.lower() == ".mp4"
            if is_mp4 and not fix_video and not fix_audio and not extra_audio:
                return [], info
            if extra_audio and not fix_video and not fix_audio and is_mp4:
                # Several audio tracks confuse editors: only the main one is kept.
                notify("log", t("audio_tracks", n=details["audios"]))
            notify("status", t("converting_status"))
            notify("log", t("converting_log", ext=path.suffix[1:], video=video, sound=sound or t("no_audio")))
            notify("progress", 0)
            target = path.with_suffix(".mp4")
            temporary = temp_output(target, ".mp4")
            duration = media_duration(path)
            encoders = video_encoders() if fix_video else [("copy", ["-c:v", "copy"])]
            ok, error = False, ""
            for name, video_args in encoders:
                if cancelled and cancelled():
                    break
                command = [tool_path("ffmpeg") or "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(path),
                           "-map", "0:v:0", "-map", "0:a:0?", *scale, *video_args]
                command += ["-c:a", "aac", "-b:a", "192k"] if fix_audio else ["-c:a", "copy"]
                command += ["-movflags", "+faststart", str(temporary)]
                ok, error = run_ffmpeg(command, duration, notify, cancelled)
                if ok:
                    if fix_video:
                        notify("log", t("converted_with", name=name))
                    break
                temporary.unlink(missing_ok=True)
                if cancelled and cancelled():
                    break
            if cancelled and cancelled():
                temporary.unlink(missing_ok=True)
                return [], info
            if not ok:
                temporary.unlink(missing_ok=True)
                notify("log", t("convert_failed") + error.strip()[-300:])
                return [], info
            temporary.replace(target)
            if target != path:
                path.unlink(missing_ok=True)
                info["filepath"] = str(target)
                info["ext"] = "mp4"
            notify("progress", 100)
            return [], info

        def report(self, info, details):
            """Reports the real quality obtained and whether the site offers nothing better."""
            short = min(details["width"], details["height"]) or max(details["width"], details["height"])
            if not short:
                return
            notify("log", t("resolution", w=details["width"], h=details["height"], short=short))
            offered = [min(f.get("width") or 0, f.get("height") or 0) or (f.get("height") or 0)
                       for f in info.get("formats") or [] if (f.get("vcodec") or "none") != "none"]
            best = max(offered, default=0)
            wanted = {"720": 720, "1080": 1080}.get(quality, 100000)
            if short < min(wanted, 720) and (not best or best <= short):
                notify("note", t("max_offered", short=short))

    return EditorCompat(downloader)


# ── Subtitles: from the site or created with AI (Whisper) ─────────────────
# ── Reduce size (compress a video already on the computer) ─────────────
# Two modes. "compatible" = H.264 (every editor and player reads it).
# "max" = H.265 / HEVC (about half the size of H.264 for the same look, but some
# editors and old phones do not read it). Graphics card first, then the CPU.
# Each encoder may appear twice: first with extra quality options and then plain,
# in case an older card or driver does not accept the extras.
# The quality values keep the picture visually the same; a top bitrate (see
# reduce_targets) makes sure the file really gets smaller.
REDUCE_ENCODERS = {
    "compatible": [
        ("h264_nvenc", ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "25",
                        "-b:v", "0", "-spatial-aq", "1", "-temporal-aq", "1", "-rc-lookahead", "32",
                        "-pix_fmt", "yuv420p"]),
        ("h264_nvenc", ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "25", "-b:v", "0",
                        "-pix_fmt", "yuv420p"]),
        ("h264_qsv", ["-c:v", "h264_qsv", "-preset", "slower", "-global_quality", "25", "-look_ahead", "1",
                      "-pix_fmt", "nv12"]),
        ("h264_qsv", ["-c:v", "h264_qsv", "-global_quality", "25", "-pix_fmt", "nv12"]),
        ("h264_amf", ["-c:v", "h264_amf", "-quality", "quality", "-rc", "qvbr", "-qvbr_quality_level", "24",
                      "-pix_fmt", "yuv420p"]),
        ("h264_amf", ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "23", "-qp_p", "25",
                      "-pix_fmt", "yuv420p"]),
        ("libx264", ["-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p"]),
    ],
    "max": [
        ("hevc_nvenc", ["-c:v", "hevc_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "28",
                        "-b:v", "0", "-spatial-aq", "1", "-temporal-aq", "1", "-rc-lookahead", "32",
                        "-pix_fmt", "yuv420p", "-tag:v", "hvc1"]),
        ("hevc_nvenc", ["-c:v", "hevc_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "28", "-b:v", "0",
                        "-pix_fmt", "yuv420p", "-tag:v", "hvc1"]),
        ("hevc_qsv", ["-c:v", "hevc_qsv", "-preset", "slower", "-global_quality", "27", "-look_ahead", "1",
                      "-pix_fmt", "nv12", "-tag:v", "hvc1"]),
        ("hevc_qsv", ["-c:v", "hevc_qsv", "-global_quality", "27", "-pix_fmt", "nv12", "-tag:v", "hvc1"]),
        ("hevc_amf", ["-c:v", "hevc_amf", "-quality", "quality", "-rc", "qvbr", "-qvbr_quality_level", "26",
                      "-pix_fmt", "yuv420p", "-tag:v", "hvc1"]),
        ("hevc_amf", ["-c:v", "hevc_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "26", "-qp_p", "28",
                      "-pix_fmt", "yuv420p", "-tag:v", "hvc1"]),
        ("libx265", ["-c:v", "libx265", "-crf", "26", "-preset", "medium", "-pix_fmt", "yuv420p",
                     "-tag:v", "hvc1", "-x265-params", "log-level=error"]),
    ],
}
# Video kbit/s that looks the same as a good original, by the short side of the picture
# (H.265, H.264). Used for the estimate and as the top limit of the new file.
REDUCE_TARGETS = [(360, 450, 750), (480, 650, 1100), (720, 1200, 2000), (1080, 2400, 4000),
                  (1440, 4500, 7500), (100000, 9000, 15000)]
REDUCE_RESOLUTIONS = ("original", "1080", "720")
REDUCE_AUDIO_KBPS = 128  # enough for voice and music; heavier audio is converted to this
# If the new file keeps more than this share, it is not worth it: it is deleted.
REDUCE_WORTH_IT = 0.90
# Below this share the estimate warns that the video is already well compressed.
REDUCE_SMALL_SAVING = 0.85
VIDEO_TYPES = (".mp4", ".mkv", ".mov", ".webm", ".m4v", ".avi")
_available_reduce = {}


def reduce_encoders(mode):
    """Encoders of that mode that this FFmpeg has, in order (graphics card first)."""
    if mode not in _available_reduce:
        listing = subprocess.run([tool_path("ffmpeg") or "ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        _available_reduce[mode] = [(name, args) for name, args in REDUCE_ENCODERS[mode] if f" {name} " in listing]
    return _available_reduce[mode]


def _number(value, default=0.0):
    try:
        if isinstance(value, str) and "/" in value:
            top, bottom = value.split("/", 1)
            return float(top) / float(bottom) if float(bottom) else default
        return float(value)
    except (TypeError, ValueError):
        return default


def video_details(path):
    """Size, duration, picture size, frame rate, codecs and bitrates of a video on the computer."""
    import json
    path = Path(path)
    result = subprocess.run(
        [tool_path("ffprobe") or "ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,codec_name,width,height,avg_frame_rate,bit_rate:format=duration,bit_rate",
         "-of", "json", str(path)],
        capture_output=True, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    data = json.loads(result.stdout or "{}")
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), {})
    size = path.stat().st_size
    duration = _number(data.get("format", {}).get("duration")) or media_duration(path)
    total_kbps = size * 8 / duration / 1000 if duration else 0
    audio_kbps = _number(audio.get("bit_rate")) / 1000 if audio else 0
    if audio and not audio_kbps:
        audio_kbps = 192
    video_kbps = _number(video.get("bit_rate")) / 1000 or max(0.0, total_kbps - audio_kbps)
    return {"bytes": size, "duration": duration, "width": video.get("width") or 0,
            "height": video.get("height") or 0, "fps": _number(video.get("avg_frame_rate"), 30.0),
            "video": video.get("codec_name"), "sound": audio.get("codec_name"),
            "video_kbps": video_kbps, "audio_kbps": audio_kbps}


def reduce_scale_filter(details, resolution="original"):
    """FFmpeg scale filter when the target resolution is smaller than the video, or []."""
    wanted = {"720": 720, "1080": 1080}.get(str(resolution))
    width, height = details["width"], details["height"]
    short = min(width, height) or 0
    if not wanted or not short or short <= wanted:
        return []
    size = f"-2:{wanted}" if width >= height else f"{wanted}:-2"
    return ["-vf", f"scale={size}"]


def reduce_plan(details, mode, resolution="original"):
    """What the new file will be: top video bitrate, how the audio is treated and the estimated size."""
    short = min(details["width"], details["height"]) or 720
    wanted = {"720": 720, "1080": 1080}.get(str(resolution))
    if wanted and short > wanted:
        short = wanted
    target = next(row for row in REDUCE_TARGETS if short <= row[0])[1 if mode == "max" else 2]
    if details["fps"] > 40:
        target *= 1.4  # 50/60 frames per second need more
    source = details["video_kbps"] or target
    # Never more than the original: the new file must always weigh less.
    video_kbps = min(target, source * (0.80 if mode == "max" else 0.90))
    copy_audio = details["sound"] in (None, "aac") and details["audio_kbps"] <= REDUCE_AUDIO_KBPS * 1.3
    audio_kbps = 0 if details["sound"] is None else (details["audio_kbps"] if copy_audio else REDUCE_AUDIO_KBPS)
    estimate = (video_kbps + audio_kbps) * 1000 / 8 * details["duration"] * 1.01  # +1 % for the MP4 container
    estimate = min(estimate, details["bytes"])
    return {"video_kbps": video_kbps, "copy_audio": copy_audio, "audio_kbps": audio_kbps, "estimate": estimate,
            "small": estimate > details["bytes"] * REDUCE_SMALL_SAVING, "measured": False}


def video_encode_args(name, video_args, plan):
    """Encoder options plus the top bitrate. Intel (QSV) quality mode does not accept a top
    bitrate: there the 90 % check in reduce_video protects."""
    top = round(plan["video_kbps"] * 1.15)
    limit = [] if "qsv" in name else ["-maxrate", f"{top}k", "-bufsize", f"{top * 2}k"]
    return [*video_args, *limit]


SAMPLE_SECONDS = 8.0


def sample_piece_size(command, cancelled, timeout=600):
    """Runs one test encode writing to a temporary file. Returns its size, or None if it fails
    or is cancelled. The output is not kept in memory."""
    import os
    import tempfile
    import time
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    with tempfile.TemporaryFile() as output:
        try:
            process = subprocess.Popen(command, stdout=output, stderr=subprocess.DEVNULL, creationflags=flags)
        except OSError:
            return None
        deadline = time.monotonic() + timeout
        try:
            while process.poll() is None:
                if cancelled() or time.monotonic() > deadline:
                    stop_process(process)
                    return None
                time.sleep(0.05)
        except BaseException:
            stop_process(process)
            raise
        if process.returncode != 0:
            return None
        return os.fstat(output.fileno()).st_size or None


def sample_estimate(path, details, mode, cancelled=lambda: False, resolution="original"):
    """Estimated size measured on the real video: three short pieces (beginning, middle and
    end) are compressed with the same settings and their size is scaled to the whole video.
    A quick sum from the bitrate alone fails: a talk with a still camera shrinks a lot,
    a video with a lot of movement very little. Returns the plan (see reduce_plan) with
    "estimate" and "small" measured, the plain plan if the pieces fail, or None if cancelled."""
    plan = reduce_plan(details, mode, resolution)
    scale = reduce_scale_filter(details, resolution)
    duration = details["duration"]
    if not duration:
        return plan
    if duration <= SAMPLE_SECONDS * 4:
        pieces, length = [0.0], duration
    else:
        length = SAMPLE_SECONDS
        pieces = [duration * share - length / 2 for share in (0.2, 0.5, 0.8)]
    for name, video_args in reduce_encoders(mode):
        args = video_encode_args(name, video_args, plan)
        if "-tag:v" in args:  # the MP4 tag is not valid in the test container
            index = args.index("-tag:v")
            args = args[:index] + args[index + 2:]
        size, seconds = 0, 0.0
        for start in pieces:
            if cancelled():
                return None
            command = [tool_path("ffmpeg") or "ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-i", str(path), "-t", f"{length:.2f}",
                       "-map", "0:v:0", "-an", *scale, *args, "-f", "matroska", "pipe:1"]
            piece = sample_piece_size(command, cancelled)
            if cancelled():
                return None
            if not piece:
                size = 0
                break
            size += piece
            seconds += length
        if size and seconds:
            # Each piece starts with a full picture, a bit heavier than the rest: -3 %.
            video_kbps = size * 8 / seconds / 1000 * 0.97
            estimate = (video_kbps + plan["audio_kbps"]) * 1000 / 8 * duration * 1.01
            estimate = min(estimate, details["bytes"])
            return {**plan, "estimate": estimate, "measured": True,
                    "small": estimate > details["bytes"] * REDUCE_SMALL_SAVING}
    return plan


def video_thumbnail(path, duration, height=96):
    """A frame of the video as PNG bytes (for the preview on screen). None if it fails."""
    moment = max(0.0, min(duration * 0.1, 30.0)) if duration else 0.0
    try:
        result = subprocess.run(
            [tool_path("ffmpeg") or "ffmpeg", "-v", "error", "-ss", f"{moment:.2f}", "-i", str(path), "-frames:v", "1",
             "-vf", f"scale=-2:{height}", "-f", "image2pipe", "-vcodec", "png", "pipe:1"],
            capture_output=True, timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 and result.stdout else None


def temp_output(near, suffix):
    """Creates a private temporary file next to ``near`` and returns its path."""
    import tempfile
    fd, name = tempfile.mkstemp(prefix=".vf-", suffix=suffix, dir=str(Path(near).parent))
    os.close(fd)
    return Path(name)


def add_cover(source, video, duration):
    """Puts a frame of the video inside the MP4 as its cover, so Windows shows a picture
    even without the paid HEVC extension. If anything fails, the video stays as it is."""
    cover = temp_output(video, ".jpg")
    covered = temp_output(video, ".mp4")
    moment = max(0.0, min(duration * 0.1, 30.0)) if duration else 0.0
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        subprocess.run([tool_path("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-ss", f"{moment:.2f}", "-i", str(source), "-frames:v", "1",
                        "-vf", "scale=-2:min(ih\\,720)", "-q:v", "3", str(cover)],
                       capture_output=True, timeout=60, creationflags=flags)
        if not cover.exists() or cover.stat().st_size == 0:
            return
        done = subprocess.run([tool_path("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(cover),
                               "-map", "0", "-map", "1", "-c", "copy", "-disposition:v:1", "attached_pic",
                               "-movflags", "+faststart", str(covered)],
                              capture_output=True, timeout=1800, creationflags=flags)
        if done.returncode == 0 and covered.exists() and covered.stat().st_size >= video.stat().st_size:
            covered.replace(video)
    except (OSError, subprocess.TimeoutExpired):
        pass
    finally:
        cover.unlink(missing_ok=True)
        covered.unlink(missing_ok=True)


def reduced_path(path):
    """Free name for the new file next to the original: name_reducido.mp4, name_reducido_02.mp4..."""
    path = Path(path)
    stem = path.stem + t("reduced_suffix")
    target = path.with_name(stem + ".mp4")
    number = 2
    while target.exists():
        target = path.with_name(f"{stem}_{number:02d}.mp4")
        number += 1
    return target


def reduce_video(path, mode, notify, cancelled=lambda: False, resolution="original"):
    """Compresses a video into a new MP4 next to it. The original is never touched.

    Returns a dict: ok, target (the new file), before and after (bytes), encoder,
    and reason when it fails ("cancelled", "not_worth" or the FFmpeg error)."""
    path = Path(path)
    details = video_details(path)
    before = details["bytes"]
    duration = details["duration"]
    plan = reduce_plan(details, mode, resolution)
    scale = reduce_scale_filter(details, resolution)
    target = reduced_path(path)
    audio = ["-c:a", "copy"] if plan["copy_audio"] else ["-c:a", "aac", "-b:a", f"{REDUCE_AUDIO_KBPS}k"]
    result = {"ok": False, "target": target, "before": before, "after": 0, "encoder": None, "reason": ""}
    encoders = reduce_encoders(mode)
    if not encoders:
        result["reason"] = t("reduce_no_encoder")
        return result
    temporary = temp_output(target, ".mp4")
    ok, name = False, None
    for name, video_args in encoders:
        if cancelled():
            break
        notify("encoder", name)
        notify("progress", 0)
        # Top bitrate: the quality setting decides, but never above it (so the file shrinks).
        command = [tool_path("ffmpeg") or "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(path),
                   "-map", "0:v:0", "-map", "0:a:0?", *scale,
                   *video_encode_args(name, video_args, plan), *audio,
                   "-movflags", "+faststart", str(temporary)]
        ok, error = run_ffmpeg(command, duration, notify, cancelled)
        if ok:
            break
        temporary.unlink(missing_ok=True)
        result["reason"] = error.strip()[-300:]
        if not cancelled():
            notify("log", t("reduce_retry", name=name))
    if cancelled():
        temporary.unlink(missing_ok=True)
        result["reason"] = "cancelled"
        return result
    if not ok:
        return result
    after = temporary.stat().st_size
    result.update(after=after, encoder=name, reason="")
    if after > before * REDUCE_WORTH_IT:
        # The video was already well compressed: keeping a copy almost as big makes no sense.
        temporary.unlink(missing_ok=True)
        result["reason"] = "not_worth"
        return result
    if mode == "max":
        notify("cover", "")
        add_cover(path, temporary, duration)
        if cancelled():
            temporary.unlink(missing_ok=True)
            result["reason"] = "cancelled"
            return result
        result["after"] = temporary.stat().st_size
    temporary.replace(target)
    notify("progress", 100)
    result["ok"] = True
    return result


def size_text(value):
    """Bytes as Windows shows them ("1,73 GB", "850 MB"; 1 GB = 1024 MB), decimal comma in Spanish."""
    if value >= 1024 ** 3:
        text = f"{value / 1024 ** 3:.2f} GB"
    else:
        text = f"{value / 1024 ** 2:.0f} MB"
    return text.replace(".", ",") if get_language() == "es" else text


def duration_text(seconds):
    seconds = int(round(seconds or 0))
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    if hours:
        return f"{hours} h {minutes:02d} min"
    return f"{minutes} min {seconds:02d} s" if minutes else f"{seconds} s"


def speed_text(value):
    """Download speed as short text, or '' if it is not available."""
    try:
        value = float(value or 0)
    except (TypeError, ValueError):
        return ""
    if value <= 0:
        return ""
    if value >= 1024 ** 2:
        text = f"{value / 1024 ** 2:.1f} MB/s"
    elif value >= 1024:
        text = f"{value / 1024:.0f} kB/s"
    else:
        text = f"{value:.0f} B/s"
    return text.replace(".", ",") if get_language() == "es" else text


def eta_text(seconds):
    """Remaining time as short text, or '' if it is not available."""
    try:
        seconds = int(seconds or 0)
    except (TypeError, ValueError):
        return ""
    if seconds <= 0:
        return ""
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    if hours:
        return f"{hours} h {minutes:02d} min"
    return f"{minutes} min {seconds:02d} s" if minutes else f"{seconds} s"


def download_stats(speed, eta):
    """Speed and remaining time joined for the status line."""
    return " · ".join(part for part in (speed_text(speed), eta_text(eta)) if part)


WHISPER_MODEL = "small"  # good balance between quality and speed (~500 MB, downloaded once)
WHISPER_MODELS = ("base", "small", "medium")  # fast, normal and accurate
MODELS = LIB / "modelos_ia"
_whisper = None
_whisper_name = None


def valid_whisper_model(name):
    """Returns the requested model if known, or the default one."""
    return name if name in WHISPER_MODELS else WHISPER_MODEL


def make_recorder(downloader, files):
    """Remembers the final path and page URL of each downloaded file (after conversions and moves)."""
    from yt_dlp.postprocessor.common import PostProcessor

    class Recorder(PostProcessor):
        def run(self, info):
            if info.get("filepath"):
                page = info.get("webpage_url") or info.get("original_url")
                files.append((Path(info["filepath"]), page))
            return [], info

    return Recorder(downloader)


def srt_time(seconds):
    ms = int(round(max(0.0, seconds) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(path, cues):
    lines = []
    for number, (start, end, text) in enumerate(cues, 1):
        lines += [str(number), f"{srt_time(start)} --> {srt_time(end)}", text, ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def whisper_model(notify, model_name=WHISPER_MODEL):
    """Loads Whisper for that model. Uses an NVIDIA card if it works; otherwise the CPU."""
    global _whisper, _whisper_name
    model_name = valid_whisper_model(model_name)
    if _whisper is not None and _whisper_name == model_name:
        return _whisper
    from faster_whisper import WhisperModel
    if not any(MODELS.glob("models--*whisper-" + model_name)):
        notify("status", t("ai_model_download"))
        notify("log", t("ai_model_download"))
    device = "cpu"
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            device = "cuda"
    except Exception:
        pass
    if device == "cuda":
        try:
            _whisper = (WhisperModel(model_name, device="cuda", compute_type="float16",
                                     download_root=str(MODELS)), "cuda")
            _whisper_name = model_name
        except Exception:
            device = "cpu"
    if device == "cpu":
        _whisper = (WhisperModel(model_name, device="cpu", compute_type="int8",
                                 download_root=str(MODELS)), "cpu")
        _whisper_name = model_name
    return _whisper


def load_audio(media):
    """Audio as Whisper wants it (16 kHz mono), extracted with FFmpeg.
    (Whisper's own reader breaks with recent versions of PyAV.)"""
    import numpy as np
    result = subprocess.run([tool_path("ffmpeg") or "ffmpeg", "-nostdin", "-v", "error", "-i", str(media), "-vn", "-f", "s16le",
                             "-ac", "1", "-ar", "16000", "-"], capture_output=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip()[-300:] or "ffmpeg")
    return np.frombuffer(result.stdout, np.int16).astype(np.float32) / 32768.0


def transcribe(media, notify, cancelled, model_name=WHISPER_MODEL):
    """Listens to the file with Whisper. Returns (language, [(start, end, text)]) or None if stopped."""
    global _whisper, _whisper_name
    model_name = valid_whisper_model(model_name)
    audio = load_audio(media)
    duration = len(audio) / 16000
    for _ in range(2):
        model, device = whisper_model(notify, model_name)
        try:
            segments, info = model.transcribe(audio, vad_filter=True)
            cues = []
            for segment in segments:
                if cancelled():
                    return None
                text = segment.text.strip()
                if text:
                    cues.append((segment.start, segment.end, text))
                if duration:
                    notify("progress", min(99.0, segment.end / duration * 100))
            return info.language, cues
        except Exception:
            if device != "cuda":
                raise
            # The graphics card failed (missing CUDA parts): try again on the CPU.
            _whisper = (type(model)(model_name, device="cpu", compute_type="int8",
                                    download_root=str(MODELS)), "cpu")
            _whisper_name = model_name
    return None


def translate_lines(lines, source, target):
    """Translates the subtitle lines (Google Translate, needs Internet). Keeps the line count."""
    from deep_translator import GoogleTranslator
    translator = GoogleTranslator(source="auto", target=target)  # auto: safer than Whisper's codes
    result, chunk, size = [], [], 0
    for line in lines + [None]:
        if line is None or size + len(line) > 3500:
            if chunk:
                joined = translator.translate("\n".join(chunk)) or ""
                parts = joined.split("\n")
                if len(parts) != len(chunk):  # the lines got mixed up: one by one
                    parts = [translator.translate(item) or item for item in chunk]
                result += [part.strip() for part in parts]
            chunk, size = [], 0
        if line is not None:
            chunk.append(line)
            size += len(line) + 1
    return result


def fetch_site_subtitles(url, media, lang, options, logger=None):
    """Second pass, only for subtitles: if the site refuses them, the video is already saved."""
    import yt_dlp
    options = dict(options)
    for key in ("match_filter", "postprocessors", "writethumbnail", "progress_hooks"):
        options.pop(key, None)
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
    if logger:
        options["logger"] = logger
    with yt_dlp.YoutubeDL(options) as downloader:
        downloader.download([url])


def make_subtitles(media, lang, notify, cancelled, fetch=None, model_name=WHISPER_MODEL):
    """Leaves name.srt next to the video: from the site if it gives them; if not, with Whisper."""
    target = media.with_name(media.stem + ".srt")
    if fetch:
        try:
            fetch()
        except Exception as exc:  # no subtitles from the site: Whisper will make them
            notify("log", t("warning") + str(exc)[-200:])
    found = sorted(media.parent.glob(glob_escape(media.stem) + ".*.srt"))
    if found:
        keep = target if target in found else found[0]
        for extra in found:
            if extra != keep:
                extra.unlink(missing_ok=True)
        if keep != target:
            keep.replace(target)
        notify("log", t("subs_from_site", file=target.name))
        return
    try:
        import faster_whisper  # noqa: F401
    except Exception:
        notify("log", t("ai_missing"))
        return
    notify("log", t("subs_with_ai"))
    notify("status", t("subs_ai_status"))
    notify("progress", 0)
    try:
        result = transcribe(media, notify, cancelled, model_name)
    except Exception as exc:
        notify("log", t("subs_failed") + str(exc)[-300:])
        return
    if result is None:
        return
    spoken, cues = result
    if not cues:
        notify("log", t("subs_no_speech"))
        return
    if spoken and spoken != lang:
        notify("status", t("subs_translating"))
        notify("log", t("subs_translating"))
        try:
            texts = translate_lines([text for _, _, text in cues], spoken, lang)
            cues = [(start, end, text) for (start, end, _), text in zip(cues, texts, strict=False)]
        except Exception as exc:
            notify("log", t("subs_no_translation") + str(exc)[-200:])
    write_srt(target, cues)
    notify("progress", 100)
    notify("log", t("subs_ready", file=target.name))


BROWSERS = {"firefox": "Firefox", "chrome": "Chrome"}
def remove_leftovers(output, names):
    """Before retrying, deletes empty or partial leftovers from the failed attempt
    (e.g. "The downloaded file is empty"), so the retry starts clean."""
    for name in names.assigned.values():
        for path in output.glob(glob_escape(name) + ".*"):
            try:
                if path.name.endswith((".part", ".ytdl", ".temp")) or path.stat().st_size == 0:
                    path.unlink()
            except OSError:
                pass


def glob_escape(text):
    return re.sub(r"([*?\[])", r"[\1]", text)


def download(url, output, quality, audio=False, extra=None, notify=None, cancelled=lambda: False,
             browser=None, custom_name=None, subtitles=None, playlist=False, downloaded=None,
             subtitle_model=WHISPER_MODEL):
    """Downloads one link. Returns True if it finished correctly.

    1. Normal attempt.
    2. Social media: retry in incognito mode.
    3. If a browser was chosen (see BROWSERS): retry with your session (cookies) from that browser,
       for protected, age-restricted or members-only videos.
    With subtitles="es" (or "en"), it also leaves name.srt next to the video.
    With playlist=True, every entry of a playlist is downloaded.
    """
    import yt_dlp

    notify = notify or (lambda kind, text="": None)
    names = NameBook()
    youtube = is_youtube(url)
    attempts = ["normal"]
    if is_social(url):
        attempts.append("incognito")
    if browser in BROWSERS:
        attempts.append("cookies")
    if youtube:
        attempts.append("youtube_fallback")
    unsupported = False
    last_error = ""
    for mode in attempts:
        if cancelled():
            return False
        if mode == "youtube_fallback" and last_error and not is_retryable_youtube_error(last_error):
            continue
        if mode == "incognito":
            notify("incognito", t("retry_incognito"))
            if not impersonation_available():
                notify("log", t("tip_update"))
        if mode == "youtube_fallback":
            notify("incognito", t("retry_youtube_clients"))
        if mode == "cookies":
            if unsupported:
                break
            notify("incognito", t("retry_cookies", browser=BROWSERS[browser]))
        if mode != "normal":
            remove_leftovers(output, names)
        youtube_clients = None
        if youtube:
            youtube_clients = YOUTUBE_FALLBACK_CLIENTS if mode == "youtube_fallback" else YOUTUBE_DOWNLOAD_CLIENTS
        options = make_options(output, quality, audio, names, mode == "incognito", custom_name,
                               playlist=playlist, youtube_clients=youtube_clients)
        if mode == "cookies":
            options["cookiesfrombrowser"] = (browser,)
        options.update(extra or {})
        files = []
        try:
            with yt_dlp.YoutubeDL(options) as downloader:
                if not audio:
                    downloader.add_post_processor(make_editor_fix(downloader, notify, quality, cancelled),
                                                  when="post_process")
                downloader.add_post_processor(make_recorder(downloader, files), when="after_move")
                if not downloader.download([url]):
                    # In a playlist, a later video may have renamed an earlier one.
                    files = [(names.renamed.get(media, media), page) for media, page in files]
                    if downloaded is not None:
                        downloaded.extend(media for media, _ in files)
                    if subtitles and files and not cancelled():
                        logger = (extra or {}).get("logger")
                        done = set()
                        for media, page in files:
                            if cancelled():
                                break
                            if media in done:
                                continue
                            done.add(media)
                            make_subtitles(media, subtitles, notify, cancelled,
                                           fetch=lambda page=page, media=media, options=options, logger=logger:
                                           fetch_site_subtitles(page or url, media, subtitles, options, logger),
                                           model_name=subtitle_model)
                    if mode == "youtube_fallback":
                        notify("log", t("youtube_fallback_used"))
                    return True
        except Exception as exc:
            if cancelled():
                return False
            message = str(exc)
            last_error = message
            if "Unsupported URL" in message:
                unsupported = True
            if "DRM" in message:
                notify("log", t("drm"))
                return False
            if mode == "cookies" and browser == "chrome" and (
                    "cookie" in message.lower() or "DPAPI" in message or "decrypt" in message.lower()):
                notify("log", t("chrome_locked", browser=BROWSERS[browser]))
            elif not isinstance(exc, yt_dlp.utils.DownloadError):
                notify("log", message)
    if unsupported:
        notify("log", t("unsupported"))
    return False


def installed_ytdlp_version():
    """Returns the installed yt-dlp version from SISTEMA metadata, or None."""
    try:
        from importlib.metadata import version
        return version("yt-dlp")
    except Exception:
        pass
    try:
        import yt_dlp
        return getattr(getattr(yt_dlp, "version", None), "__version__", None)
    except Exception:
        return None


def tool_status():
    """Returns lines with the detected version or path of each external tool."""
    import yt_dlp
    lines = [f"{t('c_tool')} {yt_dlp.version.__version__}"]
    for tool in ("ffmpeg", "ffprobe", "node"):
        lines.append(f"{tool}: {tool_path(tool) or t('c_not_found')}")
    lines.append(f"{t('c_incognito')} {t('c_yes') if impersonation_available() else t('c_no_update')}")
    return lines


UPDATE_LOG = APP / "videofetch_actualizar.log"
REQUIREMENTS = ROOT / "requirements.txt"
YTDLP_PACKAGE = ("yt-dlp[default,curl-cffi]",)
RELEASE_API = "https://api.github.com/repos/juangalisteo/videofetch/releases/latest"
RELEASE_PAGE = "https://github.com/juangalisteo/videofetch/releases/latest"


def _frozen_wheel_update(package, log=None):
    """Updates a pure-Python wheel into SISTEMA in the packaged exe (no pip needed)."""
    import datetime
    import io
    import zipfile
    lines = []

    def emit(text):
        lines.append(text)
        if log:
            log(text)
        else:
            print(text, end="", flush=True)

    try:
        import hashlib
        with urllib.request.urlopen(f"https://pypi.org/pypi/{package}/json", timeout=20) as response:
            raw = response.read(1_000_001)
        if len(raw) > 1_000_000:
            raise RuntimeError("PyPI response too large")
        data = json.loads(raw)
        wheels = [item for item in data.get("urls", [])
                  if str(item.get("filename", "")).endswith(".whl")]
        if not wheels:
            raise RuntimeError("No wheel found on PyPI")
        wheel = wheels[0]
        wheel_url = str(wheel.get("url") or "")
        parsed = urlparse(wheel_url)
        if parsed.scheme != "https" or parsed.hostname not in ("files.pythonhosted.org", "pypi.org"):
            raise RuntimeError("Unexpected wheel URL")
        expected = str((wheel.get("digests") or {}).get("sha256") or "").lower()
        if len(expected) != 64 or any(ch not in "0123456789abcdef" for ch in expected):
            raise RuntimeError("Missing wheel checksum")
        emit(f"Downloading {wheel['filename']}...\n")
        with urllib.request.urlopen(wheel_url, timeout=120) as response:
            payload = response.read(200_000_001)
        if len(payload) > 200_000_000:
            raise RuntimeError("Wheel too large")
        if hashlib.sha256(payload).hexdigest().lower() != expected:
            raise RuntimeError("Checksum mismatch")
        LIB.mkdir(parents=True, exist_ok=True)
        lib_root = LIB.resolve()
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            infos = archive.infolist()
            if len(infos) > 10_000:
                raise RuntimeError("Too many files in wheel")
            total_size = 0
            for info in infos:
                if info.flag_bits & 0x1:
                    raise RuntimeError("Encrypted wheel")
                total_size += info.file_size
                if total_size > 200_000_000:
                    raise RuntimeError("Wheel expands too much")
                target = (LIB / info.filename).resolve()
                if target != lib_root and lib_root not in target.parents:
                    raise RuntimeError("Unsafe path in wheel")
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise RuntimeError("Symlink in wheel")
            roots = {name.split("/")[0] for name in archive.namelist()
                     if "/" in name and not name.startswith(".")}
            for root in roots:
                target = LIB / root
                if target.is_dir():
                    shutil.rmtree(target)
                elif target.exists():
                    target.unlink()
            archive.extractall(LIB)
        emit("Done.\n")
        code = 0
    except Exception as exc:
        emit(f"Error: {exc}\n")
        code = 1
    try:
        UPDATE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with UPDATE_LOG.open("w", encoding="utf-8") as file:
            file.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} · wheel {package}\n")
            file.writelines(lines)
            file.write(f"\n--- exit code {code} ---\n")
    except Exception:
        pass
    return code


def _pip_install(packages, log=None):
    """Installs or updates the packages in SISTEMA. Returns pip's exit code.
    Everything shown on screen is also saved to APP\\videofetch_actualizar.log."""
    import datetime
    if FROZEN:
        if any(package.split("[")[0] == "yt-dlp" for package in packages):
            return _frozen_wheel_update("yt-dlp", log)
        return 1
    command = [sys.executable, "-m", "pip", "install", "--upgrade", "--target", str(LIB), *packages]
    with UPDATE_LOG.open("w", encoding="utf-8") as logfile:
        logfile.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} · {' '.join(command)}\n")
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                   encoding="utf-8", errors="replace",
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        for line in process.stdout:
            if log:
                log(line)
            else:
                print(line, end="", flush=True)
            logfile.write(line)
            logfile.flush()
        code = process.wait()
        logfile.write(f"\n--- exit code {code} ---\n")
    return code


def required_packages(path=None):
    """Packages for SISTEMA: the exact versions in requirements.txt, except yt-dlp.
    yt-dlp is always the latest one, because an old version stops working when sites change."""
    lines = Path(path or REQUIREMENTS).read_text(encoding="utf-8").splitlines()
    packages = [line.split("#")[0].strip() for line in lines]
    return YTDLP_PACKAGE + tuple(item for item in packages if item and not item.startswith("yt-dlp"))


def update(log=None):
    """Installs / updates yt-dlp, the AI subtitle parts and drag and drop in SISTEMA."""
    return _pip_install(YTDLP_PACKAGE if FROZEN else required_packages(), log)


def update_ytdlp(log=None):
    """Updates only yt-dlp in SISTEMA (quick update from the window)."""
    return _pip_install(YTDLP_PACKAGE, log)


def version_tuple(value):
    """Turns "v1.2.3" into (1, 2, 3). Returns () if there is no version number."""
    match = re.match(r"^v?(\d+(?:\.\d+)*)", str(value or "").strip(), re.IGNORECASE)
    if not match:
        return ()
    return tuple(int(part) for part in match.group(1).split("."))


def is_newer(latest, current):
    """True if latest is a newer version than current."""
    latest_version, current_version = version_tuple(latest), version_tuple(current)
    if not latest_version or not current_version:
        return False
    size = max(len(latest_version), len(current_version))
    latest_version += (0,) * (size - len(latest_version))
    current_version += (0,) * (size - len(current_version))
    return latest_version > current_version


def latest_release(timeout=10):
    """Returns (tag, page URL) of the latest GitHub release, or None if it cannot be read."""
    request = urllib.request.Request(RELEASE_API, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "VideoFetch",
    })
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(1_000_001)
        if len(raw) > 1_000_000:
            return None
        data = json.loads(raw)
        tag = str(data.get("tag_name") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", tag):
            return None
        url = str(data.get("html_url") or RELEASE_PAGE)
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname != "github.com":
            url = RELEASE_PAGE
        return (tag, url)
    except Exception:
        return None


def language_from_args(argv):
    """Reads --lang from the raw arguments so help and messages use it before parsing."""
    for index, arg in enumerate(argv):
        if arg == "--lang" and index + 1 < len(argv):
            return argv[index + 1]
        if arg.startswith("--lang="):
            return arg.split("=", 1)[1]
    return None


def main():
    lang = language_from_args(sys.argv[1:])
    if lang in LANGUAGES:
        set_language(lang)
    parser = argparse.ArgumentParser(description=t("c_description"))
    parser.add_argument("urls", nargs="*")
    parser.add_argument("--quality", choices=["720", "1080", "original"], default="original")
    parser.add_argument("--mp3", action="store_true", help=t("c_help_mp3"))
    parser.add_argument("--cookies", choices=sorted(BROWSERS), help=t("c_help_cookies"))
    parser.add_argument("--nombre", "--name", dest="nombre", help=t("c_help_name"))
    parser.add_argument("--lang", choices=LANGUAGES, help=t("c_help_lang"))
    parser.add_argument("--srt", action="store_true", help=t("c_help_srt"))
    parser.add_argument("--srt-lang", choices=LANGUAGES, help=t("c_help_srt_lang"))
    parser.add_argument("--whisper-model", choices=WHISPER_MODELS, default=WHISPER_MODEL,
                        help=t("c_help_whisper_model"))
    parser.add_argument("--playlist", action="store_true", help=t("c_help_playlist"))
    parser.add_argument("--output", "--destino", dest="output", help=t("c_help_output"))
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.lang:
        set_language(args.lang)
    if args.update:
        return update()
    if args.check:
        for line in tool_status():
            print(line)
        print(t("c_destination"), args.output or DOWNLOADS)
        return 0
    if not tool_path("ffmpeg"):
        print(t("c_no_ffmpeg"))
        return 1
    try:
        output = prepare_destination(args.output)
    except OSError:
        print(t("c_bad_destination", path=args.output))
        return 1
    urls = args.urls
    quality = args.quality
    audio = args.mp3
    if not urls:
        section(t("c_header"))
        print(t("c_saved_in", path=output))
        section(t("c_step1"))
        for key in ("c_opt1", "c_opt2", "c_opt3", "c_opt4", "c_opt0"):
            print(t(key))
        while True:
            choice = input(t("c_choose")).strip()
            if choice == "0":
                return 0
            if choice == "4":
                quality, audio = "original", True
                break
            quality = {"": "original", "1": "720", "2": "1080", "3": "original"}.get(choice)
            if quality:
                break
            print(t("c_bad_option"))
        urls = collect_urls()
    if not urls:
        print(t("c_no_links"))
        return 0
    urls = [normalize_link(url) for url in urls]
    if any(url is None for url in urls):
        print(t("c_full_links"))
        return 1
    section(t("c_running"))
    print(t("c_in_list"), len(urls))
    if audio:
        print(t("c_format_mp3"))
    else:
        print(t("c_quality"), t("c_best") if quality == "original" else quality + "p")
    print(t("c_save_in"), output)
    print(t("c_ctrl_c"))
    failures = 0
    for index, url in enumerate(urls, 1):
        section(t("c_link_of", i=index, n=len(urls)))
        print("  " + url + "\n", flush=True)
        subtitle_lang = (args.srt_lang or get_language()) if args.srt else None
        downloaded = []
        if not download(url, output, quality, audio, browser=args.cookies, custom_name=args.nombre,
                        subtitles=subtitle_lang, playlist=args.playlist, downloaded=downloaded,
                        subtitle_model=args.whisper_model,
                        notify=lambda kind, text="": kind != "progress" and print("  " + str(text))):
            failures += 1
        else:
            add_history(downloaded, url)
    section(t("c_summary"))
    print(t("c_ok", n=len(urls) - failures))
    print(t("c_errors", n=failures))
    print(t("c_folder"), output)
    if failures:
        print(t("c_repeat"))
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        print(t("c_cancelled"))
