"""Configuration: folders, files and fixed values, apart from the code that uses them.

What each user chooses (language, quality, folder...) is not here: it is saved in
APP\\videofetch_ajustes.json. There are no passwords or keys in VideoFetch.

License: GPL-3.0-or-later (see LICENSE).
"""
import os
import sys
from pathlib import Path

# ── Folders ───────────────────────────────────────────────────────────────
# Layout: VIDEOFETCH\APP (the program), VIDEOFETCH\SISTEMA (internal parts)
# and VIDEOFETCH\DOWNLOADS (the videos). Paths do not depend on where the folder is.
# When packed with PyInstaller, writable data lives beside VideoFetch.exe and
# bundled tools (ffmpeg, ffprobe, node) live in the bundle's tools folder.
FROZEN = bool(getattr(sys, "frozen", False))
ROOT = Path(sys.executable).resolve().parent if FROZEN else Path(__file__).resolve().parents[2]
APP = ROOT / "APP" if FROZEN else Path(__file__).resolve().parents[1]
LIB = ROOT / "SISTEMA"
DOWNLOADS = ROOT / "DOWNLOADS"
BUNDLE = Path(getattr(sys, "_MEIPASS", ROOT if FROZEN else APP))
TOOLS = BUNDLE / "tools" if FROZEN else None
MODELS = LIB / "modelos_ia"

# ── Files ─────────────────────────────────────────────────────────────────
SETTINGS_FILE = APP / "videofetch_ajustes.json"
HISTORY_FILE = APP / "videofetch_historial.json"
UPDATE_LOG = APP / "videofetch_actualizar.log"
ERROR_LOG = APP / "videofetch_errores.log"
REQUIREMENTS = ROOT / "requirements.txt"
ICON_FILE = BUNDLE / "videofetch.ico" if (BUNDLE / "videofetch.ico").exists() else APP / "videofetch.ico"
TEXTS_FOLDER = BUNDLE / "textos"  # what the user reads, one file per language

# ── Sites ─────────────────────────────────────────────────────────────────
# Social media: named as @username and, if they fail, retried in "incognito mode".
SOCIAL_DOMAINS = ("tiktok.com", "instagram.com", "x.com", "twitter.com", "facebook.com", "fb.watch", "threads.net")
YOUTUBE_HOSTS = ("youtube.com", "youtu.be", "youtube-nocookie.com")
YOUTUBE_DOWNLOAD_CLIENTS = ("default", "ios_producer")
YOUTUBE_FALLBACK_CLIENTS = ("web_embedded", "ios_producer", "tv", "mweb")
BROWSERS = {"firefox": "Firefox", "chrome": "Chrome"}  # browsers whose session can be used

# ── Downloads ─────────────────────────────────────────────────────────────
HISTORY_LIMIT = 50
QUALITIES = ("720", "1080", "original")
SHORT_SIDES = {"720": 720, "1080": 1080}  # quality -> short side of the picture in pixels
VIDEO_TYPES = (".mp4", ".mkv", ".mov", ".webm", ".m4v", ".avi")

# ── Subtitles ─────────────────────────────────────────────────────────────
SUB_CODES = {"es": ["es", "es-.*", "spa.*"], "en": ["en", "en-.*", "eng.*"]}
WHISPER_MODEL = "small"  # good balance between quality and speed (~500 MB, downloaded once)
WHISPER_MODELS = ("base", "small", "medium")  # fast, normal and accurate

# ── Reduce size ───────────────────────────────────────────────────────────
REDUCE_MODES = ("compatible", "max")
REDUCE_RESOLUTIONS = ("original", "1080", "720")
# Video kbit/s that looks the same as a good original, by the short side of the picture
# (H.265, H.264). Used for the estimate and as the top limit of the new file.
REDUCE_TARGETS = [(360, 450, 750), (480, 650, 1100), (720, 1200, 2000), (1080, 2400, 4000),
                  (1440, 4500, 7500), (100000, 9000, 15000)]
REDUCE_AUDIO_KBPS = 128  # enough for voice and music; heavier audio is converted to this
# If the new file keeps more than this share, it is not worth it: it is deleted.
REDUCE_WORTH_IT = 0.90
# Below this share the estimate warns that the video is already well compressed.
REDUCE_SMALL_SAVING = 0.85
SAMPLE_SECONDS = 8.0  # length of each test piece used to estimate the size

# ── Updates ───────────────────────────────────────────────────────────────
YTDLP_PACKAGE = ("yt-dlp[default,curl-cffi]",)
RELEASE_API = "https://api.github.com/repos/juangalisteo/videofetch/releases/latest"
RELEASE_PAGE = "https://github.com/juangalisteo/videofetch/releases/latest"


def prepare_environment():
    """Makes the bundled tools and the parts installed in SISTEMA available."""
    if FROZEN:
        APP.mkdir(parents=True, exist_ok=True)
        if TOOLS.is_dir():
            os.environ["PATH"] = str(TOOLS) + os.pathsep + os.environ.get("PATH", "")
    # Windows source installs keep their wheels in SISTEMA; frozen builds bundle them.
    # On Linux tests run against the system Python packages.
    folders = (APP, LIB, ROOT) if FROZEN or sys.platform == "win32" else (APP,)
    sys.path[:0] = [str(folder) for folder in folders]
