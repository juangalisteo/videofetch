"""Download screen · folder where the videos are saved.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from idiomas import translate

from ..config import DOWNLOADS, ROOT
from ..files import prepare_destination
from ..texts import shorten_name
from .buttons import Button
from .containers import create_row
from .controls import Toggle
from .drawing import create_label
from .theme import scale
from .windows import open_path


def describe_destination(folder):
    return "VIDEOFETCH \\ DOWNLOADS" if folder == DOWNLOADS else shorten_name(str(folder), 56)


def parse_destination(value):
    """The saved folder if it is a full path; otherwise, DOWNLOADS."""
    if isinstance(value, str) and value.strip():
        path = Path(value).expanduser()
        if path.is_absolute():
            return path
    return DOWNLOADS


class DestinationCard:
    def __init__(self, parent, app):
        self.app = app
        self.folder = parse_destination(app.store.get("destination"))
        head = create_row(parent)
        create_label(head, translate("destination"), "brand").pack(side="left")
        flag = app.preferences.open_when_done
        self.open_toggle = Toggle(head, translate("open_when_done"), flag.value, flag.set)
        self.open_toggle.pack(side="right")
        line = create_row(parent, pady=(scale(10), 0))
        self.text = tk.StringVar(value=describe_destination(self.folder))
        create_label(line, textvariable=self.text, font="mono").pack(side="left", fill="x", expand=True)
        Button(line, translate("open_folder"), self.open, height=32, padx=12).pack(side="right")
        self.choose_button = Button(line, translate("choose_folder"), self.choose, height=32, padx=12)
        self.choose_button.pack(side="right", padx=(0, scale(6)))

    def choose(self):
        if self.app.state.busy:
            return
        initial = next((folder for folder in (self.folder, DOWNLOADS) if folder.is_dir()), ROOT)
        chosen = filedialog.askdirectory(parent=self.app.root, title=translate("choose_folder_title"),
                                         initialdir=str(initial))
        if chosen:
            self.folder = Path(chosen)
            self.app.store.save(destination=str(self.folder))
            self.text.set(describe_destination(self.folder))

    def prepare(self):
        """Creates the folder if needed. Returns it, or None (and says so) if it cannot be used."""
        try:
            return prepare_destination(self.folder)
        except OSError:
            messagebox.showerror(translate("destination_failed_title"),
                                 translate("destination_failed", path=self.folder))
            return None

    def open(self):
        folder = self.prepare()
        if folder:
            open_path(folder)

    def set_enabled(self, value):
        self.choose_button.set_enabled(value)
        self.open_toggle.set_enabled(value)
