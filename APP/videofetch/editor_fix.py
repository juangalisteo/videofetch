"""Last step of a download: leaving an MP4 that every video editor can read.

License: GPL-3.0-or-later (see LICENSE).
"""
from pathlib import Path

from idiomas import translate

from .config import SHORT_SIDES
from .ffmpeg import Conversion, find_encoders, find_tool, make_scale_filter, read_duration, read_media
from .files import make_temp_path

VIDEO_ENCODERS = [
    # NVIDIA, Intel or AMD graphics card (much faster); otherwise, the CPU.
    ("h264_nvenc", ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0",
                    "-pix_fmt", "yuv420p"]),
    ("h264_qsv", ["-c:v", "h264_qsv", "-global_quality", "20", "-pix_fmt", "nv12"]),
    ("h264_amf", ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "18", "-qp_p", "20",
                  "-pix_fmt", "yuv420p"]),
    ("libx264", ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p"]),
]
COPY_VIDEO = [("copy", ["-c:v", "copy"])]


def read_tracks(path):
    """Codecs, number of audio tracks and resolution of the file."""
    videos, audios, _ = read_media(path, "stream=codec_type,codec_name,width,height")
    first = videos[0] if videos else {}
    return {"video": first.get("codec_name"), "sound": audios[0].get("codec_name") if audios else None,
            "audios": len(audios), "width": first.get("width") or 0, "height": first.get("height") or 0}


def find_best_offered(info):
    """Short side of the best picture the site offers, or 0 if it does not say."""
    sizes = [(f.get("width") or 0, f.get("height") or 0) for f in info.get("formats") or []
             if (f.get("vcodec") or "none") != "none"]
    return max((min(size) or size[1] for size in sizes), default=0)


class EditorFix:
    """If the MP4 is not H.264 + AAC, converts it so video editors can read it."""

    def __init__(self, notify, quality="original", cancelled=lambda: False):
        self.notify, self.quality, self.cancelled = notify, quality, cancelled

    def __call__(self, info):
        path = info.get("filepath")
        if not path or not find_tool("ffprobe") or self.cancelled():
            return
        path = Path(path)
        details = read_tracks(path)
        if not details["video"]:
            return
        self.report_quality(info, details)
        scale = self.scale(details)
        fix_video = details["video"] != "h264" or bool(scale)
        fix_audio = details["sound"] not in (None, "aac")
        extra_audio = details["audios"] > 1
        is_mp4 = path.suffix.lower() == ".mp4"
        if is_mp4 and not (fix_video or fix_audio or extra_audio):
            return
        if extra_audio and is_mp4 and not (fix_video or fix_audio):
            # Several audio tracks confuse editors: only the main one is kept.
            self.notify("log", translate("audio_tracks", count=details["audios"]))
        self.notify("status", translate("converting_status"))
        self.notify("log", translate("converting_log", ext=path.suffix[1:], video=details["video"],
                                     sound=details["sound"] or translate("no_audio")))
        self.notify("progress", 0)
        target = self.convert(path, scale, fix_video, fix_audio)
        if target is None:
            return
        if target != path:
            path.unlink(missing_ok=True)
            info["filepath"] = str(target)
            info["ext"] = "mp4"
        self.notify("progress", 100)

    def scale(self, details):
        """If the site only offered more quality than requested (e.g. a reel only in 1080p
        when you chose 720p), it is scaled down so it takes the space you expect."""
        wanted = SHORT_SIDES.get(self.quality)
        short = min(details["width"], details["height"])
        if not wanted or short <= wanted * 1.05:
            return []
        self.notify("log", translate("reduced", short=short, wanted=wanted))
        return make_scale_filter(details["width"], details["height"], self.quality)

    def convert(self, path, scale, fix_video, fix_audio):
        """Leaves the converted video as .mp4 and returns its path, or None if it is not done."""
        target = path.with_suffix(".mp4")
        temporary = make_temp_path(target, ".mp4")
        audio = ["-c:a", "aac", "-b:a", "192k"] if fix_audio else ["-c:a", "copy"]
        conversion = Conversion(path, temporary, read_duration(path), self.notify, self.cancelled)
        encoder = conversion.run(find_encoders(VIDEO_ENCODERS) if fix_video else COPY_VIDEO,
                                 lambda name, video_args: [*scale, *video_args, *audio])
        if encoder and fix_video:
            self.notify("log", translate("converted_with", name=encoder))
        if self.cancelled() or not encoder:
            temporary.unlink(missing_ok=True)
            if not self.cancelled():
                self.notify("log", translate("convert_failed") + conversion.error.strip()[-300:])
            return None
        temporary.replace(target)
        return target

    def report_quality(self, info, details):
        """Reports the real quality obtained and whether the site offers nothing better."""
        width, height = details["width"], details["height"]
        short = min(width, height) or max(width, height)
        if not short:
            return
        self.notify("log", translate("resolution", w=width, h=height, short=short))
        best = find_best_offered(info)
        if short < min(SHORT_SIDES.get(self.quality, 720), 720) and best <= short:
            self.notify("note", translate("max_offered", short=short))
