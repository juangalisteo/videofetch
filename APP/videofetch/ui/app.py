"""What every screen shares: the window, what the program is doing, its news and the settings.

License: GPL-3.0-or-later (see LICENSE).
"""
import queue
import threading
import tkinter as tk
from dataclasses import dataclass

from ..preferences import Preferences, SettingsStore
from .containers import create_page_frame
from .scrolling import ScrollArea


class AppState:
    """What the program is doing now. on_change is called when it starts or finishes something."""

    def __init__(self):
        self.downloading = self.updating = self.reducing = self.checking = False
        self.on_change = lambda: None

    @property
    def busy(self):
        return self.downloading or self.updating or self.reducing

    def change(self, **values):
        for key, value in values.items():
            setattr(self, key, value)
        self.on_change()


class Events:
    """News from the background work. Only the window's own thread may touch the window, so the
    others leave their news here with put, and each screen says with subscribe what to do with them."""

    def __init__(self):
        self._queue = queue.Queue()
        self._handlers = {}

    def subscribe(self, kind, handler):
        self._handlers[kind] = handler

    def put(self, kind, value=None):
        self._queue.put((kind, value))

    def log(self, text):
        self.put("log", text)

    def deliver(self, timeout=None):
        """Handles the next one. With no timeout it does not wait: raises queue.Empty if there is none."""
        kind, value = self._queue.get(timeout=timeout) if timeout else self._queue.get_nowait()
        self._handlers[kind](value)

    def poll(self, root):
        """Handles the pending ones, now and every tenth of a second."""
        try:
            while True:
                self.deliver()
        except queue.Empty:
            pass
        root.after(100, self.poll, root)


def run_in_background(work, *args):
    """Runs work without freezing the window."""
    threading.Thread(target=work, args=args, daemon=True).start()


@dataclass
class App:
    """Handed to every screen."""

    root: tk.Tk
    version: str
    store: SettingsStore
    preferences: Preferences
    state: AppState
    events: Events


class Page:
    """One screen of the window. It lives as long as the window; its widgets are created again
    when the language or the theme changes."""

    title = subtitle = ""  # keys of idiomas.py

    def __init__(self, app):
        self.app = app
        self.area = None

    def create(self, parent):
        self.area = ScrollArea(parent)
        self.build(create_page_frame(self.area))

    def build(self, frame):
        """Creates the widgets of the screen."""
        raise NotImplementedError

    def refresh(self):
        """Enables or disables its controls according to app.state."""

    def show(self):
        self.area.pack(fill="both", expand=True)

    def hide(self):
        if self.area is not None:
            self.area.pack_forget()
