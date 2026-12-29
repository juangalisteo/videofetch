"""Controls to choose and to write.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk
from contextlib import suppress

from idiomas import translate

from .buttons import Button
from .containers import Panel
from .drawing import InteractiveCanvas, create_label, draw_rounded_rect
from .theme import colors, fonts, scale, scale_line


class SettingsRow(InteractiveCanvas):
    """Fluent 2 settings picker row: title, current value and chevron; click/Enter opens a dialog."""

    HEIGHT = 58

    def __init__(self, parent, title, value, command):
        super().__init__(parent)
        self.title, self.value, self.command = title, value, command
        self.w = scale(300)
        self.configure(height=scale(self.HEIGHT))
        self.bind("<Configure>", self._on_configure)
        self.bind("<Button-1>", self._on_click)
        self._bind_keys()
        self._draw()

    def _on_configure(self, event):
        if event.width > 1 and event.width != self.w:
            self._set(w=event.width)

    def _on_click(self, _event):
        if self.enabled:
            self._take_focus()
            self._activate()

    def _activate(self):
        if self.enabled:
            self.command()

    def set_enabled(self, value):
        self.configure(takefocus=1 if value else 0)
        super().set_enabled(value)

    def set_value(self, text):
        self._set(value=text)

    def _draw(self):
        self.delete("all")
        w, h = self.w, scale(self.HEIGHT)
        background = colors.RAISED if self.enabled and self.hover else colors.SURFACE
        draw_rounded_rect(self, 0, 1, w - 1, h - 2, scale(5), fill=background, outline=background)
        self._focus_ring(0, 1, w - 1, h - 2, scale(5))
        title_color, value_color = (colors.TEXT, colors.MUTED) if self.enabled else (colors.FAINT, colors.FAINT)
        self.create_text(scale(4), scale(19), text=self.title, anchor="w", fill=title_color, font=fonts["body"])
        self.create_text(scale(4), scale(40), text=self.value, anchor="w", fill=value_color, font=fonts["small"])
        cx, cy = w - scale(14), h / 2
        self.create_line(cx - scale(3), cy - scale(5), cx + scale(3), cy, cx - scale(3), cy + scale(5),
                         fill=value_color, width=scale_line(1.6), capstyle="round", joinstyle="round")


class ChoiceOption(InteractiveCanvas):
    """One option of ChoiceDialog, with its round mark."""

    def __init__(self, parent, text, selected, command):
        super().__init__(parent)
        self.text, self.selected, self.command = text, selected, command
        self.configure(width=scale(330), height=scale(44))
        self.bind("<Button-1>", lambda e: self._activate())
        self._bind_keys()
        self._draw()

    def _activate(self):
        self.command()

    def _draw(self):
        self.delete("all")
        w, h = scale(330), scale(44)
        background = colors.RAISED if self.hover else colors.SURFACE
        draw_rounded_rect(self, 0, 1, w - 1, h - 2, scale(4), fill=background, outline=background)
        cx, cy = scale(16), h / 2
        self.create_oval(cx - scale(7), cy - scale(7), cx + scale(7), cy + scale(7), width=scale_line(1.7),
                         outline=colors.ACCENT_TEXT if self.selected else colors.BORDER_STRONG)
        if self.selected:
            self.create_oval(cx - scale(3.5), cy - scale(3.5), cx + scale(3.5), cy + scale(3.5),
                             fill=colors.ACCENT_TEXT, outline=colors.ACCENT_TEXT)
        self.create_text(scale(36), cy, text=self.text, anchor="w", fill=colors.TEXT, font=fonts["body"])


class ChoiceDialog(tk.Toplevel):
    """Fluent 2 ContentDialog-like choice list used by the settings page."""

    def __init__(self, parent, title, options, selected, on_select):
        super().__init__(parent)
        self.on_select = on_select
        self.title(title)
        self.configure(bg=colors.SURFACE)
        self.resizable(False, False)
        with suppress(tk.TclError):
            self.transient(parent)
            self.grab_set()
        body = tk.Frame(self, bg=colors.SURFACE)
        body.pack(fill="both", expand=True, padx=scale(22), pady=scale(18))
        create_label(body, title, "big").pack(anchor="w", pady=(0, scale(10)))
        for index, text in enumerate(options):
            option = ChoiceOption(body, text, index == selected, lambda i=index: self._choose(i))
            option.pack(fill="x", pady=scale(2))
        buttons = tk.Frame(body, bg=colors.SURFACE)
        buttons.pack(fill="x", pady=(scale(12), 0))
        Button(buttons, translate("close"), self.destroy, height=32, padx=14).pack(side="right")
        self.bind("<Escape>", lambda e: self.destroy())
        self._center(parent)
        with suppress(tk.TclError):
            self.focus_force()

    def _center(self, parent):
        self.update_idletasks()
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        x = parent.winfo_rootx() + max(0, (parent.winfo_width() - w) // 2)
        y = parent.winfo_rooty() + max(0, (parent.winfo_height() - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _choose(self, index):
        self.destroy()
        self.on_select(index)


class Segmented(InteractiveCanvas):
    """Segmented selector: the chosen option is highlighted in orange."""

    def __init__(self, parent, options, index, command, min_width=0):
        super().__init__(parent)
        self.options, self.index, self.command = options, index, command
        self.hovered = None  # option under the mouse
        self.inset, self.h, self.radius = scale(3), scale(36), scale(6)
        # Every option gets the same width, so the spacing between them is even.
        widest = max(fonts["button"].measure(option) for option in options) + scale(34)
        extra = max(0, scale(min_width) - widest * len(options) - 2 * self.inset)
        self.option_width = widest + extra / len(options)
        self.w = self.option_width * len(options) + 2 * self.inset
        self.configure(width=self.w, height=self.h)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", lambda e: self._set(hovered=None))
        self.bind("<Button-1>", self._on_click)
        self.bind("<Left>", lambda e: self._move(-1))
        self.bind("<Right>", lambda e: self._move(1))
        self._draw()

    def _find_option(self, x):
        """Option at that point, or None."""
        index = int((x - self.inset) // self.option_width)
        return index if 0 <= index < len(self.options) else None

    def _on_motion(self, event):
        hovered = self._find_option(event.x) if self.enabled else None
        if hovered != self.hovered:
            self._set(hovered=hovered)

    def _on_click(self, event):
        self._take_focus()
        self._select(self._find_option(event.x))

    def _move(self, step):
        self._select(max(0, min(len(self.options) - 1, self.index + step)))
        return "break"

    def _select(self, index):
        if self.enabled and index is not None and index != self.index:
            self._set(index=index)
            self.command(index)

    def _choose_text_color(self, index):
        if not self.enabled:
            return colors.FAINT
        if index == self.index:
            return colors.ON_ACCENT
        return colors.TEXT if index == self.hovered else colors.MUTED

    def _draw(self):
        self.delete("all")
        draw_rounded_rect(self, 1, 1, self.w - 1, self.h - 1, self.radius, fill=colors.FIELD, outline=colors.BORDER)
        left = self.inset + self.index * self.option_width
        chosen = colors.ACCENT if self.enabled else colors.RAISED
        draw_rounded_rect(self, left, self.inset, left + self.option_width, self.h - self.inset, scale(4),
                          fill=chosen, outline=chosen)
        for index, text in enumerate(self.options):
            self.create_text(self.inset + (index + 0.5) * self.option_width, self.h / 2, text=text,
                             fill=self._choose_text_color(index), font=fonts["button"])
        self._focus_ring(1, 1, self.w - 1, self.h - 1, self.radius, width=1.5)

    def set_enabled(self, value):
        self.hovered = None
        super().set_enabled(value)


class Toggle(InteractiveCanvas):
    """Fluent 2 switch: optional label on the left and an animated-style pill switch."""

    def __init__(self, parent, text, value, command):
        super().__init__(parent)
        self.text, self.value, self.command = text, value, command
        self.track_w, self.track_h = scale(36), scale(18)
        gap = scale(10) if text else 0
        self.w, self.h = fonts["chip"].measure(text) + gap + self.track_w + scale(4), scale(30)
        self.configure(width=self.w, height=self.h)
        self.bind("<Button-1>", self._on_click)
        self._bind_keys()
        self._draw()

    def _on_click(self, _event):
        self._take_focus()
        self._activate()

    def _activate(self):
        if self.enabled:
            self._set(value=not self.value)
            self.command(self.value)

    flip = _activate  # for the text next to the switch, which also works

    def _choose_colors(self):
        """Colours of (track, its border, text, knob)."""
        if not self.enabled:
            return colors.FIELD, colors.BORDER, colors.FAINT, colors.FAINT
        if self.value:
            return colors.ACCENT, colors.ACCENT, colors.TEXT, colors.ON_ACCENT
        return (colors.FIELD, colors.BORDER_STRONG, colors.ACCENT_TEXT if self.hover else colors.MUTED,
                colors.MUTED)

    def _draw(self):
        self.delete("all")
        track, border, text_color, knob = self._choose_colors()
        if self.text:
            self.create_text(scale(2), self.h / 2, text=self.text, anchor="w", fill=text_color, font=fonts["chip"])
        x2 = self.w - scale(2)
        x1 = x2 - self.track_w
        y1 = (self.h - self.track_h) / 2
        y2 = y1 + self.track_h
        draw_rounded_rect(self, x1, y1, x2, y2, self.track_h / 2, fill=track, outline=border, width=scale_line(1))
        r = (self.track_h - scale(4)) / 2
        cx, cy = x2 - scale(2) - r if self.value else x1 + scale(2) + r, self.h / 2
        self.create_oval(cx - r, cy - r, cx + r, cy + r, fill=knob, outline="")
        self._focus_ring(x1 - scale(2), y1 - scale(2), x2 + scale(2), y2 + scale(2), self.track_h / 2 + scale(2))


def get_text_box_style():
    """Look shared by every box to write in."""
    return {"font": fonts["input"], "bg": colors.FIELD, "insertwidth": scale(2), "relief": "flat", "bd": 0,
            "highlightthickness": 0, "selectbackground": colors.ACCENT_SOFT, "selectforeground": colors.TEXT}


def highlight_on_focus(widget, panel):
    """The border of the box turns orange while you write in it."""
    widget.bind("<FocusIn>", lambda e: panel.set_border(colors.ACCENT_TEXT))
    widget.bind("<FocusOut>", lambda e: panel.set_border(colors.BORDER))


class NameField(tk.Frame):
    """Name box (orange text) with a small × to clear it."""

    def __init__(self, parent, variable, on_return):
        super().__init__(parent, bg=parent["bg"])
        self.variable = variable
        self.panel = Panel(self, bg=colors.FIELD, radius=4, pad=3)
        self.panel.pack(fill="x")
        row = tk.Frame(self.panel.inner, bg=colors.FIELD)
        row.pack(fill="x")
        self.entry = tk.Entry(row, textvariable=variable, fg=colors.ACCENT_TEXT, insertbackground=colors.ACCENT_TEXT,
                              disabledbackground=colors.FIELD, disabledforeground=colors.ACCENT_PRESS,
                              **get_text_box_style())
        self.entry.pack(side="left", fill="x", expand=True, padx=(scale(8), 0), pady=scale(4))
        self.clear = tk.Label(row, text="×", width=2, font=fonts["brand"], fg=colors.FAINT, bg=colors.FIELD,
                              cursor="hand2")
        self.clear.pack(side="right", padx=(scale(2), scale(4)))
        self.clear.bind("<Enter>", lambda e: self.clear.configure(fg=colors.ACCENT_TEXT))
        self.clear.bind("<Leave>", lambda e: self.clear.configure(fg=colors.FAINT))
        self.clear.bind("<Button-1>", self._clear)
        highlight_on_focus(self.entry, self.panel)
        self.entry.bind("<Return>", on_return)
        self.trace = variable.trace_add("write", lambda *a: self._refresh())
        self.bind("<Destroy>", self._stop_listening, add="+")
        self._refresh()

    def _stop_listening(self, event):
        # When the list is rebuilt, the old box stops listening to name changes.
        if event.widget is self and self.trace:
            with suppress(tk.TclError):
                self.variable.trace_remove("write", self.trace)
            self.trace = None

    def _refresh(self):
        # The × is only shown when something is typed.
        self.clear.configure(text="×" if self.variable.get() else "")

    def _clear(self, _event):
        if str(self.entry["state"]) == "normal":
            self.variable.set("")
            self.entry.focus_set()

    def set_enabled(self, value):
        self.entry.configure(state="normal" if value else "disabled")
        self.clear.configure(cursor="hand2" if value else "arrow")
