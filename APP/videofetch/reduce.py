"""Reduce size: compressing a video that is already on the computer.

License: GPL-3.0-or-later (see LICENSE).
"""
import os
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from idiomas import translate

from .config import REDUCE_AUDIO_KBPS, REDUCE_SMALL_SAVING, REDUCE_TARGETS, REDUCE_WORTH_IT, SAMPLE_SECONDS, SHORT_SIDES
from .ffmpeg import (
    NO_WINDOW,
    Conversion,
    choose_cover_moment,
    find_encoders,
    find_tool,
    make_scale_filter,
    read_duration,
    read_media,
    run_tool,
    stop_process,
)
from .files import make_temp_path

# Two modes. "compatible" = H.264 (every editor and player reads it).
# "max" = H.265 / HEVC (about half the size of H.264 for the same look, but some
# editors and old phones do not read it). Graphics card first, then the CPU.
# Each encoder may appear twice: first with extra quality options and then plain,
# in case an older card or driver does not accept the extras.
# The quality values keep the picture visually the same; a top bitrate (see
# config.REDUCE_TARGETS) makes sure the file really gets smaller.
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


def choose_reduce_encoders(mode):
    """Encoders of that mode that this FFmpeg has, in order (graphics card first)."""
    return find_encoders(REDUCE_ENCODERS[mode])


def _parse_number(value, default=0.0):
    try:
        if isinstance(value, str) and "/" in value:
            top, bottom = value.split("/", 1)
            return float(top) / float(bottom) if float(bottom) else default
        return float(value)
    except (TypeError, ValueError):
        return default


def read_video_details(path):
    """Size, duration, picture size, frame rate, codecs and bitrates of a video on the computer."""
    path = Path(path)
    videos, audios, data = read_media(
        path, "stream=codec_type,codec_name,width,height,avg_frame_rate,bit_rate:format=duration,bit_rate")
    video, audio = videos[0] if videos else {}, audios[0] if audios else {}
    size = path.stat().st_size
    duration = _parse_number(data.get("format", {}).get("duration")) or read_duration(path)
    total_kbps = size * 8 / duration / 1000 if duration else 0
    audio_kbps = (_parse_number(audio.get("bit_rate")) / 1000 or 192) if audio else 0
    video_kbps = _parse_number(video.get("bit_rate")) / 1000 or max(0.0, total_kbps - audio_kbps)
    return {"bytes": size, "duration": duration, "width": video.get("width") or 0,
            "height": video.get("height") or 0, "fps": _parse_number(video.get("avg_frame_rate"), 30.0),
            "video": video.get("codec_name"), "sound": audio.get("codec_name"),
            "video_kbps": video_kbps, "audio_kbps": audio_kbps}


def make_reduce_scale_filter(details, resolution="original"):
    """FFmpeg scale filter when the target resolution is smaller than the video, or []."""
    short = min(details["width"], details["height"])
    if short <= SHORT_SIDES.get(str(resolution), short):
        return []
    return make_scale_filter(details["width"], details["height"], resolution)


def _estimate_size(details, video_kbps, audio_kbps):
    """Size of the new file with those bitrates and whether the saving is small."""
    size = (video_kbps + audio_kbps) * 1000 / 8 * details["duration"] * 1.01  # +1 % for the MP4 container
    size = min(size, details["bytes"])
    return {"estimate": size, "small": size > details["bytes"] * REDUCE_SMALL_SAVING}


def plan_reduction(details, mode, resolution="original"):
    """What the new file will be: top video bitrate, how the audio is treated and the estimated size."""
    short = min(details["width"], details["height"]) or 720
    short = min(short, SHORT_SIDES.get(str(resolution), short))
    target = next(row for row in REDUCE_TARGETS if short <= row[0])[1 if mode == "max" else 2]
    if details["fps"] > 40:
        target *= 1.4  # 50/60 frames per second need more
    source = details["video_kbps"] or target
    # Never more than the original: the new file must always weigh less.
    video_kbps = min(target, source * (0.80 if mode == "max" else 0.90))
    copy_audio = details["sound"] in (None, "aac") and details["audio_kbps"] <= REDUCE_AUDIO_KBPS * 1.3
    audio_kbps = 0 if details["sound"] is None else (details["audio_kbps"] if copy_audio else REDUCE_AUDIO_KBPS)
    return {"video_kbps": video_kbps, "copy_audio": copy_audio, "audio_kbps": audio_kbps, "measured": False,
            **_estimate_size(details, video_kbps, audio_kbps)}


def build_video_args(name, video_args, plan):
    """Encoder options plus the top bitrate. Intel (QSV) quality mode does not accept a top
    bitrate: there the 90 % check in reduce_video protects."""
    top = round(plan["video_kbps"] * 1.15)
    limit = [] if "qsv" in name else ["-maxrate", f"{top}k", "-bufsize", f"{top * 2}k"]
    return [*video_args, *limit]


def _wait_for(process, cancelled, timeout):
    """Waits for a program to end. Returns False if it had to be stopped."""
    deadline = time.monotonic() + timeout
    try:
        while process.poll() is None:
            if cancelled() or time.monotonic() > deadline:
                return False
            time.sleep(0.05)
        return True
    finally:
        stop_process(process)


def measure_piece(args, cancelled, timeout=600):
    """Runs one test encode writing to a temporary file. Returns its size, or None if it fails
    or is cancelled. The output is not kept in memory."""
    with tempfile.TemporaryFile() as output:
        try:
            process = subprocess.Popen([find_tool("ffmpeg") or "ffmpeg", *args], stdout=output,
                                       stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
        except OSError:
            return None
        if not _wait_for(process, cancelled, timeout) or process.returncode != 0:
            return None
        return os.fstat(output.fileno()).st_size or None


def _remove_tag(args):
    """The MP4 tag is not valid in the test container."""
    if "-tag:v" not in args:
        return args
    index = args.index("-tag:v")
    return args[:index] + args[index + 2:]


def _measure_kbps(path, pieces, length, args, cancelled):
    """Average bitrate of the test pieces, or None if one fails or it is cancelled."""
    size = 0
    for start in pieces:
        piece = None if cancelled() else measure_piece(
            ["-v", "error", "-ss", f"{start:.2f}", "-i", str(path), "-t", f"{length:.2f}",
             "-map", "0:v:0", "-an", *args, "-f", "matroska", "pipe:1"], cancelled)
        if not piece:
            return None
        size += piece
    # Each piece starts with a full picture, a bit heavier than the rest: -3 %.
    return size * 8 / (length * len(pieces)) / 1000 * 0.97


def estimate_from_samples(path, details, mode, cancelled=lambda: False, resolution="original"):
    """Estimated size measured on the real video: three short pieces (beginning, middle and
    end) are compressed with the same settings and their size is scaled to the whole video.
    A quick sum from the bitrate alone fails: a talk with a still camera shrinks a lot,
    a video with a lot of movement very little. Returns the plan (see plan_reduction) with
    "estimate" and "small" measured, the plain plan if the pieces fail, or None if cancelled."""
    plan = plan_reduction(details, mode, resolution)
    duration = details["duration"]
    if not duration:
        return plan
    pieces, length = [0.0], duration
    if duration > SAMPLE_SECONDS * 4:
        length = SAMPLE_SECONDS
        pieces = [duration * share - length / 2 for share in (0.2, 0.5, 0.8)]
    scale = make_reduce_scale_filter(details, resolution)
    for name, video_args in choose_reduce_encoders(mode):
        args = [*scale, *_remove_tag(build_video_args(name, video_args, plan))]
        video_kbps = _measure_kbps(path, pieces, length, args, cancelled)
        if cancelled():
            return None
        if video_kbps:
            return {**plan, "measured": True, **_estimate_size(details, video_kbps, plan["audio_kbps"])}
    return plan


def read_thumbnail(path, duration, height=96):
    """A frame of the video as PNG bytes (for the preview on screen). None if it fails."""
    try:
        result = run_tool("ffmpeg", "-v", "error", "-ss", f"{choose_cover_moment(duration):.2f}", "-i", str(path),
                          "-frames:v", "1", "-vf", f"scale=-2:{height}", "-f", "image2pipe", "-vcodec", "png",
                          "pipe:1", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 and result.stdout else None


def _save_frame(source, cover, duration):
    """Saves a frame of the video as a picture. Returns whether there is one."""
    run_tool("ffmpeg", "-y", "-v", "error", "-ss", f"{choose_cover_moment(duration):.2f}", "-i", str(source),
             "-frames:v", "1", "-vf", "scale=-2:min(ih\\,720)", "-q:v", "3", str(cover), timeout=60)
    return cover.exists() and cover.stat().st_size > 0


def _attach_cover(video, cover, covered):
    """Replaces the video with a copy that has the picture inside, if the copy is complete."""
    done = run_tool("ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(cover),
                    "-map", "0", "-map", "1", "-c", "copy", "-disposition:v:1", "attached_pic",
                    "-movflags", "+faststart", str(covered), timeout=1800)
    if done.returncode == 0 and covered.exists() and covered.stat().st_size >= video.stat().st_size:
        covered.replace(video)


def add_cover(source, video, duration):
    """Puts a frame of the video inside the MP4 as its cover, so Windows shows a picture
    even without the paid HEVC extension. If anything fails, the video stays as it is."""
    cover = make_temp_path(video, ".jpg")
    covered = make_temp_path(video, ".mp4")
    try:
        if _save_frame(source, cover, duration):
            _attach_cover(video, cover, covered)
    except (OSError, subprocess.TimeoutExpired):
        pass  # the cover is only an extra
    finally:
        cover.unlink(missing_ok=True)
        covered.unlink(missing_ok=True)


def choose_reduced_path(path):
    """Free name for the new file next to the original: name_reducido.mp4, name_reducido_02.mp4..."""
    path = Path(path)
    stem = path.stem + translate("reduced_suffix")
    target = path.with_name(stem + ".mp4")
    number = 2
    while target.exists():
        target = path.with_name(f"{stem}_{number:02d}.mp4")
        number += 1
    return target


@dataclass
class ReduceResult:
    """How it ended. If it fails, reason is "cancelled", "not_worth" or the FFmpeg error."""

    ok: bool
    target: Path | None = None  # the new file
    before: int = 0  # bytes
    after: int = 0
    reason: str = ""


class ReduceConversion(Conversion):
    """Tells the window which part of the computer does the work."""

    def on_start(self, name):
        self.notify("encoder", name)
        self.notify("progress", 0)

    def on_failure(self, name):
        self.notify("log", translate("reduce_retry", name=name))


class Reduction:
    """The compression of one video, from the original to the finished file."""

    def __init__(self, path, mode, resolution, notify, cancelled):
        self.path, self.mode, self.resolution = Path(path), mode, resolution
        self.notify, self.cancelled = notify, cancelled
        self.details = read_video_details(path)

    def run(self):
        target = choose_reduced_path(self.path)
        encoders = choose_reduce_encoders(self.mode)
        if not encoders:
            return self.make_result(target, reason=translate("reduce_no_encoder"))
        temporary = make_temp_path(target, ".mp4")
        try:
            reason = self.compress(temporary, encoders) or self.check(temporary)
            after = temporary.stat().st_size if temporary.exists() else 0
            if not reason:
                temporary.replace(target)
                self.notify("progress", 100)
        finally:
            temporary.unlink(missing_ok=True)
        return self.make_result(target, after, reason)

    def make_result(self, target, after=0, reason=""):
        return ReduceResult(not reason, target, self.details["bytes"], after, reason)

    def compress(self, temporary, encoders):
        """Compresses the video into the temporary file. Returns the reason if it fails."""
        plan = plan_reduction(self.details, self.mode, self.resolution)
        scale = make_reduce_scale_filter(self.details, self.resolution)
        audio = ["-c:a", "copy"] if plan["copy_audio"] else ["-c:a", "aac", "-b:a", f"{REDUCE_AUDIO_KBPS}k"]
        conversion = ReduceConversion(self.path, temporary, self.details["duration"], self.notify, self.cancelled)
        # Top bitrate: the quality setting decides, but never above it (so the file shrinks).
        encoder = conversion.run(encoders, lambda name, video_args: [
            *scale, *build_video_args(name, video_args, plan), *audio])
        if self.cancelled():
            return "cancelled"
        return "" if encoder else conversion.error.strip()[-300:] or "ffmpeg"

    def check(self, temporary):
        """Finishes the file if it is worth keeping. Returns the reason if it is not."""
        if temporary.stat().st_size > self.details["bytes"] * REDUCE_WORTH_IT:
            # The video was already well compressed: keeping a copy almost as big makes no sense.
            return "not_worth"
        if self.mode == "max":
            self.notify("cover", "")
            add_cover(self.path, temporary, self.details["duration"])
        return "cancelled" if self.cancelled() else ""


def reduce_video(path, mode, notify, cancelled=lambda: False, resolution="original"):
    """Compresses a video into a new MP4 next to it. The original is never touched."""
    return Reduction(path, mode, resolution, notify, cancelled).run()
