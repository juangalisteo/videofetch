"""Basic drawing shared by every widget.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk
from contextlib import suppress

from ..texts import fit_name
from .theme import colors, fonts, scale, scale_line


LABEL_MARGIN = 4  # pixels Tk leaves around the text of a label


def draw_rounded_rect(canvas, x1, y1, x2, y2, r, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    points = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y1 + r,
        x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


def create_label(parent, text="", font="body", fg=None, **kw):
    return tk.Label(parent, text=text, font=fonts[font], fg=fg or colors.TEXT, bg=parent["bg"], **kw)


def create_wrapping_label(parent, **kw):
    """A label that goes on to a second line when there is no room for it all."""
    label = create_label(parent, justify="left", anchor="w", **kw)
    label.bind("<Configure>", lambda event: label.configure(wraplength=event.width - LABEL_MARGIN))
    return label


class NameLabel(tk.Label):
    """The name of a file on one line. If it does not fit, its middle is left out.
    Pack it with fill="x": it takes the room there is and never pushes what is next to it."""

    def __init__(self, parent, name="", font="body"):
        super().__init__(parent, font=fonts[font], fg=colors.TEXT, bg=parent["bg"], anchor="w", width=1)
        self.font = fonts[font]
        self.bind("<Configure>", lambda event: self._fit())
        self.set(name)

    def set(self, name):
        self.name = name
        self._fit()

    def _fit(self):
        self.configure(text=fit_name(self.name, self.winfo_width() - LABEL_MARGIN, self.font.measure))


def create_eyebrow(parent, number, text):
    return create_label(parent, f"{number} — {text.upper()}", "eyebrow", colors.FAINT)


def list_widgets(widget):
    yield widget
    for child in widget.winfo_children():
        yield from list_widgets(child)


def make_logo(parent):
    """VideoFetch mark: orange squircle with the rounded download arrow and tray."""
    size = scale(38)
    c = tk.Canvas(parent, width=size, height=size, bg=parent["bg"], highlightthickness=0, bd=0)
    draw_rounded_rect(c, 0, 0, size, size, scale(9), fill=colors.ACCENT, outline=colors.ACCENT)
    w = max(2, scale(3))
    # Shaft and play-shaped arrowhead
    c.create_line(size * .5, size * .25, size * .5, size * .50, fill=colors.ON_ACCENT, width=w,
                  capstyle="round")
    pts = (size * .31, size * .45, size * .69, size * .45, size * .5, size * .69)
    c.create_polygon(pts, fill=colors.ON_ACCENT, outline=colors.ON_ACCENT, width=w, joinstyle="round")
    # Tray
    c.create_line(size * .29, size * .78, size * .71, size * .78, fill=colors.ON_ACCENT, width=max(2, scale(3.3)),
                  capstyle="round")
    return c


class InteractiveCanvas(tk.Canvas):
    """A drawn control: knows if the mouse is over it, if it has the focus and if it is enabled.
    Each control draws itself in _draw and does its job in _activate."""

    def __init__(self, parent, enabled=True, takefocus=1):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, takefocus=takefocus)
        self.enabled, self.hover, self.focused = enabled, False, False
        self._show_cursor()
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False))
        self.bind("<FocusIn>", lambda e: self._set(focused=True))
        self.bind("<FocusOut>", lambda e: self._set(focused=False))

    def _bind_keys(self):
        for key in ("<Return>", "<space>"):
            self.bind(key, self._on_key)

    def _on_key(self, _event):
        self._activate()
        return "break"

    def _set(self, **values):
        for key, value in values.items():
            setattr(self, key, value)
        self._draw()

    def _show_cursor(self):
        self.configure(cursor="hand2" if self.enabled else "arrow")

    def _take_focus(self):
        with suppress(tk.TclError):
            self.focus_set()

    def _focus_ring(self, x1, y1, x2, y2, radius, width=2):
        if self.focused and self.enabled:
            draw_rounded_rect(self, x1, y1, x2, y2, radius, fill="", outline=colors.ACCENT_TEXT,
                              width=scale_line(width))

    def set_enabled(self, value):
        self.enabled = bool(value)
        self._show_cursor()
        self._draw()

    def _activate(self):
        raise NotImplementedError

    def _draw(self):
        raise NotImplementedError
