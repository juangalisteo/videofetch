"""FFmpeg and FFprobe: finding them, reading videos and converting them.

License: GPL-3.0-or-later (see LICENSE).
"""
import json
import os
import shutil
import subprocess
import tempfile
from contextlib import suppress
from functools import lru_cache

from .config import SHORT_SIDES, TOOLS

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # no black console window on Windows


def find_tool(name):
    """Absolute path of a bundled or PATH tool, or None if it is not available."""
    if TOOLS is not None:
        candidate = TOOLS / (f"{name}.exe" if os.name == "nt" else name)
        if candidate.is_file():
            return str(candidate)
    return shutil.which(name)


def run_tool(name, *args, **options):
    """Runs a tool to the end and returns its result, with its output."""
    return subprocess.run([find_tool(name) or name, *args], capture_output=True, creationflags=NO_WINDOW, **options)


def read_media(path, entries):
    """What FFprobe says about the file: (video tracks, audio tracks, everything)."""
    result = run_tool("ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", str(path), text=True)
    data = json.loads(result.stdout or "{}")
    streams = data.get("streams", [])
    return ([s for s in streams if s.get("codec_type") == "video"],
            [s for s in streams if s.get("codec_type") == "audio"], data)


def read_duration(path):
    result = run_tool("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path),
                      text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 0.0


@lru_cache(maxsize=1)
def _list_encoders():
    return run_tool("ffmpeg", "-hide_banner", "-encoders", text=True).stdout


def find_encoders(candidates):
    """Those (name, options) that this FFmpeg has, in the same order."""
    return [(name, args) for name, args in candidates if f" {name} " in _list_encoders()]


def make_scale_filter(width, height, quality):
    """FFmpeg options that leave the short side at 720 or 1080, or [] for any other quality."""
    wanted = SHORT_SIDES.get(str(quality))
    if not wanted:
        return []
    return ["-vf", f"scale=-2:{wanted}" if width >= height else f"scale={wanted}:-2"]


def choose_cover_moment(duration):
    """Second of the video that makes a good picture: past the start, never later than 30 s."""
    return max(0.0, min(duration * 0.1, 30.0)) if duration else 0.0


def stop_process(process):
    """Stops a subprocess safely and waits for it."""
    with suppress(OSError):
        if process.poll() is None:
            process.kill()
    process.wait()


def _parse_progress(line, duration):
    """Percentage in a progress line of FFmpeg, or None if the line does not say it."""
    if not duration or not line.startswith("out_time_us="):
        return None
    try:
        return min(99.0, int(line.split("=", 1)[1]) / 1_000_000 / duration * 100)
    except ValueError:
        return None


def _follow_progress(process, duration, notify, cancelled):
    """Reports the percentage until FFmpeg ends. Returns False if the user cancels."""
    for line in process.stdout:
        if cancelled and cancelled():
            return False
        percent = _parse_progress(line, duration)
        if percent is not None:
            notify("progress", percent)
    return True


def run_ffmpeg(args, duration, notify, cancelled=None):
    """Runs FFmpeg reporting the percentage. Returns (ok, error message).
    If cancelled() becomes true, FFmpeg is stopped and the result is not ok."""
    command = [find_tool("ffmpeg") or "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args,
               "-progress", "pipe:1", "-nostats"]
    # Errors go to a temporary file: a full stderr pipe could freeze FFmpeg on long videos.
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as errors:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=errors, text=True,
                                   creationflags=NO_WINDOW)
        try:
            finished = _follow_progress(process, duration, notify, cancelled)
        finally:
            # Stop FFmpeg on cancel and also on Ctrl+C or any read error.
            stop_process(process)
        errors.seek(0)
        return process.returncode == 0 and finished, errors.read()


class Conversion:
    """Converting a video with the first encoder that works. Each use decides what to do
    when an encoder starts (trying) and when it fails (failed)."""

    def __init__(self, source, target, duration, notify, cancelled):
        self.source, self.target, self.duration = source, target, duration
        self.notify, self.cancelled = notify, cancelled
        self.error = ""

    def on_start(self, name):
        pass

    def on_failure(self, name):
        pass

    def run(self, encoders, output_args):
        """Returns the name of the encoder used, or None. output_args(name, options) gives the
        FFmpeg options for each one."""
        for name, video_args in encoders:
            if self.cancelled():
                break
            self.on_start(name)
            ok, self.error = run_ffmpeg(
                ["-i", str(self.source), "-map", "0:v:0", "-map", "0:a:0?", *output_args(name, video_args),
                 "-movflags", "+faststart", str(self.target)], self.duration, self.notify, self.cancelled)
            if ok:
                return name
            self.target.unlink(missing_ok=True)
            if not self.cancelled():
                self.on_failure(name)
        return None
