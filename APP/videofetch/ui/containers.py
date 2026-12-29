"""Boxes that hold other things, and small pieces that only show something.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk

from .drawing import create_label, draw_rounded_rect
from .theme import colors, fonts, scale, scale_line


class Panel(tk.Canvas):
    """Container with a rounded background and thin border. Children go in .inner."""

    def __init__(self, parent, bg=None, border=None, radius=8, pad=20):
        bg = bg or colors.SURFACE
        border = border or colors.BORDER
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, width=1, height=1)
        self.fill, self.border, self.radius, self.pad = bg, border, scale(radius), scale(pad)
        self.inner = tk.Frame(self, bg=bg)
        self.window = self.create_window(self.pad, self.pad, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._redraw)
        self.inner.bind("<Configure>", self.fit)
        self.after_idle(self.fit)

    def fit(self, _event=None):
        if not self.winfo_exists():  # the window has been redrawn (language change)
            return
        tk.Canvas.configure(self, height=self.inner.winfo_reqheight() + 2 * self.pad)

    def _redraw(self, event):
        self.delete("shape")
        draw_rounded_rect(self, 1, 1, event.width - 1, event.height - 1, self.radius,
                          fill=self.fill, outline=self.border, tags="shape")
        self.tag_lower("shape")
        room = event.height - 2 * self.pad
        # 0 lets the content choose its height, so the panel grows with it (a text that needs another line...).
        self.itemconfigure(self.window, width=max(1, event.width - 2 * self.pad),
                           height=room if room > self.inner.winfo_reqheight() else 0)

    def set_border(self, color):
        self.border = color  # kept, so drawing the panel again does not lose it
        self.itemconfigure("shape", outline=color)


class DropZone(Panel):
    """Panel with a dashed border where a video can be dropped."""

    def _redraw(self, event):
        super()._redraw(event)
        self.itemconfigure("shape", dash=(scale(6), scale(4)), width=scale_line(1.5))


class Chip(tk.Canvas):
    """Pill-shaped label."""

    def __init__(self, parent, text, fg=None, bg=None, border=None, font=None):
        fg = fg or colors.MUTED
        border = border or colors.BORDER
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0)
        self.fg, self.fill, self.border = fg, bg or parent["bg"], border
        self.font = font or fonts["chip"]
        self.set_text(text)

    def set_text(self, text, fg=None):
        self.fg = fg or self.fg
        self.delete("all")
        w, h = self.font.measure(text) + scale(16), scale(24)
        tk.Canvas.configure(self, width=w, height=h)
        draw_rounded_rect(self, 1, 1, w - 1, h - 1, scale(4), fill=self.fill, outline=self.border)
        self.create_text(w / 2, h / 2, text=text, fill=self.fg, font=self.font)


class Progress(tk.Canvas):
    """Thin progress bar."""

    def __init__(self, parent):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, height=scale(3), width=1)
        self.value, self.color = 0, colors.ACCENT_TEXT
        self.bind("<Configure>", lambda e: self._draw())

    def set(self, value, color=None):
        self.value = max(0, min(100, value))
        self.color = color or self.color
        self._draw()

    def _draw(self):
        self.delete("all")
        w, h = self.winfo_width(), scale(3)
        draw_rounded_rect(self, 0, 0, w, h, h / 2, fill=colors.RAISED, outline=colors.RAISED)
        filled = w * self.value / 100
        if filled >= h:
            draw_rounded_rect(self, 0, 0, filled, h, h / 2, fill=self.color, outline=self.color)


def create_page_frame(area):
    """The frame of a screen, with its margins."""
    frame = tk.Frame(area.content, bg=colors.BG)
    frame.pack(fill="both", expand=True, padx=scale(28), pady=(scale(20), scale(28)))
    return frame


def create_card(parent, pad=20, gap=0):
    """A box of the screen as wide as it. gap: space above it."""
    panel = Panel(parent, pad=pad)
    panel.pack(fill="x", pady=(scale(gap), 0))
    return panel


def create_row(parent, **pack_options):
    """A line to put things side by side."""
    frame = tk.Frame(parent, bg=parent["bg"])
    frame.pack(fill="x", **pack_options)
    return frame


def add_separator(parent, **pack_options):
    tk.Frame(parent, bg=colors.BORDER, height=1).pack(fill="x", **pack_options)


def get_usable_height(root):
    """Height of the screen without the taskbar."""
    return root.winfo_screenheight() - scale(90)


def set_height(root, height):
    """Changes the height of the window, never taller than the screen."""
    root.geometry(f"{root.winfo_width()}x{min(get_usable_height(root), height)}")


class StatusLine:
    """Coloured dot, sentence and percentage, with the progress bar under them."""

    def __init__(self, parent, text="", row_pady=0, bar_pady=0, with_stats=False):
        line = create_row(parent, pady=row_pady)
        self.dot = tk.Canvas(line, width=scale(8), height=scale(8), bg=line["bg"], highlightthickness=0, bd=0)
        self.dot.create_oval(0, 0, scale(8), scale(8), fill=colors.FAINT, outline="", tags="dot")
        self.dot.pack(side="left", padx=(0, scale(10)))
        self.text = tk.StringVar(value=text)
        create_label(line, textvariable=self.text, anchor="w").pack(side="left", fill="x", expand=True)
        self.percent = tk.StringVar()
        create_label(line, textvariable=self.percent, font="mono", fg=colors.MUTED).pack(side="right")
        self.stats = tk.StringVar()
        if with_stats:
            create_label(line, textvariable=self.stats, font="mono", fg=colors.MUTED).pack(
                side="right", padx=(0, scale(10)))
        self.bar = Progress(parent)
        self.bar.pack(fill="x", pady=bar_pady)

    def show(self, text=None, dot=None):
        """Changes the sentence, the colour of the dot or both."""
        if text is not None:
            self.text.set(text)
        if dot is not None:
            self.dot.itemconfigure("dot", fill=dot)

    def set_progress(self, value, color=None, percent=True):
        """percent=False leaves the bar without a number."""
        self.bar.set(value, color)
        self.percent.set(f"{value:.0f} %" if percent else "")
