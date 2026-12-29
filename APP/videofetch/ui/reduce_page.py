"""Reduce size screen: compressing a video that is already on the computer.

License: GPL-3.0-or-later (see LICENSE).
"""
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

from idiomas import translate

from ..config import ROOT, VIDEO_TYPES
from ..ffmpeg import find_tool
from ..reduce import choose_reduced_path, plan_reduction
from .app import Page
from .buttons import Button
from .containers import Panel, StatusLine, create_card, create_row, set_height
from .drawing import create_eyebrow, create_label, list_widgets
from .drop_target import DropTarget
from .reduce_parts import OptionsBox, ResultBox, VideoBox
from .reduce_work import Estimator, VideoReader, reduce_in_background
from .theme import colors, scale
from .windows import open_path


def get_device_key(encoder):
    """Encoder name -> text key of the part of the computer that does the work."""
    if "nvenc" in encoder:
        return "device_nvidia"
    if "qsv" in encoder:
        return "device_intel"
    if "amf" in encoder:
        return "device_amd"
    return "device_cpu"


def say_not_a_video():
    messagebox.showinfo(translate("not_a_video_title"), translate("not_a_video"))


class ReducePage(Page):
    """on_back returns to the download screen; default_folder() is where the videos usually are."""

    title, subtitle = "reduce_title", "reduce_lead"

    def __init__(self, app, on_back, default_folder):
        super().__init__(app)
        self.on_back, self.default_folder = on_back, default_folder
        self.path = self.details = self.result_path = None
        self.status_before = ""
        self.device = ""
        self.cancel = threading.Event()
        self.drop = None
        self.reader = VideoReader(app.events, self._on_video_read)
        self.estimator = Estimator(app.events, self._on_estimated)
        app.events.subscribe("reduce_progress", lambda value: self.status.set_progress(value))
        app.events.subscribe("reduce_encoder", self._on_encoder_chosen)
        app.events.subscribe("reduce_cover", lambda _: self.status.show(translate("reduce_cover")))
        app.events.subscribe("reduce_done", self._finish)

    # ── Drawing ──
    def build(self, frame):
        if self.drop is None:
            self.drop = DropTarget(self.app.root, lambda inside: self.video.set_drop_hover(inside), self._handle_drop)
        create_label(frame, translate("reduce_lead"), "body", colors.MUTED).pack(anchor="w", pady=(0, scale(16)))
        body = create_card(frame).inner
        create_eyebrow(body, "01", translate("reduce_video")).pack(anchor="w", pady=(0, scale(12)))
        self.video = VideoBox(body, self.choose, self.drop.available)
        self.options = OptionsBox(body, self.app.preferences, self._on_options_changed, self.open_folder)
        self.status = StatusLine(frame, row_pady=(scale(26), scale(10)))
        self.result = ResultBox(frame)
        self.actions = create_row(frame, pady=(scale(22), 0))
        self.back_button = Button(self.actions, "‹  " + translate("back"), self.on_back, height=40, padx=16)
        self.back_button.pack(side="left")
        self.start_button = Button(self.actions, translate("reduce_button"), self.start, kind="primary",
                                   height=44, padx=26)
        self.stop_button = Button(self.actions, translate("cancel"), self.stop, height=44, padx=20)
        self.show_empty()

    def show(self):
        super().show()
        self.relayout()

    def forget(self):
        """The screen is drawn again next time (language or theme change)."""
        if self.area is not None:
            self.reader.forget()
            self.estimator.stop()
            self.area.destroy()
            self.area = None

    def relayout(self):
        for _ in range(2):
            self.app.root.update_idletasks()
            for panel in [widget for widget in list_widgets(self.area.content) if isinstance(widget, Panel)]:
                panel.fit()
        self.area.refresh()
        # The window grows if the screen needs more room (never taller than the screen).
        if self.area.winfo_manager() and self.area.measure_height() > self.app.root.winfo_height():
            set_height(self.app.root, self.area.measure_height())

    def _set_action(self, button=None):
        """Only one of the buttons on the right is seen: start, stop or none."""
        self.start_button.pack_forget()
        self.stop_button.pack_forget()
        if button:
            button.set_enabled(True)
            button.pack(side="right")

    def _show_idle(self, text, dot):
        """Status with nothing under way."""
        self.status.show(text, dot)
        self.status.set_progress(0, colors.ACCENT, percent=False)

    # ── Choosing the video ──
    def show_empty(self):
        """No video yet: the drop zone and the Choose video button."""
        self.path = self.details = self.result_path = None
        self.reader.forget()
        self.estimator.stop()
        self.video.show_empty()
        self.options.frame.pack_forget()
        self.result.hide()
        self._set_action()
        self._show_idle(translate("reduce_empty"), colors.FAINT)
        self.drop.register(self.area)
        self.relayout()

    @property
    def folder(self):
        return self.path.parent if self.path else self.default_folder()

    def choose(self):
        chosen = filedialog.askopenfilename(
            parent=self.app.root, title=translate("choose_title"),
            initialdir=str(self.folder if self.folder.exists() else ROOT),
            filetypes=[(translate("video_files"), " ".join("*" + ext for ext in VIDEO_TYPES)),
                       (translate("all_files"), "*.*")])
        if chosen:
            self.load(chosen)

    def _handle_drop(self, path):
        if self.app.state.reducing:
            return False
        # After the drop has finished, so Windows does not wait for us.
        self.app.root.after(10, lambda: self.load(path) if path else say_not_a_video())
        return True

    def load(self, path):
        """Reads the chosen video in the background, so the window does not freeze."""
        if self.app.state.reducing:
            return
        if not find_tool("ffmpeg") or not find_tool("ffprobe"):
            messagebox.showerror(translate("no_ffmpeg_title"), translate("no_ffmpeg"))
            return
        if not self.reader.reading:
            self.status_before = self.status.text.get()
        self.start_button.set_enabled(False)
        self.status.show(translate("reduce_loading"))
        self.reader.read(Path(path), scale(72))

    def _on_video_read(self, path, details, picture):
        """details is None if it is not a video."""
        self.start_button.set_enabled(True)
        if details is None:
            self.status.show(self.status_before)
            say_not_a_video()
        else:
            self.show_video(path, details, picture)

    def show_video(self, path, details, picture):
        """Shows the data of the video, the options and the Reduce size button."""
        self.path, self.details = path, details
        self.video.show_video(path, details, picture)
        self.options.frame.pack(fill="x")
        self.result.hide()
        self._set_action(self.start_button)
        self._on_options_changed()
        self._show_idle(translate("reduce_ready"), colors.SUCCESS)
        self.drop.register(self.area)
        self.relayout()

    # ── Estimate ──
    @property
    def _chosen(self):
        chosen = self.app.preferences
        return chosen.reduce_mode.value, chosen.reduce_resolution.value

    def _on_options_changed(self):
        self.estimator.stop()
        self.options.target.set(choose_reduced_path(self.path).name)
        known = self.estimator.find_known(self.path, *self._chosen)
        if known:
            self._on_estimated(known)
        else:
            self.options.show_estimating()
            self.estimator.start(self.path, self.details, *self._chosen)

    def _on_estimated(self, plan):
        self.options.show_estimate(plan, self.details["bytes"])

    # ── Work ──
    def start(self):
        state = self.app.state
        if state.reducing or state.downloading or self.reader.reading or not self.path:
            return
        if not self.path.exists():
            say_not_a_video()
            self.show_empty()
            return
        mode, resolution = self._chosen
        self.cancel.clear()
        self.estimator.stop()  # the graphics card is needed now
        if not self.estimator.find_known(self.path, mode, resolution):
            self._on_estimated(plan_reduction(self.details, mode, resolution))
        self._set_working(True)
        self._set_action(self.stop_button)
        self.result.hide()
        self.device = translate("device_cpu")
        self.status.show(translate("reducing_with", device=self.device), colors.ACCENT)
        self.status.set_progress(0, colors.ACCENT)
        self.app.events.log(f"— {translate('reduce_title')}: {self.path.name} "
                            f"({translate('mode_' + mode)}, {self.options.resolution_hint.get()})")
        reduce_in_background(self.app.events, self.path, mode, resolution, self.cancel.is_set)

    def _set_working(self, working):
        self.app.state.change(reducing=working)
        for part in (self.options, self.back_button, self.video):
            part.set_enabled(not working)

    def stop(self):
        self.cancel.set()
        self.status.show(translate("reduce_cancelling"), colors.WARNING)
        self.stop_button.set_enabled(False)

    def _on_encoder_chosen(self, encoder):
        self.device = translate(get_device_key(encoder))
        if not self.cancel.is_set():
            self.status.show(translate("reducing_with", device=self.device))

    def _finish(self, result):
        self._set_working(False)
        if result.ok:
            self._show_done(result)
            return
        self._set_action(self.start_button)
        if result.reason == "cancelled":
            self._show_idle(translate("reduce_cancelled"), colors.WARNING)
        elif result.reason == "not_worth":
            self._show_idle(translate("reduce_not_worth"), colors.WARNING)
            messagebox.showinfo(translate("reduce_title"), translate("reduce_not_worth"))
        else:
            self._show_idle(translate("reduce_failed"), colors.DANGER)
            self.app.events.log(translate("reduce_failed") + ": " + result.reason)
            messagebox.showerror(translate("reduce_failed"),
                                 translate("reduce_failed_text", error=result.reason or "?"))
        self._on_options_changed()

    def _show_done(self, result):
        self._set_action()
        text = translate("reduce_done", device=self.device)
        self.status.show(text, colors.SUCCESS)
        self.status.set_progress(100, colors.SUCCESS)
        self.app.events.log(f"{text} · {result.target.name}")
        self.options.target.set(result.target.name)  # the file just saved, not the next free name
        self.result_path = result.target
        self.result.show(result, [(translate("open_folder"), self.open_folder, "primary"),
                                  (translate("open_file"), self.open_result, "secondary"),
                                  (translate("reduce_another"), self.show_empty, "secondary")], before=self.actions)
        self.drop.register(self.area)
        self.relayout()
        self.app.root.after(50, lambda: self.area.canvas.yview_moveto(1.0))

    def open_folder(self):
        self.folder.mkdir(exist_ok=True)
        open_path(self.folder)

    def open_result(self):
        if self.result_path and self.result_path.is_file():
            open_path(self.result_path)
