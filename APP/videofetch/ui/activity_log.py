"""Download screen · detailed activity, hidden until the user asks for it.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk

from .buttons import IconButton
from .containers import Panel
from .controls import get_text_box_style
from .scrolling import SlimScrollbar
from .theme import colors, fonts, scale


class ActivityLog(Panel):
    def __init__(self, parent):
        super().__init__(parent, bg=colors.FIELD, radius=6, pad=10)
        style = {**get_text_box_style(), "font": fonts["mono"]}
        del style["selectforeground"]
        self.box = tk.Text(self.inner, height=7, wrap="word", state="disabled", fg=colors.MUTED,
                           padx=scale(4), pady=scale(2), **style)
        self.box.pack(fill="both", expand=True)
        SlimScrollbar(self.inner, self.box)
        IconButton(self.inner, "copy", self.copy, confirm=True).place(relx=1.0, x=-scale(18), y=scale(2), anchor="ne")

    @property
    def visible(self):
        return bool(self.winfo_manager())

    @property
    def text(self):
        return self.box.get("1.0", "end-1c")

    def write(self, text):
        self.restore(text + "\n")

    def restore(self, text):
        """Adds the text exactly as it is."""
        self.box.configure(state="normal")
        self.box.insert("end", text)
        self.box.see("end")
        self.box.configure(state="disabled")

    def clear(self):
        self.box.configure(state="normal")
        self.box.delete("1.0", "end")
        self.box.configure(state="disabled")

    def copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.text)
