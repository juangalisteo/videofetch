"""History screen.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from idiomas import translate

from ..history import clear_history, load_history, remove_history
from ..links import fix_link
from .app import Page
from .buttons import Button
from .containers import Panel, create_row
from .drawing import NameLabel, create_label
from .theme import colors, scale
from .windows import open_path

OPENABLE = {
    ".mp4", ".mkv", ".webm", ".mov", ".m4v", ".avi", ".m4a", ".mp3",
    ".opus", ".ogg", ".wav", ".aac", ".flac", ".srt", ".vtt", ".ass", ".lrc",
}


class HistoryPage(Page):
    """on_use_link(url) is called to download a video again."""

    title, subtitle = "history", "history_subtitle"

    def __init__(self, app, on_use_link):
        super().__init__(app)
        self.on_use_link = on_use_link

    def build(self, frame):
        head = create_row(frame, pady=(0, scale(12)))
        Button(head, translate("history_clear"), self.clear, height=32, padx=12).pack(side="right")
        Button(head, translate("history_refresh"), self.reload, height=32, padx=12, kind="ghost").pack(
            side="right", padx=(0, scale(6)))
        self.list = tk.Frame(frame, bg=colors.BG)
        self.list.pack(fill="both", expand=True)
        self.reload()

    def show(self):
        self.reload()
        super().show()

    def reload(self):
        for child in self.list.winfo_children():
            child.destroy()
        entries = load_history()
        for entry in entries:
            self._add_entry(entry)
        if not entries:
            panel = Panel(self.list)
            panel.pack(fill="x")
            create_label(panel.inner, translate("history_empty"), "body", colors.MUTED).pack(anchor="w")

    def _add_entry(self, entry):
        panel = Panel(self.list, pad=12)
        panel.pack(fill="x", pady=(0, scale(8)))
        line = create_row(panel.inner)
        # Packed first, so a long name never covers the buttons.
        actions = tk.Frame(line, bg=colors.SURFACE)
        actions.pack(side="right", padx=(scale(12), 0))
        text = tk.Frame(line, bg=colors.SURFACE)
        text.pack(side="left", fill="x", expand=True)
        NameLabel(text, Path(entry["file"]).name or "—").pack(fill="x")
        create_label(text, entry["time"].replace("T", " ")[:16], "small", colors.MUTED).pack(
            anchor="w", pady=(scale(2), 0))
        for text_key, action, kind, gap in (("history_remove", self.remove, "ghost", 4),
                                            ("history_use_link", self.use_link, "ghost", 4),
                                            ("open_file", self.open_file, "secondary", 4),
                                            ("open_folder", self.open_folder, "secondary", 0)):
            button = Button(actions, translate(text_key), lambda action=action: action(entry), height=30, padx=10,
                            kind=kind)
            button.pack(side="right", padx=(scale(gap), 0))

    def _show_message(self, text_key):
        messagebox.showinfo(translate("history_title"), translate(text_key), parent=self.app.root)

    def remove(self, entry):
        remove_history(entry["file"])
        self.reload()

    def clear(self):
        if messagebox.askyesno(translate("history_title"), translate("history_clear_confirm"), parent=self.app.root):
            clear_history()
            self.reload()

    def open_folder(self, entry):
        folder = Path(entry["file"]).parent
        if folder.is_dir():
            open_path(folder)
        else:
            self._show_message("history_missing")

    def open_file(self, entry):
        media = Path(entry["file"])
        if media.is_file() and media.suffix.lower() in OPENABLE:
            open_path(media)
        else:
            self._show_message("history_missing")

    def use_link(self, entry):
        url = fix_link(entry["url"])
        if not url:
            self._show_message("history_no_link")
        elif not (self.app.state.busy or self.app.state.checking):
            self.on_use_link(url)
