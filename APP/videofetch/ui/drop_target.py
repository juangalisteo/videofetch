"""Dropping a video on the window (needs tkdnd, from the tkinterdnd2 package in SISTEMA).

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk
from contextlib import suppress
from pathlib import Path

from .drawing import list_widgets


def enable_drag_and_drop(root):
    """Loads tkdnd (from the tkinterdnd2 package in SISTEMA). Returns True if it works.
    Without it, the screen still works with the "Choose video" button."""
    try:
        import tkinterdnd2
        from tkinterdnd2 import TkinterDnD
    except Exception:
        return False
    with suppress(Exception):
        TkinterDnD._require(root)
        return True
    # Fallback: find the tkdnd folder of this computer inside the package by hand.
    base = Path(tkinterdnd2.__file__).resolve().parent / "tkdnd"
    for folder in sorted(p for p in base.glob("*") if (p / "pkgIndex.tcl").exists()):
        try:
            root.tk.call("lappend", "auto_path", str(folder))
            root.tk.call("package", "require", "tkdnd")
            return True
        except tk.TclError:
            continue
    return False


class DropTarget:
    """on_hover(inside) is called when a file goes over the window; on_drop(path or None), when
    it is dropped; None means that it is not a file. on_drop can refuse it by returning False."""

    def __init__(self, root, on_hover, on_drop):
        self.root, self.on_hover, self.on_drop = root, on_hover, on_drop
        self.available = enable_drag_and_drop(root)
        if self.available:
            self.commands = {
                "<<Drop:DND_Files>>": root.register(self._handle_drop) + " %D",
                "<<DropEnter>>": root.register(lambda *a: self._handle_hover(True)),
                "<<DropLeave>>": root.register(lambda *a: self._handle_hover(False)),
            }

    def register(self, area):
        """Every part of the area accepts files."""
        if not self.available:
            return
        for widget in list_widgets(area):
            with suppress(tk.TclError):
                self._register_widget(widget)

    def _register_widget(self, widget):
        self.root.tk.call("tkdnd::drop_target", "register", widget._w, ("DND_Files",))
        for event, command in self.commands.items():
            self.root.tk.call("bind", widget._w, event, command)

    def _handle_hover(self, inside):
        self.on_hover(inside)
        return "copy"

    def _parse_files(self, data):
        """tkdnd sends a Tcl list of paths; a path with spaces may come wrapped in {braces}."""
        if Path(data).is_file():
            return [data]
        try:
            return [item for item in self.root.tk.splitlist(data) if Path(item).is_file()]
        except tk.TclError:
            return []

    def _handle_drop(self, *data):
        self.on_hover(False)
        files = self._parse_files(" ".join(str(part) for part in data))
        return "refuse_drop" if self.on_drop(files[0] if files else None) is False else "copy"
