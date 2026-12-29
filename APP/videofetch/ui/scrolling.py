"""Areas and boxes that scroll.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk

from .drawing import draw_rounded_rect
from .theme import colors, scale


class ThumbBar(tk.Canvas):
    """Thin scrollbar that only appears when there is something to scroll.
    It can be dragged or clicked."""

    WIDTH, MARGIN, MIN_THUMB = 10, 4, 24

    def __init__(self, parent, target, **pack_options):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, width=scale(self.WIDTH), height=1)
        self.target, self.pack_options = target, pack_options
        self.span, self.grab = (0.0, 1.0), None
        target.configure(yscrollcommand=self.set)
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", lambda e: setattr(self, "grab", None))

    @property
    def everything_fits(self):
        return self.span[0] <= 0 and self.span[1] >= 1

    def set(self, first, last):
        self.span = (float(first), float(last))
        if self.everything_fits:
            self.pack_forget()
        elif not self.winfo_manager():
            self.pack(side="right", fill="y", before=self.target, **self.pack_options)
        self._draw()

    def _choose_color(self):
        return colors.BORDER_STRONG

    def _draw(self):
        self.delete("all")
        h, w, margin = self.winfo_height(), scale(self.WIDTH), scale(self.MARGIN)
        top, bottom = self.span[0] * h, self.span[1] * h
        color = self._choose_color()
        draw_rounded_rect(self, scale(3), top + margin, w - scale(3),
                          max(top + scale(self.MIN_THUMB), bottom - margin), scale(3),
                          fill=color, outline=color)

    def _on_press(self, event):
        h = max(1, self.winfo_height())
        top, bottom = self.span[0] * h, self.span[1] * h
        # Click on the thumb: drag it. Click elsewhere: jump to that point.
        self.grab = event.y - top if top <= event.y <= bottom else (bottom - top) / 2
        self._on_drag(event)

    def _on_drag(self, event):
        self.target.yview_moveto((event.y - (self.grab or 0)) / max(1, self.winfo_height()))
        self._draw()


class SlimScrollbar(ThumbBar):
    """The one of the text boxes: orange under the mouse."""

    WIDTH, MARGIN, MIN_THUMB = 12, 2, 20

    def __init__(self, parent, target):
        super().__init__(parent, target, padx=(0, scale(4)), pady=scale(6))
        self.hover = False
        self.configure(cursor="hand2")
        self.bind("<Enter>", lambda e: self._handle_hover(True))
        self.bind("<Leave>", lambda e: self._handle_hover(False))

    def _handle_hover(self, value):
        self.hover = value
        self._draw()

    def _choose_color(self):
        return colors.ACCENT_TEXT if self.hover or self.grab is not None else colors.BORDER_STRONG


class ScrollArea(tk.Frame):
    """Scrollable area: on short screens nothing gets cut off.
    Mouse wheel to scroll and a thin bar on the right (only shown when needed)."""

    def __init__(self, parent):
        super().__init__(parent, bg=colors.BG)
        self.canvas = tk.Canvas(self, bg=colors.BG, highlightthickness=0, bd=0)
        self.content = tk.Frame(self.canvas, bg=colors.BG)
        self.window = self.canvas.create_window(0, 0, window=self.content, anchor="nw")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.bar = ThumbBar(self, self.canvas)
        self.last_needed = None
        self.canvas.bind("<Configure>", self.refresh)
        self.content.bind("<Configure>", self.refresh)
        self.after(300, self.watch)
        self.bind_all("<MouseWheel>", self._on_wheel, add="+")
        self.bind_all("<Button-4>", lambda e: self._on_wheel(e, -1), add="+")
        self.bind_all("<Button-5>", lambda e: self._on_wheel(e, 1), add="+")

    def measure_height(self):
        return self.content.winfo_reqheight()

    def watch(self):
        """If the content changes height (more boxes, activity...), it readjusts itself."""
        if not self.winfo_exists():  # the window has been redrawn (language change)
            return
        needed = self.measure_height()
        if needed != self.last_needed:
            self.last_needed = needed
            self.refresh()
        self.after(150, self.watch)

    def refresh(self, _event=None):
        """Adapts the content to the size of the area."""
        width, height = self.canvas.winfo_width(), max(self.canvas.winfo_height(), self.measure_height())
        self.canvas.itemconfigure(self.window, width=width, height=height)
        self.canvas.configure(scrollregion=(0, 0, width, height))

    def _on_wheel(self, event, step=None):
        # Every area hears the wheel: only the one on screen moves. The old ones, already
        # replaced after a language change, no longer exist.
        if not self.winfo_exists() or not self.winfo_ismapped():
            return
        if step is None:
            step = -1 if event.delta > 0 else 1
        widget = event.widget
        while isinstance(widget, tk.Misc):
            target = getattr(widget, "wheel_target", None)
            if target is not None:
                target.yview_scroll(step, "units")
                return
            widget = widget.master
        if isinstance(event.widget, tk.Text) or self.bar.everything_fits:
            return
        self.canvas.yview_scroll(step * 3, "units")
