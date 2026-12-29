"""Listening to a video with AI (Whisper) to write down what is said.

License: GPL-3.0-or-later (see LICENSE).
"""
from idiomas import translate

from .config import MODELS, WHISPER_MODEL, WHISPER_MODELS
from .ffmpeg import run_tool

SAMPLE_RATE = 16000


def choose_whisper_model(name):
    """Returns the requested model if known, or the default one."""
    return name if name in WHISPER_MODELS else WHISPER_MODEL


def load_audio(media):
    """Audio as Whisper wants it (16 kHz mono), extracted with FFmpeg.
    (Whisper's own reader breaks with recent versions of PyAV.)"""
    import numpy as np
    result = run_tool("ffmpeg", "-nostdin", "-v", "error", "-i", str(media), "-vn", "-f", "s16le",
                      "-ac", "1", "-ar", str(SAMPLE_RATE), "-")
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip()[-300:] or "ffmpeg")
    return np.frombuffer(result.stdout, np.int16).astype(np.float32) / 32768.0


def _has_nvidia_card():
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception:
        return False


class Whisper:
    """Keeps the last model in memory, so the next video does not load it again."""

    def __init__(self):
        self.name = self.model = self.device = None

    def load(self, name, device):
        from faster_whisper import WhisperModel
        self.model = WhisperModel(name, device=device, compute_type="float16" if device == "cuda" else "int8",
                                  download_root=str(MODELS))
        self.name, self.device = name, device

    def prepare(self, name, notify):
        """Loads that model. Uses an NVIDIA card if it works; otherwise the CPU."""
        if self.name == name:
            return
        if not any(MODELS.glob("models--*whisper-" + name)):
            notify("status", translate("ai_model_download"))
            notify("log", translate("ai_model_download"))
        if _has_nvidia_card():
            try:
                self.load(name, "cuda")
                return
            except Exception:
                pass  # the card cannot run it: the CPU can
        self.load(name, "cpu")

    def listen(self, audio, notify, cancelled):
        """Returns (language, [(start, end, text)]) or None if stopped."""
        segments, info = self.model.transcribe(audio, vad_filter=True)
        duration = len(audio) / SAMPLE_RATE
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

    def transcribe(self, media, notify, cancelled, model_name=WHISPER_MODEL):
        """Listens to the file. Returns (language, [(start, end, text)]) or None if stopped."""
        audio = load_audio(media)
        self.prepare(choose_whisper_model(model_name), notify)
        try:
            return self.listen(audio, notify, cancelled)
        except Exception:
            if self.device != "cuda":
                raise
        # The graphics card failed (missing CUDA parts): try again on the CPU.
        self.load(self.name, "cpu")
        return self.listen(audio, notify, cancelled)


whisper = Whisper()
