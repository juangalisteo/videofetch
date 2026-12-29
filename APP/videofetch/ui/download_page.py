"""Download screen.

License: GPL-3.0-or-later (see LICENSE).
"""
import threading
import tkinter as tk
from tkinter import messagebox

from idiomas import translate

from ..batch import BatchDownload
from ..ffmpeg import find_tool
from ..links import clean_lines, fix_link, keep_failed_lines, shorten_link
from ..request import DownloadRequest
from ..texts import format_download_stats
from .activity_log import ActivityLog
from .app import Page, run_in_background
from .buttons import Button
from .containers import StatusLine, create_card, create_row, get_usable_height, set_height
from .destination_card import DestinationCard
from .drawing import create_label
from .links_card import LinksCard
from .names_card import NamesCard, TypedNames
from .theme import colors, scale

TITLE = "VideoFetch"


class DownloadPage(Page):
    title, subtitle = "download", "subtitle"

    def __init__(self, app, on_reduce):
        super().__init__(app)
        self.on_reduce = on_reduce
        self.typed = TypedNames()
        self.cancel = threading.Event()
        self.note = None  # extra sentence for the end, such as "the site offers nothing better"
        app.events.subscribe("log", lambda text: self.log.write(text))
        app.events.subscribe("status", self._on_status)
        app.events.subscribe("progress", self._on_progress)
        app.events.subscribe("stats", lambda value: self.status.stats.set(format_download_stats(*value)))
        app.events.subscribe("note", lambda text: setattr(self, "note", text))
        app.events.subscribe("done", self.finish)

    # ── Drawing ──
    def build(self, frame):
        self.links = LinksCard(create_card(frame), self.app, self._on_links, self._on_submit)
        names = create_card(frame, pad=18, gap=12).inner
        create_label(names, translate("file_name"), "brand").pack(anchor="w", pady=(0, scale(10)))
        self.names = NamesCard(names, self.app, self.typed, self._on_submit)
        self.names.show([])
        self.destination = DestinationCard(create_card(frame, pad=18, gap=12).inner, self.app)
        self._build_status(create_card(frame, pad=18, gap=12).inner)
        self.log = ActivityLog(frame)
        self.show_summary()

    def _build_status(self, body):
        self.status = StatusLine(body, translate("ready"), bar_pady=(scale(10), 0), with_stats=True)
        self.summary = tk.StringVar()
        create_label(body, textvariable=self.summary, font="small", fg=colors.MUTED).pack(
            anchor="w", pady=(scale(10), 0))
        actions = create_row(body, pady=(scale(14), 0))
        self.log_button = Button(actions, translate("show_activity"), self.toggle_log, kind="ghost", height=36, padx=12)
        self.log_button.pack(side="left")
        self.reduce_button = Button(actions, translate("reduce_button"), self.on_reduce, height=36, padx=14)
        self.reduce_button.pack(side="left", padx=(scale(6), 0))
        self.start_button = Button(actions, translate("download"), self.start, kind="primary", height=40, padx=24)
        self.start_button.pack(side="right")
        self.stop_button = Button(actions, translate("stop"), self.stop, height=40, padx=18)
        self.stop_button.pack(side="right", padx=(0, scale(8)))

    def show_summary(self):
        self.summary.set(self.app.preferences.describe())

    def refresh(self):
        state = self.app.state
        free = not (state.downloading or state.updating)
        for part in (self.links, self.names, self.destination, self.start_button, self.reduce_button):
            part.set_enabled(free)
        self.stop_button.set_enabled(state.downloading and not self.cancel.is_set())

    def take_snapshot(self):
        """What must not be lost when the widgets are created again."""
        return {"lines": int(self.links.box.cget("height")), "links": self.links.text, "log": self.log.text,
                "log_visible": self.log.visible}

    def restore(self, kept):
        self.links.box.configure(height=kept["lines"])
        self.links.box.insert("1.0", kept["links"])
        self.log.restore(kept["log"])
        if kept["log_visible"]:
            self.toggle_log()
        self.relayout()

    # ── Height ──
    def measure_required_height(self):
        """Real height the window needs (rounded cards are measured separately)."""
        for _ in range(2):
            self.app.root.update_idletasks()
            self.links.fit()
            self.names.fit()
            if self.log.visible:
                self.log.fit()
        self.app.root.update_idletasks()
        return self.area.measure_height()

    def shrink_links_box(self):
        """On short screens, the links box has fewer lines. Returns the height needed."""
        for lines in (5, 4, 3):
            self.links.box.configure(height=lines)
            needed = self.measure_required_height()
            if needed <= get_usable_height(self.app.root):
                break
        return needed

    def relayout(self):
        """Recalculates heights when the content changes (more boxes, activity...)."""
        self.measure_required_height()
        self.area.refresh()

    def _make_room(self):
        """The window grows if more name boxes would leave the Download button out of sight."""
        root = self.app.root
        root.update_idletasks()
        if not self.area.winfo_ismapped():
            return
        needed = min(get_usable_height(root), self._add_header(self.area.measure_height()))
        if needed > root.winfo_height():
            set_height(root, needed)

    def _add_header(self, height):
        """Height of the whole window when this screen needs that much."""
        # Measured on what holds the screens, because this one may be hidden (language change in Settings).
        return height + self.app.root.winfo_height() - self.area.master.winfo_height()

    def toggle_log(self):
        if self.log.visible:
            self.log.pack_forget()
            self.log_button.set_text(translate("show_activity"))
            height = self._add_header(self.measure_required_height())  # back to the window's normal height
        else:
            self.log.pack(fill="x", pady=(scale(14), 0))
            self.log_button.set_text(translate("hide_activity"))
            height = max(self.app.root.winfo_height(), self._add_header(self.measure_required_height()))
        self.area.refresh()
        set_height(self.app.root, height)

    # ── Links ──
    def _on_links(self, lines):
        if self.names.show(lines):
            self.relayout()
            self.app.root.after_idle(self._make_room)  # once the screen is in sight: links also come from Search

    def _on_submit(self, _event=None):
        self.start()
        return "break"

    # ── News from the download ──
    def _on_status(self, text):
        if not self.cancel.is_set():
            self.status.show(text)

    def _on_progress(self, value):
        self.status.set_progress(value)
        self.app.root.title(f"{TITLE} · {value:.0f} %")

    # ── Download ──
    def _read_typed_links(self):
        """Ready-to-download link -> line as the user typed it (name boxes use it).
        Returns None, and says why, if there is nothing to download."""
        lines = self.links.lines
        if not lines:
            messagebox.showinfo(translate("no_links_title"), translate("no_links"))
            return None
        typed = {}
        for line in lines:
            url = fix_link(line)
            if not url:
                messagebox.showinfo(translate("bad_link_title"), translate("bad_link", link=shorten_link(line, 70)))
                return None
            typed.setdefault(url, line)
        return typed

    def _build_requests(self, typed, output):
        chosen = self.app.preferences
        names = {url: self.typed.get(line) for url, line in typed.items()}
        if len(names) == 1:
            names = {url: name or self.typed.get("") for url, name in names.items()}
        return [DownloadRequest(url, output, chosen.quality.value, chosen.audio, custom_name=name or None,
                                browser=chosen.browser.value, playlist=chosen.playlists.value,
                                subtitles=chosen.subtitle_lang.value if chosen.subtitles.value else None,
                                subtitle_model=chosen.whisper_model.value)
                for url, name in names.items()]

    def start(self):
        if self.app.state.busy:  # the shortcut works on every screen, also while a video is being reduced
            return
        typed = self._read_typed_links()
        if not typed:
            return
        if not find_tool("ffmpeg"):
            messagebox.showerror(translate("no_ffmpeg_title"), translate("no_ffmpeg"))
            return
        output = self.destination.prepare()
        if not output:
            return
        self.note = None
        self.cancel.clear()
        self.app.state.change(downloading=True)
        self.status.show(dot=colors.ACCENT)
        self.app.root.title(TITLE)
        self.status.set_progress(0, colors.ACCENT)
        self.status.stats.set("")
        self.log.clear()
        batch = BatchDownload(self._build_requests(typed, output), self.app.events.put, self.cancel.is_set)
        run_in_background(batch.run)

    def stop(self):
        self.cancel.set()
        self.status.show(translate("stopping"), colors.WARNING)
        self.status.stats.set("")
        self.refresh()

    def finish(self, result):
        """The download has ended (see batch.BatchResult)."""
        self.app.state.change(downloading=False)
        if result.failed and result.completed and not result.stopped:
            self._leave_only_failed(result.failed)
        self.status.stats.set("")
        self.app.root.title(TITLE)
        text, color = self._describe_ending(result)
        if color == colors.SUCCESS:
            self.typed.clear()
            self.status.set_progress(100)
        self.status.show(text, color)
        self.status.bar.set(self.status.bar.value, color)
        if result.completed and not result.stopped and self.app.preferences.open_when_done.value:
            self.destination.open()

    def _describe_ending(self, result):
        """Sentence and colour for the end."""
        done = translate("downloaded", count=result.completed)
        errors = translate("with_error", count=result.failures)
        if result.stopped:
            return translate("status_stopped", done=done) + (" · " + errors if result.failures else ""), colors.WARNING
        if result.failures:
            color = colors.WARNING if result.completed else colors.DANGER
            return translate("status_failed", done=done, errors=errors), color
        if self.note:
            return translate("status_note", done=done, note=self.note), colors.SUCCESS
        return translate("status_done", count=result.completed, done=done), colors.SUCCESS

    def _leave_only_failed(self, failed):
        """The box keeps the links that failed, ready to try again."""
        lines = clean_lines(self.links.text)
        remaining = keep_failed_lines(self.links.text, failed)
        if not remaining or len(remaining) == len(lines):
            return
        for line in lines:
            if line not in remaining:
                self.typed.get_variable(line).set("")
        self.links.replace("\n".join(remaining))
        self.log.write(translate("failed_only_list"))
