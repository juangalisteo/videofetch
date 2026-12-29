"""Buttons.

License: GPL-3.0-or-later (see LICENSE).
"""
from .drawing import InteractiveCanvas, draw_rounded_rect
from .icons import NAV_ICONS, SMALL_ICONS, draw_done
from .theme import colors, fonts, scale, scale_line


class PressableCanvas(InteractiveCanvas):
    """Works when the mouse is released over it, or with Enter or the space bar."""

    def __init__(self, parent, command):
        super().__init__(parent)
        self.command, self.pressed = command, False
        self.bind("<Leave>", lambda e: self._set(hover=False, pressed=False))
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self._bind_keys()

    def _on_press(self, _event):
        self._take_focus()
        self._set(pressed=True)

    def _on_release(self, _event):
        fire = self.pressed and self.hover
        self._set(pressed=False)
        if fire:
            self._activate()

    def _activate(self):
        if self.enabled:
            self.command()


class ButtonStyle:
    """Colours of a kind of button. None means the colour behind it."""

    def __init__(self, normal, hover, press, disabled, border=None):
        self.normal, self.hover, self.press, self.disabled, self.border = normal, hover, press, disabled, border


def choose_button_style(kind):
    """The main button is orange; the others only lighten on hover. Colours are (background, text)."""
    c = colors
    if kind == "primary":
        return ButtonStyle((c.ACCENT, c.ON_ACCENT), (c.ACCENT_HOVER, c.ON_ACCENT), (c.ACCENT_PRESS, c.ON_ACCENT),
                           (c.DISABLED_BG, c.DISABLED_FG))
    if kind == "ghost":
        return ButtonStyle((None, c.MUTED), (c.FIELD, c.TEXT), (c.RAISED, c.TEXT), (None, c.FAINT))
    return ButtonStyle((c.FIELD, c.TEXT), (c.RAISED, c.TEXT), (c.PRESS_BG, c.TEXT), (c.FIELD, c.FAINT), c.BORDER)


class Button(PressableCanvas):
    """Flat button with rounded corners, hover and disabled state."""

    def __init__(self, parent, text, command, kind="secondary", height=40, padx=18):
        super().__init__(parent, command)
        self.text, self.style = text, choose_button_style(kind)
        self.h, self.padx = scale(height), scale(padx)
        self._draw()

    def _choose_colors(self):
        if not self.enabled:
            return self.style.disabled
        if self.hover:
            return self.style.press if self.pressed else self.style.hover
        return self.style.normal

    def _draw(self):
        self.delete("all")
        w = fonts["button"].measure(self.text) + 2 * self.padx
        self.configure(width=w, height=self.h)
        background, text_color = self._choose_colors()
        background = background or self["bg"]
        outline = self.style.border if self.style.border and self.enabled and not self.hover else background
        draw_rounded_rect(self, 1, 1, w - 1, self.h - 1, scale(4), fill=background, outline=outline)
        self._focus_ring(1, 1, w - 1, self.h - 1, scale(4))
        self.create_text(w / 2, self.h / 2, text=self.text, fill=text_color, font=fonts["button"])

    def set_text(self, text):
        self._set(text=text)


class NavButton(PressableCanvas):
    """Fluent 2 NavigationView item: icon, label, hover/selected/focus states."""

    def __init__(self, parent, text, kind, command, width=196):
        super().__init__(parent, command)
        self.text, self.draw_icon, self.selected = text, NAV_ICONS[kind], False
        self.w, self.h = scale(width), scale(40)
        self.configure(width=self.w, height=self.h)
        self._draw()

    def set_selected(self, value):
        if self.selected != value:
            self._set(selected=value)

    def _choose_background(self):
        if self.pressed:
            return colors.PRESS_BG
        if self.selected:
            return colors.RAISED
        return colors.FIELD if self.hover else self["bg"]

    def _draw(self):
        self.delete("all")
        fill = self._choose_background()
        draw_rounded_rect(self, 0, 2, self.w - 1, self.h - 3, scale(5), fill=fill, outline=fill)
        if self.selected:
            draw_rounded_rect(self, scale(2), self.h * .28, scale(5), self.h * .72, scale(2),
                              fill=colors.ACCENT_TEXT, outline=colors.ACCENT_TEXT)
        color = colors.ACCENT_TEXT if self.selected else (colors.TEXT if self.hover else colors.MUTED)
        self.draw_icon(self, scale(22), self.h / 2, color, max(1.5, scale(1.8)))
        self.create_text(scale(42), self.h / 2, text=self.text, anchor="w",
                         fill=colors.TEXT if self.selected else colors.MUTED, font=fonts["button"])
        self._focus_ring(1, 2, self.w - 2, self.h - 3, scale(5))


class IconButton(InteractiveCanvas):
    """Tiny drawn button without text: "copy" (two sheets), "paste" (clipboard)
    or "clear" (bin). Grey; orange on hover; with confirm, a green ✓ for a moment when clicked."""

    def __init__(self, parent, kind, command, confirm=False):
        super().__init__(parent, takefocus="")
        self.size, self.done = scale(18), False
        self.draw_icon, self.command, self.confirm = SMALL_ICONS[kind], command, confirm
        self.configure(width=self.size, height=self.size)
        self.bind("<Button-1>", lambda e: self._activate())
        self._draw()

    def _draw(self):
        self.delete("all")
        if self.done:
            draw_done(self, self.size)
            return
        color = colors.ACCENT_TEXT if self.hover else colors.FAINT
        self.draw_icon(self, self.size, color if self.enabled else colors.BORDER_STRONG, scale_line(1.4))

    def _activate(self):
        if not self.enabled:
            return
        self.command()
        if self.confirm:
            self._set(done=True)
            self.after(1200, self._hide_done)

    def _hide_done(self):
        if self.winfo_exists():
            self._set(done=False)
