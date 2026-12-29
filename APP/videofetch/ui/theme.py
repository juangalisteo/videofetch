"""Colours, fonts and sizes of the window.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter.font as tkfont

# Palettes: graphite, light and true-black AMOLED with the orange signal.
THEMES = {
    "light": {
        "BG": "#F4F4F5", "SURFACE": "#FFFFFF", "FIELD": "#FFFFFF", "RAISED": "#E9E9EE",
        "BORDER": "#D4D4D8", "BORDER_STRONG": "#A1A1AA", "TEXT": "#18181B",
        "MUTED": "#52525B", "FAINT": "#686873",
        "ACCENT": "#FF5A1F", "ACCENT_TEXT": "#B93A0B", "ACCENT_SOFT": "#FFE8DE",
        "ACCENT_PRESS": "#D9460F", "ACCENT_HOVER": "#E8561C", "ON_ACCENT": "#0B0B0C",
        "SUCCESS": "#15803D", "WARNING": "#B45309", "DANGER": "#B91C1C",
        "DISABLED_BG": "#E4E4E7", "DISABLED_FG": "#71717A", "PRESS_BG": "#D4D4D8",
    },
    "dark": {
        "BG": "#0B0B0C", "SURFACE": "#121214", "FIELD": "#18181B", "RAISED": "#202024",
        "BORDER": "#26262B", "BORDER_STRONG": "#3A3A41", "TEXT": "#F4F4F5",
        "MUTED": "#A1A1AA", "FAINT": "#8A8A95",
        "ACCENT": "#FF5A1F", "ACCENT_TEXT": "#FF5A1F", "ACCENT_SOFT": "#3A1A0E",
        "ACCENT_PRESS": "#E04A12", "ACCENT_HOVER": "#FF7A45", "ON_ACCENT": "#0B0B0C",
        "SUCCESS": "#34D399", "WARNING": "#FBBF24", "DANGER": "#F87171",
        "DISABLED_BG": "#1C1C20", "DISABLED_FG": "#55555C", "PRESS_BG": "#2A2A2F",
    },
    "amoled": {
        "BG": "#000000", "SURFACE": "#070708", "FIELD": "#0C0C0E", "RAISED": "#151518",
        "BORDER": "#242429", "BORDER_STRONG": "#3A3A42", "TEXT": "#F4F4F5",
        "MUTED": "#A1A1AA", "FAINT": "#8A8A95",
        "ACCENT": "#FF5A1F", "ACCENT_TEXT": "#FF5A1F", "ACCENT_SOFT": "#35170C",
        "ACCENT_PRESS": "#E04A12", "ACCENT_HOVER": "#FF7A45", "ON_ACCENT": "#000000",
        "SUCCESS": "#34D399", "WARNING": "#FBBF24", "DANGER": "#F87171",
        "DISABLED_BG": "#0F0F12", "DISABLED_FG": "#666670", "PRESS_BG": "#1A1A1E",
    },
}
UI_ZOOM = 0.8  # the whole window 20 % smaller (text, buttons and spacing)


class Palette:
    """The colours in use: colors.TEXT, colors.ACCENT..."""

    def __init__(self, name):
        self.use(name)

    def use(self, name):
        """Widgets drawn from now on have the colours of that theme."""
        self.__dict__.update(THEMES[name])


class _Screen:
    scale = 1.0


colors = Palette("dark")
fonts = {}


def scale(value):
    """Pixels on this screen for a size designed at 96 dpi."""
    return int(round(value * _Screen.scale))


def scale_line(value):
    """Like scale, but a line is never thinner than one pixel."""
    return max(1, scale(value))


def pick_family(*names):
    available = set(tkfont.families())
    for name in names:
        if name in available:
            return name
    return "TkDefaultFont"


def setup_fonts(root):
    root.tk.call("tk", "scaling", float(root.tk.call("tk", "scaling")) * UI_ZOOM)
    _Screen.scale = root.winfo_fpixels("1i") / 96
    ui = pick_family("Segoe UI Variable Text", "Segoe UI", "Inter", "DejaVu Sans")
    display = pick_family("Segoe UI Variable Display", "Segoe UI", "Inter Display", "Inter", "DejaVu Sans")
    semi = pick_family("Segoe UI Semibold", "Segoe UI Variable Text Semibold", "Inter SemiBold")
    mono = pick_family("Cascadia Mono", "Consolas", "DejaVu Sans Mono")

    def strong(size):
        if semi != "TkDefaultFont":
            return tkfont.Font(root, family=semi, size=size)
        return tkfont.Font(root, family=ui, size=size, weight="bold")

    fonts["title"] = tkfont.Font(root, family=display, size=28, weight="bold")
    fonts["lead"] = tkfont.Font(root, family=ui, size=11)
    fonts["body"] = tkfont.Font(root, family=ui, size=10)
    fonts["input"] = tkfont.Font(root, family=ui, size=11)
    fonts["small"] = tkfont.Font(root, family=ui, size=9)
    fonts["brand"] = strong(12)
    fonts["big"] = strong(14)
    fonts["page"] = strong(19)
    fonts["button"] = strong(10)
    fonts["chip"] = strong(9)
    fonts["tiny"] = tkfont.Font(root, family=ui, size=8)
    fonts["mono"] = tkfont.Font(root, family=mono, size=9)
    fonts["eyebrow"] = tkfont.Font(root, family=mono, size=8)
