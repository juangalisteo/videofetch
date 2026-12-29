"""Reduce size screen · the slow work, done without freezing the window. Nothing is drawn here.

License: GPL-3.0-or-later (see LICENSE).
"""
from ..config import VIDEO_TYPES
from ..reduce import (
    ReduceResult,
    estimate_from_samples,
    plan_reduction,
    read_thumbnail,
    read_video_details,
    reduce_video,
)
from .app import run_in_background


def read_video(path, picture_height, wanted):
    """Returns (data, picture) of the video; None in what there is not or is no longer wanted."""
    if not path.is_file() or path.suffix.lower() not in VIDEO_TYPES:
        return None, None
    details = read_video_details(path)
    if not details["video"] or not wanted():
        return details, None
    return details, read_thumbnail(path, details["duration"], height=picture_height)


class VideoReader:
    """Reads the data of the chosen video. If another one is chosen meanwhile, only the last counts."""

    def __init__(self, events, on_ready):
        self.events, self.on_ready = events, on_ready
        self.reading = False
        self._turn = 0
        events.subscribe("reduce_loaded", lambda value: self._on_loaded(*value))

    def read(self, path, picture_height):
        self.reading = True
        self._turn += 1
        run_in_background(self._run_read, self._turn, path, picture_height)

    def forget(self):
        """The one being read is no longer needed."""
        self.reading = False
        self._turn += 1

    def _run_read(self, turn, path, picture_height):
        try:
            details, picture = read_video(path, picture_height, wanted=lambda: turn == self._turn)
        except Exception:
            details = picture = None
        self.events.put("reduce_loaded", (turn, path, details, picture))

    def _on_loaded(self, turn, path, details, picture):
        if turn == self._turn:
            self.reading = False
            self.on_ready(path, details if details and details["video"] else None, picture)


class Estimator:
    """Measures the size of the new file on the video itself (3 short test pieces)."""

    def __init__(self, events, on_ready):
        self.events, self.on_ready = events, on_ready
        self._measured = {}  # (video, mode, resolution) -> plan, so it is not measured twice
        self._turn = 0  # a newer estimate (or a reduction) makes the older one stop
        events.subscribe("reduce_estimate", lambda value: self._on_ready(*value))

    def find_known(self, path, mode, resolution):
        return self._measured.get((str(path), mode, resolution))

    def stop(self):
        self._turn += 1

    def start(self, path, details, mode, resolution):
        self.stop()
        run_in_background(self._run_estimate, self._turn, path, details, mode, resolution)

    def _run_estimate(self, turn, path, details, mode, resolution):
        try:
            plan = estimate_from_samples(path, details, mode, cancelled=lambda: turn != self._turn,
                                         resolution=resolution)
        except Exception:
            plan = plan_reduction(details, mode, resolution)
        if plan is not None:
            self.events.put("reduce_estimate", (turn, (str(path), mode, resolution), plan))

    def _on_ready(self, turn, key, plan):
        if plan["measured"]:
            self._measured[key] = plan
        if turn == self._turn:
            self.on_ready(plan)


def reduce_in_background(events, path, mode, resolution, cancelled):
    """The news arrive as reduce_progress, reduce_encoder, reduce_cover, log and, at the end, reduce_done."""
    def notify(kind, value=""):
        events.put(kind if kind == "log" else "reduce_" + kind, value)

    def work():
        try:
            result = reduce_video(path, mode, notify, cancelled=cancelled, resolution=resolution)
        except Exception as exc:
            result = ReduceResult(False, reason=str(exc))
        events.put("reduce_done", result)

    run_in_background(work)
