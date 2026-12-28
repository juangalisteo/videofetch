"""VideoFetch · download window (shares its options with the console launcher).

Project:   VideoFetch v2.0.0
Authors:   Juan Bautista Galisteo Marqués (@juangalisteo)
           Juan Manuel Casado Triguero (@juanmacasado)
License:   GPL-3.0-or-later (see LICENSE)
Copyright (C) 2026 Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero.
This program is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License, version 3 or (at your option) any later version.
"""
import importlib.util
import os
import queue
import re
import shutil
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox

sys.dont_write_bytecode = True  # no __pycache__ folders next to the program
APP = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("descargador", APP / "descargador.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
ROOT, DOWNLOADS = core.ROOT, core.DOWNLOADS
import yt_dlp
from idiomas import t, get_language, set_language, LANGUAGES  # texts in Spanish and English

APP_VERSION = "2.0.0"

# Sharp text on scaled displays (Windows).
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    try:
        # So the taskbar shows the VideoFetch icon instead of the Python one.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("VideoFetch.App")
    except Exception:
        pass

# ── Palettes: graphite, light and true-black AMOLED with the orange signal ──
THEMES = {
    "light": {
        "BG": "#F4F4F5", "SURFACE": "#FFFFFF", "FIELD": "#FFFFFF", "RAISED": "#E9E9EE",
        "BORDER": "#D4D4D8", "BORDER_STRONG": "#A1A1AA", "TEXT": "#18181B",
        "MUTED": "#52525B", "FAINT": "#686873",
        "ACCENT": "#FF5A1F", "ACCENT_TEXT": "#B93A0B", "ACCENT_SOFT": "#FFE8DE",
        "ACCENT_PRESS": "#D9460F", "ACCENT_HOVER": "#E8561C", "ON_ACCENT": "#0B0B0C",
        "SUCCESS": "#15803D", "WARNING": "#B45309", "DANGER": "#B91C1C",
        "DISABLED_BG": "#E4E4E7", "DISABLED_FG": "#71717A", "PRESS_BG": "#D4D4D8",
        "TOGGLE_OFF_FILL": "#FEE2E2", "TOGGLE_OFF_OUTLINE": "#FCA5A5",
        "TOGGLE_OFF_TEXT": "#B91C1C", "TOGGLE_OFF_HOVER": "#7F1D1D",
        "TOGGLE_ON_FILL": "#DCFCE7", "TOGGLE_ON_OUTLINE": "#86EFAC",
        "TOGGLE_ON_TEXT": "#15803D", "TOGGLE_ON_HOVER": "#166534",
    },
    "dark": {
        "BG": "#0B0B0C", "SURFACE": "#121214", "FIELD": "#18181B", "RAISED": "#202024",
        "BORDER": "#26262B", "BORDER_STRONG": "#3A3A41", "TEXT": "#F4F4F5",
        "MUTED": "#A1A1AA", "FAINT": "#8A8A95",
        "ACCENT": "#FF5A1F", "ACCENT_TEXT": "#FF5A1F", "ACCENT_SOFT": "#3A1A0E",
        "ACCENT_PRESS": "#E04A12", "ACCENT_HOVER": "#FF7A45", "ON_ACCENT": "#0B0B0C",
        "SUCCESS": "#34D399", "WARNING": "#FBBF24", "DANGER": "#F87171",
        "DISABLED_BG": "#1C1C20", "DISABLED_FG": "#55555C", "PRESS_BG": "#2A2A2F",
        "TOGGLE_OFF_FILL": "#2A1315", "TOGGLE_OFF_OUTLINE": "#5C1F24",
        "TOGGLE_OFF_TEXT": "#F87171", "TOGGLE_OFF_HOVER": "#FCA5A5",
        "TOGGLE_ON_FILL": "#0E2A20", "TOGGLE_ON_OUTLINE": "#34D399",
        "TOGGLE_ON_TEXT": "#34D399", "TOGGLE_ON_HOVER": "#6EE7B7",
    },
    "amoled": {
        "BG": "#000000", "SURFACE": "#070708", "FIELD": "#0C0C0E", "RAISED": "#151518",
        "BORDER": "#242429", "BORDER_STRONG": "#3A3A42", "TEXT": "#F4F4F5",
        "MUTED": "#A1A1AA", "FAINT": "#8A8A95",
        "ACCENT": "#FF5A1F", "ACCENT_TEXT": "#FF5A1F", "ACCENT_SOFT": "#35170C",
        "ACCENT_PRESS": "#E04A12", "ACCENT_HOVER": "#FF7A45", "ON_ACCENT": "#000000",
        "SUCCESS": "#34D399", "WARNING": "#FBBF24", "DANGER": "#F87171",
        "DISABLED_BG": "#0F0F12", "DISABLED_FG": "#666670", "PRESS_BG": "#1A1A1E",
        "TOGGLE_OFF_FILL": "#2A1315", "TOGGLE_OFF_OUTLINE": "#5C1F24",
        "TOGGLE_OFF_TEXT": "#F87171", "TOGGLE_OFF_HOVER": "#FCA5A5",
        "TOGGLE_ON_FILL": "#0E2A20", "TOGGLE_ON_OUTLINE": "#34D399",
        "TOGGLE_ON_TEXT": "#34D399", "TOGGLE_ON_HOVER": "#6EE7B7",
    },
}
THEME_KEYS = ["light", "dark", "amoled"]


def saved_theme(value):
    """Returns a valid saved theme key, or the original dark one."""
    return value if value in THEMES else "dark"


def update_outcome(code, before, after):
    """Classifies an update: failed, already latest or actually updated."""
    if code != 0:
        return "failed"
    if before and after and before == after:
        return "latest"
    return "updated"


def apply_theme(mode):
    """Changes the module palette and refreshes widget classes using it."""
    globals().update(THEMES.get(mode, THEMES["dark"]))
    button_cls = globals().get("Button")
    if button_cls is not None:
        button_cls.KINDS = {
            "primary": dict(bg=ACCENT, hover=ACCENT_HOVER, press=ACCENT_PRESS,
                            fg=ON_ACCENT, fg_hover=ON_ACCENT, border=None,
                            off_bg=DISABLED_BG, off_fg=DISABLED_FG),
            "secondary": dict(bg=FIELD, hover=RAISED, press=PRESS_BG, fg=TEXT,
                              fg_hover=TEXT, border=BORDER, off_bg=FIELD, off_fg=FAINT),
            "ghost": dict(bg=None, hover=FIELD, press=RAISED, fg=MUTED, fg_hover=TEXT,
                          border=None, off_bg=None, off_fg=FAINT),
        }
    toggle_cls = globals().get("Toggle")
    if toggle_cls is not None:
        toggle_cls.OFF = dict(fill=TOGGLE_OFF_FILL, outline=TOGGLE_OFF_OUTLINE,
                              text=TOGGLE_OFF_TEXT, hover=TOGGLE_OFF_HOVER)
        toggle_cls.ON = dict(fill=TOGGLE_ON_FILL, outline=TOGGLE_ON_OUTLINE,
                             text=TOGGLE_ON_TEXT, hover=TOGGLE_ON_HOVER)


globals().update(THEMES["dark"])

SCALE = 1.0
UI_ZOOM = 0.8
F = {}


def px(value):
    return int(round(value * SCALE))


def pick_family(*names):
    available = set(tkfont.families())
    for name in names:
        if name in available:
            return name
    return "TkDefaultFont"


def setup_fonts(root):
    global SCALE
    # The whole window 20 % smaller (text, buttons and spacing).
    root.tk.call("tk", "scaling", float(root.tk.call("tk", "scaling")) * UI_ZOOM)
    SCALE = root.winfo_fpixels("1i") / 96
    ui = pick_family("Segoe UI Variable Text", "Segoe UI", "Inter", "DejaVu Sans")
    display = pick_family("Segoe UI Variable Display", "Segoe UI", "Inter Display", "Inter", "DejaVu Sans")
    semi = pick_family("Segoe UI Semibold", "Segoe UI Variable Text Semibold", "Inter SemiBold")
    mono = pick_family("Cascadia Mono", "Consolas", "DejaVu Sans Mono")

    def strong(size):
        if semi != "TkDefaultFont":
            return tkfont.Font(root, family=semi, size=size)
        return tkfont.Font(root, family=ui, size=size, weight="bold")

    F["title"] = tkfont.Font(root, family=display, size=28, weight="bold")
    F["lead"] = tkfont.Font(root, family=ui, size=11)
    F["body"] = tkfont.Font(root, family=ui, size=10)
    F["input"] = tkfont.Font(root, family=ui, size=11)
    F["small"] = tkfont.Font(root, family=ui, size=9)
    F["brand"] = strong(12)
    F["big"] = strong(14)
    F["button"] = strong(10)
    F["chip"] = strong(9)
    F["tiny"] = tkfont.Font(root, family=ui, size=8)
    F["mono"] = tkfont.Font(root, family=mono, size=9)
    F["eyebrow"] = tkfont.Font(root, family=mono, size=8)


def rounded_rect(canvas, x1, y1, x2, y2, r, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    points = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y1 + r,
        x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


# ── Components ────────────────────────────────────────────────────────────
class Button(tk.Canvas):
    """Flat button with rounded corners, hover and disabled state."""

    KINDS = {
        # The main button is orange; the others only lighten on hover.
        "primary": dict(bg=ACCENT, hover=ACCENT_HOVER, press=ACCENT_PRESS,
                        fg=ON_ACCENT, fg_hover=ON_ACCENT, border=None,
                        off_bg=DISABLED_BG, off_fg=DISABLED_FG),
        "secondary": dict(bg=FIELD, hover=RAISED, press=PRESS_BG, fg=TEXT,
                          fg_hover=TEXT, border=BORDER, off_bg=FIELD, off_fg=FAINT),
        "ghost": dict(bg=None, hover=FIELD, press=RAISED, fg=MUTED, fg_hover=TEXT,
                      border=None, off_bg=None, off_fg=FAINT),
    }

    def __init__(self, parent, text, command, kind="secondary", height=40, padx=18):
        self.parent_bg = parent["bg"]
        super().__init__(parent, bg=self.parent_bg, highlightthickness=0, bd=0, cursor="hand2",
                         takefocus=1)
        self.text, self.command, self.kind = text, command, self.KINDS[kind]
        self.h, self.padx = px(height), px(padx)
        self.state, self.hover, self.pressed, self.focused = "normal", False, False, False
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False, pressed=False))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<FocusIn>", lambda e: self._set(focused=True))
        self.bind("<FocusOut>", lambda e: self._set(focused=False))
        self.bind("<Return>", self._activate)
        self.bind("<space>", self._activate)
        self._draw()

    def _set(self, **values):
        for key, value in values.items():
            setattr(self, key, value)
        self._draw()

    def _press(self, event):
        try:
            self.focus_set()
        except tk.TclError:
            pass
        self._set(pressed=True)

    def _activate(self, event=None):
        if self.state == "normal" and self.command:
            self.command()
        return "break"

    def _release(self, event):
        fire = self.pressed and self.hover and self.state == "normal"
        self._set(pressed=False)
        if fire and self.command:
            self.command()

    def _draw(self):
        k = self.kind
        self.delete("all")
        w = F["button"].measure(self.text) + 2 * self.padx
        tk.Canvas.configure(self, width=w, height=self.h)
        if self.state == "disabled":
            bg, fg = k["off_bg"], k["off_fg"]
        elif self.pressed and self.hover:
            bg, fg = k["press"], k.get("fg_hover", k["fg"])
        elif self.hover:
            bg, fg = k["hover"], k.get("fg_hover", k["fg"])
        else:
            bg, fg = k["bg"], k["fg"]
        bg = bg or self.parent_bg
        outline = k["border"] if k["border"] and self.state != "disabled" and not self.hover else bg
        rounded_rect(self, 1, 1, w - 1, self.h - 1, px(9), fill=bg, outline=outline)
        if self.focused and self.state == "normal":
            rounded_rect(self, 2, 2, w - 3, self.h - 3, px(8), fill="", outline=ACCENT_TEXT,
                         width=max(1, px(1.5)))
        self.create_text(w / 2, self.h / 2, text=self.text, fill=fg, font=F["button"])

    def configure(self, **kw):
        redraw = False
        if "text" in kw:
            self.text = kw.pop("text")
            redraw = True
        if "state" in kw:
            self.state = kw.pop("state")
            tk.Canvas.configure(self, cursor="hand2" if self.state == "normal" else "arrow")
            redraw = True
        if kw:
            tk.Canvas.configure(self, **kw)
        if redraw:
            self._draw()

    config = configure


class Panel(tk.Canvas):
    """Container with a rounded background and thin border. Children go in .inner."""

    def __init__(self, parent, bg=None, border=None, radius=16, pad=24):
        bg = bg or SURFACE
        border = border or BORDER
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, width=1, height=1)
        self.fill, self.border, self.radius, self.pad = bg, border, px(radius), px(pad)
        self.inner = tk.Frame(self, bg=bg)
        self.window = self.create_window(self.pad, self.pad, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._redraw)
        self.inner.bind("<Configure>", self._fit)
        self.after_idle(self._fit)

    def _fit(self, event=None):
        if not self.winfo_exists():  # the window has been redrawn (language change)
            return
        tk.Canvas.configure(self, height=self.inner.winfo_reqheight() + 2 * self.pad)

    def _redraw(self, event):
        self.delete("shape")
        rounded_rect(self, 1, 1, event.width - 1, event.height - 1, self.radius,
                     fill=self.fill, outline=self.border, tags="shape")
        self.tag_lower("shape")
        self.itemconfigure(self.window, width=max(1, event.width - 2 * self.pad),
                           height=max(1, event.height - 2 * self.pad))

    def set_border(self, color):
        self.itemconfigure("shape", outline=color)


class Chip(tk.Canvas):
    """Pill-shaped label."""

    def __init__(self, parent, text, fg=None, bg=None, border=None, font=None):
        fg = fg or MUTED
        border = border or BORDER
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0)
        self.fg, self.fill, self.border = fg, bg or parent["bg"], border
        self.font = font or F["chip"]
        self.set_text(text)

    def set_text(self, text, fg=None):
        self.fg = fg or self.fg
        self.delete("all")
        w, h = self.font.measure(text) + px(22), px(26)
        tk.Canvas.configure(self, width=w, height=h)
        rounded_rect(self, 1, 1, w - 1, h - 1, h / 2, fill=self.fill, outline=self.border)
        self.create_text(w / 2, h / 2, text=text, fill=self.fg, font=self.font)


class Segmented(tk.Canvas):
    """Segmented selector: the chosen option is highlighted in orange."""

    def __init__(self, parent, options, index=0, command=None, min_width=0, compact=False):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, cursor="hand2",
                         takefocus=1)
        self.options, self.index, self.command = options, index, command
        self.state, self.hovered, self.focused = "normal", None, False
        self.font = F["tiny"] if compact else F["button"]
        self.inset, self.h = (px(2), px(22)) if compact else (px(4), px(40))
        self.radius = px(8) if compact else px(11)
        # Every option gets the same width, so the spacing between them is even.
        widest = max(self.font.measure(o) for o in options) + (px(20) if compact else px(34))
        widths = [widest] * len(options)
        extra = max(0, px(min_width) - sum(widths) - 2 * self.inset)
        self.widths = [w + extra / len(widths) for w in widths]
        self.w = sum(self.widths) + 2 * self.inset
        tk.Canvas.configure(self, width=self.w, height=self.h)
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: self._hover(None))
        self.bind("<Button-1>", self._click)
        self.bind("<FocusIn>", lambda e: self._focus(True))
        self.bind("<FocusOut>", lambda e: self._focus(False))
        self.bind("<Left>", lambda e: self._move(-1))
        self.bind("<Right>", lambda e: self._move(1))
        self._draw()

    def _hit(self, x):
        left = self.inset
        for i, width in enumerate(self.widths):
            if left <= x < left + width:
                return i
            left += width
        return None

    def _hover(self, index):
        if index != self.hovered:
            self.hovered = index
            self._draw()

    def _motion(self, event):
        self._hover(self._hit(event.x) if self.state == "normal" else None)

    def _focus(self, value):
        self.focused = value
        self._draw()

    def _click(self, event):
        try:
            self.focus_set()
        except tk.TclError:
            pass
        index = self._hit(event.x)
        if self.state == "normal" and index is not None and index != self.index:
            self.index = index
            self._draw()
            if self.command:
                self.command(index)

    def _move(self, step):
        if self.state != "normal":
            return "break"
        index = max(0, min(len(self.options) - 1, self.index + step))
        if index != self.index:
            self.index = index
            self._draw()
            if self.command:
                self.command(index)
        return "break"

    def _draw(self):
        self.delete("all")
        off = self.state == "disabled"
        rounded_rect(self, 1, 1, self.w - 1, self.h - 1, self.radius, fill=FIELD, outline=BORDER)
        left = self.inset
        for i, (text, width) in enumerate(zip(self.options, self.widths, strict=True)):
            if i == self.index:
                rounded_rect(self, left, self.inset, left + width, self.h - self.inset, self.radius - px(3),
                             fill=RAISED if off else ACCENT, outline=RAISED if off else ACCENT)
                color = FAINT if off else ON_ACCENT
            else:
                color = FAINT if off else (TEXT if i == self.hovered else MUTED)
            self.create_text(left + width / 2, self.h / 2, text=text, fill=color, font=self.font)
            left += width
        if self.focused and self.state == "normal":
            rounded_rect(self, 1, 1, self.w - 1, self.h - 1, self.radius, fill="", outline=ACCENT_TEXT,
                         width=max(1, px(1.5)))

    def current(self):
        return self.index

    def configure(self, **kw):
        if "state" in kw:
            self.state = "disabled" if kw.pop("state") == "disabled" else "normal"
            tk.Canvas.configure(self, cursor="hand2" if self.state == "normal" else "arrow")
            self.hovered = None
            self._draw()
        if kw:
            tk.Canvas.configure(self, **kw)

    config = configure


class Toggle(tk.Canvas):
    """Small on/off button: translucent red when off, green when on."""

    OFF = dict(fill=TOGGLE_OFF_FILL, outline=TOGGLE_OFF_OUTLINE,
               text=TOGGLE_OFF_TEXT, hover=TOGGLE_OFF_HOVER)
    ON = dict(fill=TOGGLE_ON_FILL, outline=TOGGLE_ON_OUTLINE,
              text=TOGGLE_ON_TEXT, hover=TOGGLE_ON_HOVER)

    def __init__(self, parent, text, value=False, command=None):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, cursor="hand2",
                         takefocus=1)
        self.text, self.value, self.command = text, value, command
        self.state, self.hover, self.focused = "normal", False, False
        self.font = F["chip"]
        self.w, self.h = self.font.measure(text) + px(26), px(28)  # smaller than the 720p / 1080p buttons
        tk.Canvas.configure(self, width=self.w, height=self.h)
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", self._click)
        self.bind("<FocusIn>", lambda e: self._focus(True))
        self.bind("<FocusOut>", lambda e: self._focus(False))
        self.bind("<Return>", self._activate)
        self.bind("<space>", self._activate)
        self._draw()

    def _set_hover(self, value):
        self.hover = value
        self._draw()

    def _focus(self, value):
        self.focused = value
        self._draw()

    def _activate(self, event=None):
        if self.state != "normal":
            return "break"
        self.value = not self.value
        self._draw()
        if self.command:
            self.command(self.value)
        return "break"

    def _click(self, event):
        try:
            self.focus_set()
        except tk.TclError:
            pass
        self._activate()

    def _draw(self):
        self.delete("all")
        if self.state == "disabled":
            fill, outline, color = FIELD, BORDER, FAINT
        else:
            look = self.ON if self.value else self.OFF
            fill, outline = look["fill"], look["outline"]
            color = look["hover"] if self.hover else look["text"]
        rounded_rect(self, 1, 1, self.w - 1, self.h - 1, px(8), fill=fill, outline=outline)
        if self.focused and self.state == "normal":
            rounded_rect(self, 2, 2, self.w - 3, self.h - 3, px(7), fill="", outline=ACCENT_TEXT,
                         width=max(1, px(1.5)))
        self.create_text(self.w / 2, self.h / 2, text=self.text, fill=color, font=self.font)

    def configure(self, **kw):
        if "state" in kw:
            self.state = "disabled" if kw.pop("state") == "disabled" else "normal"
            tk.Canvas.configure(self, cursor="hand2" if self.state == "normal" else "arrow")
            self._draw()
        if kw:
            tk.Canvas.configure(self, **kw)

    config = configure


class ScrollArea(tk.Frame):
    """Scrollable area: on short screens nothing gets cut off.
    Mouse wheel to scroll and a thin bar on the right (only shown when needed)."""

    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        self.bar = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0, width=px(10))
        self.content = tk.Frame(self.canvas, bg=BG)
        self.window = self.canvas.create_window(0, 0, window=self.content, anchor="nw")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.span = (0.0, 1.0)
        self.grab = None
        self.canvas.configure(yscrollcommand=self._on_scroll)
        self.canvas.bind("<Configure>", self._resize)
        self.content.bind("<Configure>", self._resize)
        self.bar.bind("<Configure>", lambda e: self._draw_bar())
        self.bar.bind("<Button-1>", self._press)
        self.bar.bind("<B1-Motion>", self._drag)
        self.bar.bind("<ButtonRelease-1>", lambda e: setattr(self, "grab", None))
        self.after(300, self.watch)
        self.bind_all("<MouseWheel>", self._wheel, add="+")
        self.bind_all("<Button-4>", lambda e: self._wheel(e, -1), add="+")
        self.bind_all("<Button-5>", lambda e: self._wheel(e, 1), add="+")

    def needed_height(self):
        return self.content.winfo_reqheight()

    def watch(self):
        """If the content changes height (more boxes, activity...), it readjusts itself."""
        if not self.winfo_exists():  # the window has been redrawn (language change)
            return
        needed = self.needed_height()
        if needed != getattr(self, "last_needed", None):
            self.last_needed = needed
            self._resize()
        self.after(150, self.watch)

    def _resize(self, event=None):
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.itemconfigure(self.window, width=width, height=max(height, self.needed_height()))
        self.canvas.configure(scrollregion=(0, 0, width, max(height, self.needed_height())))

    def _on_scroll(self, first, last):
        self.span = (float(first), float(last))
        if self.span[0] <= 0 and self.span[1] >= 1:
            self.bar.pack_forget()
        elif not self.bar.winfo_manager():
            self.bar.pack(side="right", fill="y", before=self.canvas)
        self._draw_bar()

    def _draw_bar(self):
        self.bar.delete("all")
        h, w = self.bar.winfo_height(), px(10)
        top, bottom = self.span[0] * h, self.span[1] * h
        rounded_rect(self.bar, px(3), top + px(4), w - px(3), max(top + px(24), bottom - px(4)), px(3),
                     fill=BORDER_STRONG, outline=BORDER_STRONG)

    def _press(self, event):
        h = max(1, self.bar.winfo_height())
        top, bottom = self.span[0] * h, self.span[1] * h
        self.grab = event.y - top if top <= event.y <= bottom else (bottom - top) / 2
        self._drag(event)

    def _drag(self, event):
        h = max(1, self.bar.winfo_height())
        self.canvas.yview_moveto((event.y - (self.grab or 0)) / h)

    def _wheel(self, event, step=None):
        if not self.winfo_exists():  # old area, already replaced after a language change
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
        if isinstance(event.widget, tk.Text) or self.span == (0.0, 1.0):
            return
        self.canvas.yview_scroll(step * 3, "units")


class SlimScrollbar(tk.Canvas):
    """Thin scrollbar for a text box.
    It appears on its own when there are more lines than fit. It can be dragged or clicked."""

    def __init__(self, parent, target):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, width=px(12), height=1,
                         cursor="hand2")
        self.target, self.span, self.grab, self.hover = target, (0.0, 1.0), None, False
        target.configure(yscrollcommand=self.set)
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", lambda e: setattr(self, "grab", None))

    def set(self, first, last):
        self.span = (float(first), float(last))
        if self.span[0] <= 0 and self.span[1] >= 1:
            if self.winfo_manager():
                self.pack_forget()
        elif not self.winfo_manager():
            self.pack(side="right", fill="y", padx=(0, px(4)), pady=px(6), before=self.target)
        self._draw()

    def _hover(self, value):
        self.hover = value
        self._draw()

    def _draw(self):
        self.delete("all")
        h, w = self.winfo_height(), px(12)
        top, bottom = self.span[0] * h, self.span[1] * h
        color = ACCENT_TEXT if self.hover or self.grab is not None else BORDER_STRONG
        rounded_rect(self, px(3), top + px(2), w - px(3), max(top + px(20), bottom - px(2)), px(3),
                     fill=color, outline=color)

    def _press(self, event):
        h = max(1, self.winfo_height())
        top, bottom = self.span[0] * h, self.span[1] * h
        # Click on the thumb: drag it. Click elsewhere: jump to that point.
        self.grab = event.y - top if top <= event.y <= bottom else (bottom - top) / 2
        self._drag(event)

    def _drag(self, event):
        h = max(1, self.winfo_height())
        self.target.yview_moveto((event.y - (self.grab or 0)) / h)
        self._draw()


class NameField(tk.Frame):
    """Name box (orange text) with a small × to clear it."""

    def __init__(self, parent, variable, on_return):
        super().__init__(parent, bg=parent["bg"])
        self.variable = variable
        self.panel = Panel(self, bg=FIELD, border=BORDER, radius=10, pad=3)
        self.panel.pack(fill="x")
        row = tk.Frame(self.panel.inner, bg=FIELD)
        row.pack(fill="x")
        self.entry = tk.Entry(row, textvariable=variable, font=F["input"], bg=FIELD, fg=ACCENT_TEXT,
                              disabledbackground=FIELD, disabledforeground=ACCENT_PRESS,
                              insertbackground=ACCENT_TEXT, insertwidth=px(2), relief="flat", bd=0,
                              highlightthickness=0, selectbackground=ACCENT_SOFT, selectforeground=TEXT)
        self.entry.pack(side="left", fill="x", expand=True, padx=(px(8), 0), pady=px(4))
        self.clear = tk.Label(row, text="×", width=2, font=F["brand"], fg=FAINT, bg=FIELD, cursor="hand2")
        self.clear.pack(side="right", padx=(px(2), px(4)))
        self.clear.bind("<Enter>", lambda e: self.clear.configure(fg=ACCENT_TEXT))
        self.clear.bind("<Leave>", lambda e: self.clear.configure(fg=FAINT))
        self.clear.bind("<Button-1>", self._clear)
        self.entry.bind("<FocusIn>", lambda e: self.panel.set_border(ACCENT_TEXT))
        self.entry.bind("<FocusOut>", lambda e: self.panel.set_border(BORDER))
        self.entry.bind("<Return>", on_return)
        self.trace = variable.trace_add("write", lambda *a: self._refresh())
        self.bind("<Destroy>", self._forget, add="+")
        self._refresh()

    def _forget(self, event):
        # When the list is rebuilt, the old box stops listening to name changes.
        if event.widget is self and self.trace:
            try:
                self.variable.trace_remove("write", self.trace)
            except tk.TclError:
                pass
            self.trace = None

    def _refresh(self):
        # The × is only shown when something is typed.
        self.clear.configure(text="×" if self.variable.get() else "")

    def _clear(self, event=None):
        if str(self.entry["state"]) == "normal":
            self.variable.set("")
            self.entry.focus_set()

    def set_state(self, state):
        self.entry.configure(state=state)
        self.clear.configure(cursor="hand2" if state == "normal" else "arrow")


class IconButton(tk.Canvas):
    """Tiny drawn button without text: "copy" (two sheets), "paste" (clipboard)
    or "clear" (bin). Grey; orange on hover; a green ✓ for a moment when clicked."""

    def __init__(self, parent, kind, command, confirm=True):
        size = px(18)
        super().__init__(parent, width=size, height=size, bg=parent["bg"], highlightthickness=0, bd=0,
                         cursor="hand2")
        self.kind, self.command, self.confirm = kind, command, confirm
        self.size, self.color, self.done, self.state = size, FAINT, False, "normal"
        self.bind("<Enter>", lambda e: self._paint(ACCENT_TEXT if self.state == "normal" else FAINT))
        self.bind("<Leave>", lambda e: self._paint(FAINT))
        self.bind("<Button-1>", self._click)
        self._draw()

    def _paint(self, color):
        self.color = color
        self._draw()

    def _draw(self):
        self.delete("all")
        s, w = self.size, max(1, px(1.4))
        color = self.color if self.state == "normal" else BORDER_STRONG
        if self.done:
            self.create_line(s * .2, s * .55, s * .42, s * .76, s * .82, s * .28, fill=SUCCESS, width=px(2))
        elif self.kind == "copy":
            self.create_rectangle(s * .35, s * .15, s * .85, s * .65, outline=color, width=w)
            self.create_rectangle(s * .15, s * .35, s * .65, s * .85, outline=color, width=w, fill=self["bg"])
        elif self.kind == "paste":
            self.create_rectangle(s * .2, s * .22, s * .8, s * .88, outline=color, width=w)
            self.create_rectangle(s * .36, s * .1, s * .64, s * .3, outline=color, width=w, fill=self["bg"])
            self.create_line(s * .34, s * .5, s * .66, s * .5, fill=color, width=w)
            self.create_line(s * .34, s * .68, s * .58, s * .68, fill=color, width=w)
        elif self.kind == "clear":
            self.create_line(s * .15, s * .27, s * .85, s * .27, fill=color, width=w)
            self.create_line(s * .4, s * .27, s * .4, s * .15, s * .6, s * .15, s * .6, s * .27, fill=color, width=w)
            self.create_polygon(s * .25, s * .33, s * .75, s * .33, s * .7, s * .88, s * .3, s * .88,
                                outline=color, fill="", width=w)
            self.create_line(s * .43, s * .45, s * .43, s * .76, fill=color, width=w)
            self.create_line(s * .57, s * .45, s * .57, s * .76, fill=color, width=w)

    def _click(self, event):
        if self.state != "normal":
            return
        self.command()
        if self.confirm:
            self.done = True
            self._draw()
            self.after(1200, self._reset)

    def _reset(self):
        if not self.winfo_exists():
            return
        self.done = False
        self._draw()

    def set_state(self, state):
        self.state = state
        self.configure(cursor="hand2" if state == "normal" else "arrow")
        self._draw()


def fix_link(text):
    """Returns the link ready to download, or None if it does not look like one.
    Links pasted without https:// (youtube.com/..., youtu.be/...) get it added."""
    text = text.strip()
    full = core.normalize_link(text)
    if full:
        return full
    if re.match(r"^[\w-]+(\.[\w-]+)+(/\S*)?$", text):
        return "https://" + text
    return None


def keep_failed_lines(text, failed_urls):
    """Returns the original lines whose normalized link failed, keeping their order
    and spelling so the name boxes still match."""
    failed = set(failed_urls)
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if line and fix_link(line) in failed:
            lines.append(line)
    return lines


def extract_links(text):
    """Keeps only the web links of a pasted text, one per item.
    Removes anything around them, such as the date and name that Telegram adds
    ("[27/11/2026 12:53] Juan: https://..."). Returns [] if there is no link."""
    links = re.findall(r"https?://[^\s,;<>\"']+", text, re.IGNORECASE)
    return [fix_link(link.rstrip(".,;:)]}>\"'")) for link in links]


def unique_link_lines(lines):
    """Removes lines that point to the same link after adding https:// or lowering the scheme."""
    seen = set()
    unique = []
    for line in lines:
        key = fix_link(line) or line
        if key in seen:
            continue
        seen.add(key)
        unique.append(line)
    return unique


def links_from_file(path):
    """Reads links from a text file: full URLs or bare domains, one per line."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except UnicodeError:
        try:
            text = Path(path).read_text(encoding="utf-16")
        except (OSError, UnicodeError):
            return []
    except OSError:
        return []
    links = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        found = extract_links(line)
        if found:
            links.extend(found)
        else:
            url = fix_link(line)
            if url:
                links.append(url)
    return links


def short_link(url, size=30):
    text = re.sub(r"^https?://(www\.)?", "", url)
    return text if len(text) <= size else text[:size - 1] + "…"


class Progress(tk.Canvas):
    """Thin progress bar."""

    def __init__(self, parent):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, height=px(4), width=1)
        self.value, self.color = 0, ACCENT_TEXT
        self.bind("<Configure>", lambda e: self._draw())

    def set(self, value, color=None):
        self.value = max(0, min(100, value))
        self.color = color or self.color
        self._draw()

    def _draw(self):
        self.delete("all")
        w, h = self.winfo_width(), px(4)
        rounded_rect(self, 0, 0, w, h, h / 2, fill=FIELD, outline=FIELD)
        filled = w * self.value / 100
        if filled >= h:
            rounded_rect(self, 0, 0, filled, h, h / 2, fill=self.color, outline=self.color)


def make_logo(parent, kind="download"):
    size = px(38)
    c = tk.Canvas(parent, width=size, height=size, bg=parent["bg"], highlightthickness=0, bd=0)
    rounded_rect(c, 0, 0, size, size, px(10), fill=ACCENT, outline=ACCENT)
    mid, w = size / 2, max(2, px(2.8))
    if kind == "reduce":
        # Two arrows pointing inwards: "smaller".
        shape = (px(6), px(6), px(4))
        c.create_line(size * 0.78, size * 0.22, size * 0.55, size * 0.45, fill=ON_ACCENT, width=w,
                      arrow="last", arrowshape=shape, capstyle="round")
        c.create_line(size * 0.22, size * 0.78, size * 0.45, size * 0.55, fill=ON_ACCENT, width=w,
                      arrow="last", arrowshape=shape, capstyle="round")
        return c
    c.create_line(mid, size * 0.24, mid, size * 0.62, fill=ON_ACCENT, width=w,
                  arrow="last", arrowshape=(px(7), px(7), px(5)), capstyle="round")
    c.create_line(size * 0.30, size * 0.76, size * 0.70, size * 0.76, fill=ON_ACCENT, width=w, capstyle="round")
    return c


def window_icon(root):
    icon = tk.PhotoImage(width=32, height=32)
    icon.put(ACCENT, to=(0, 0, 32, 32))
    icon.put(ON_ACCENT, to=(14, 6, 18, 18))
    for i in range(6):
        icon.put(ON_ACCENT, to=(9 + i, 16 + i, 23 - i, 17 + i))
    icon.put(ON_ACCENT, to=(9, 25, 23, 27))
    root.iconphoto(True, icon)
    root._icon = icon
    ico = APP / "videofetch.ico"
    if sys.platform == "win32" and ico.exists():
        try:
            root.iconbitmap(str(ico))           # this window
            root.iconbitmap(default=str(ico))   # and any dialog it opens
        except tk.TclError:
            pass
        root.after(50, lambda: taskbar_icon(root, ico))


def taskbar_icon(root, ico):
    """Give the window the real .ico (big and small) so Windows shows it on the
    taskbar and in Alt+Tab instead of the Python logo."""
    if sys.platform != "win32" or not ico.exists():
        return
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.LoadImageW.restype = wintypes.HANDLE
        user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT,
                                      ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.SendMessageW.restype = ctypes.c_ssize_t
        user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.GetParent.restype = wintypes.HWND
        user32.GetParent.argtypes = [wintypes.HWND]
        root.update_idletasks()
        hwnd = user32.GetParent(root.winfo_id()) or root.winfo_id()
        image_icon, load_from_file, wm_seticon = 1, 0x10, 0x80
        for kind, metric in ((1, 11), (0, 49)):  # ICON_BIG / SM_CXICON, ICON_SMALL / SM_CXSMICON
            size = user32.GetSystemMetrics(metric)
            handle = user32.LoadImageW(None, str(ico), image_icon, size, size, load_from_file)
            if handle:
                user32.SendMessageW(hwnd, wm_seticon, kind, handle)
                root._taskbar_icons = getattr(root, "_taskbar_icons", []) + [handle]
    except Exception:
        pass


def dark_title_bar(root):
    """Dark title bar in the same colour as the window (Windows 10/11)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        dwm = ctypes.windll.dwmapi
        r, g, b = (int(BG[i:i + 2], 16) for i in (1, 3, 5))
        light = (0.299 * r + 0.587 * g + 0.114 * b) > 127
        dark = ctypes.c_int(0 if light else 1)
        for attribute in (20, 19):
            if dwm.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(dark), ctypes.sizeof(dark)) == 0:
                break
        color = ctypes.c_int(r | (g << 8) | (b << 16))
        dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(color), ctypes.sizeof(color))
    except Exception:
        pass


def label(parent, text="", font="body", fg=None, **kw):
    return tk.Label(parent, text=text, font=F[font], fg=fg or TEXT, bg=parent["bg"], **kw)


def eyebrow(parent, number, text):
    return label(parent, f"{number} — {text.upper()}", "eyebrow", FAINT)


# Option texts (in the chosen language; see idiomas.py).
def format_hints():
    return [t("hint_mp4"), t("hint_mp3")]


def quality_hints():
    return [t("hint_720"), t("hint_1080"), t("hint_max")]


def browser_hints():
    return [t("cookies_firefox"), t("cookies_chrome")]


BROWSER_KEYS = ["firefox", "chrome"]
FORMAT_KEYS = ["mp4", "mp3"]  # same order as the MP4 / MP3 buttons
QUALITY_KEYS = ["720", "1080", "original"]  # same order as the 720p / 1080p / Best buttons
SUBTITLE_KEYS = ["es", "en"]  # same order as the ES / EN subtitle buttons
WHISPER_KEYS = list(core.WHISPER_MODELS)  # base, small, medium
WHISPER_LABEL_KEYS = ["whisper_fast", "whisper_normal", "whisper_precise"]


def subtitle_language(saved, window_language):
    """Returns the saved subtitle language, or the window language if none is saved."""
    if saved in SUBTITLE_KEYS:
        return saved
    return window_language if window_language in SUBTITLE_KEYS else "en"


def saved_whisper_model(value):
    """Returns a valid saved Whisper model, or the default one."""
    return value if value in WHISPER_KEYS else core.WHISPER_MODEL


def parse_geometry(value, screen_width, screen_height, min_width=780, min_height=420):
    """Returns (width, height, x, y) if the saved geometry fits on screen, else None."""
    match = re.match(r"^(\d+)x(\d+)([+-]\d+)([+-]\d+)$", str(value or "").strip())
    if not match:
        return None
    width, height, x, y = (int(part) for part in match.groups())
    if width < min_width or height < min_height:
        return None
    if width > screen_width or height > screen_height:
        return None
    if x < 0 or y < 0 or x + width > screen_width or y + height > screen_height:
        return None
    return width, height, x, y
SETTINGS = APP / "videofetch_ajustes.json"


def load_settings():
    try:
        import json
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_settings(**values):
    try:
        import json
        data = load_settings()
        data.update(values)
        SETTINGS.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


# ── Reduce size: screen to compress a video already on the computer ──────
class DropZone(Panel):
    """Panel with a dashed border where a video can be dropped."""

    def _redraw(self, event):
        super()._redraw(event)
        self.itemconfigure("shape", dash=(px(6), px(4)), width=max(1, px(1.5)))


def enable_drag_and_drop(root):
    """Loads tkdnd (from the tkinterdnd2 package in SISTEMA). Returns True if it works.
    Without it, the screen still works with the "Choose video" button."""
    try:
        import tkinterdnd2
        from tkinterdnd2 import TkinterDnD
    except Exception:
        return False
    try:
        TkinterDnD._require(root)
        return True
    except Exception:
        pass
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


def all_widgets(widget):
    yield widget
    for child in widget.winfo_children():
        yield from all_widgets(child)


def device_key(encoder):
    """Encoder name -> text key of the part of the computer that does the work."""
    if "nvenc" in encoder:
        return "device_nvidia"
    if "qsv" in encoder:
        return "device_intel"
    if "amf" in encoder:
        return "device_amd"
    return "device_cpu"


CODEC_NAMES = {"h264": "H.264", "hevc": "H.265", "vp9": "VP9", "av1": "AV1", "vp8": "VP8", "mpeg4": "MPEG-4"}
REDUCE_MODES = ["compatible", "max"]  # same order as the Compatible / Maximum saving buttons
REDUCE_RESOLUTIONS = ["original", "1080", "720"]  # same order as Original / 1080p / 720p


class ReduceScreen:
    """Second screen of the window: "Reduce size". Shares the window, the events queue
    and the activity log with the download screen (App)."""

    def setup_reduce(self):
        self.r_area = None
        self.r_path = None
        self.r_details = None
        self.reducing = False
        self.r_cancel = threading.Event()
        self.r_estimates = {}  # (video, mode, resolution) -> measured estimate, so it is not measured twice
        self.r_est_token = 0   # a newer estimate (or a reduction) makes the older one stop
        self.r_result_path = None
        self.dnd = enable_drag_and_drop(self.root)
        if self.dnd:
            self.r_drop_cmd = self.root.register(self.r_dropped)
            self.r_enter_cmd = self.root.register(lambda *a: self.r_drop_hover(True))
            self.r_leave_cmd = self.root.register(lambda *a: self.r_drop_hover(False))

    # ── Switching screens ──
    def open_reduce(self):
        if self.running or self.updating:
            return
        if self.r_area is None:
            self.build_reduce_ui()
            self.r_set_empty()
        self.area.pack_forget()
        self.r_area.pack(fill="both", expand=True)
        self.relayout_reduce()

    def close_reduce(self):
        if self.reducing:
            return
        self.r_area.pack_forget()
        self.area.pack(fill="both", expand=True)
        # Back to the height the download screen needs (the reduce screen may have made it taller).
        usable = self.root.winfo_screenheight() - px(90)
        self.root.geometry(f"{self.root.winfo_width()}x{min(usable, self.required_height())}")
        self.area._resize()

    def forget_reduce(self):
        """The screen is drawn again next time (language change)."""
        if getattr(self, "r_area", None) is not None:
            self.r_area.destroy()
            self.r_area = None

    # ── Drawing ──
    def build_reduce_ui(self):
        self.r_area = ScrollArea(self.root)
        frame = tk.Frame(self.r_area.content, bg=BG)
        frame.pack(fill="both", expand=True, padx=px(36), pady=(px(28), px(30)))

        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x")
        make_logo(header, "reduce").pack(side="left")
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left", padx=(px(12), 0))
        label(brand, "VideoFetch", "brand").pack(anchor="w")
        label(brand, t("reduce_title"), "small", MUTED).pack(anchor="w")
        Chip(header, f"v{APP_VERSION}", fg=MUTED, font=F["mono"]).pack(side="right")

        label(frame, t("reduce_title"), "title").pack(anchor="w", pady=(px(34), px(6)))
        label(frame, t("reduce_lead"), "lead", MUTED).pack(anchor="w", pady=(0, px(28)))

        card = Panel(frame)
        card.pack(fill="x")
        body = card.inner
        eyebrow(body, "01", t("reduce_video")).pack(anchor="w", pady=(0, px(12)))
        self.r_video_box = tk.Frame(body, bg=SURFACE)
        self.r_video_box.pack(fill="x")

        # 02 · 03 · 04: only shown once a video is chosen.
        self.r_options = tk.Frame(body, bg=SURFACE)
        options = self.r_options

        def divider():
            tk.Frame(options, bg=BORDER, height=1).pack(fill="x", pady=px(20))

        divider()
        row = tk.Frame(options, bg=SURFACE)
        row.pack(fill="x")
        saved = load_settings().get("reduce_mode")
        self.r_mode = Segmented(row, [t("mode_compatible"), t("mode_max")],
                                index=REDUCE_MODES.index(saved) if saved in REDUCE_MODES else 0,
                                command=self.r_on_mode, min_width=330)
        # Packed first, so a long hint never pushes the buttons out of the window.
        self.r_mode.pack(side="right", padx=(px(16), 0))
        text = tk.Frame(row, bg=SURFACE)
        text.pack(side="left", fill="x", expand=True)
        eyebrow(text, "02", t("reduce_mode")).pack(anchor="w")
        self.r_mode_hint = tk.StringVar()
        label(text, textvariable=self.r_mode_hint, font="body", fg=MUTED).pack(anchor="w", pady=(px(4), 0))

        divider()
        row = tk.Frame(options, bg=SURFACE)
        row.pack(fill="x")
        saved_resolution = load_settings().get("reduce_resolution")
        resolution_index = (REDUCE_RESOLUTIONS.index(saved_resolution)
                            if saved_resolution in REDUCE_RESOLUTIONS else 0)
        self.r_resolution = Segmented(row, ["Original", "1080p", "720p"], index=resolution_index,
                                      command=self.r_on_resolution, min_width=330)
        self.r_resolution.pack(side="right", padx=(px(16), 0))
        text = tk.Frame(row, bg=SURFACE)
        text.pack(side="left", fill="x", expand=True)
        eyebrow(text, "03", t("reduce_resolution")).pack(anchor="w")
        resolution_hint_keys = {"original": "hint_res_original", "1080": "hint_res_1080",
                                "720": "hint_res_720"}
        self.r_resolution_hint = tk.StringVar(
            value=t(resolution_hint_keys[REDUCE_RESOLUTIONS[resolution_index]]))
        label(text, textvariable=self.r_resolution_hint, font="body", fg=MUTED).pack(anchor="w", pady=(px(4), 0))

        divider()
        eyebrow(options, "04", t("estimate")).pack(anchor="w")
        self.r_estimate = tk.StringVar()
        label(options, textvariable=self.r_estimate, font="big", fg=TEXT).pack(anchor="w", pady=(px(8), px(10)))
        self.r_estimate_bar = Progress(options)
        self.r_estimate_bar.pack(fill="x")
        self.r_estimate_note = tk.StringVar(value=t("estimate_note"))
        self.r_estimate_label = label(options, textvariable=self.r_estimate_note, font="small", fg=FAINT)
        self.r_estimate_label.pack(anchor="w", pady=(px(10), 0))

        divider()
        row = tk.Frame(options, bg=SURFACE)
        row.pack(fill="x")
        text = tk.Frame(row, bg=SURFACE)
        text.pack(side="left", fill="x", expand=True)
        eyebrow(text, "05", t("save_as")).pack(anchor="w")
        self.r_target = tk.StringVar()
        label(text, textvariable=self.r_target, font="mono", fg=TEXT).pack(anchor="w", pady=(px(5), 0))
        label(text, t("save_note"), "small", FAINT).pack(anchor="w", pady=(px(4), 0))
        Button(row, t("open_folder"), self.r_open_folder, height=36, padx=16).pack(side="right")

        # Status and progress
        status_row = tk.Frame(frame, bg=BG)
        status_row.pack(fill="x", pady=(px(26), px(10)))
        self.r_dot = tk.Canvas(status_row, width=px(8), height=px(8), bg=BG, highlightthickness=0, bd=0)
        self.r_dot.create_oval(0, 0, px(8), px(8), fill=FAINT, outline="", tags="dot")
        self.r_dot.pack(side="left", padx=(0, px(10)))
        self.r_status = tk.StringVar()
        label(status_row, textvariable=self.r_status, font="body", fg=TEXT, anchor="w").pack(
            side="left", fill="x", expand=True)
        self.r_percent = tk.StringVar(value="")
        label(status_row, textvariable=self.r_percent, font="mono", fg=MUTED).pack(side="right")
        self.r_progress = Progress(frame)
        self.r_progress.pack(fill="x")

        # Result (filled in when it finishes)
        self.r_result = Panel(frame)

        # Actions
        actions = tk.Frame(frame, bg=BG)
        actions.pack(fill="x", pady=(px(22), 0))
        self.r_actions = actions
        self.r_back = Button(actions, "‹  " + t("back"), self.close_reduce, height=40, padx=16)
        self.r_back.pack(side="left")
        self.r_start = Button(actions, t("reduce_button"), self.r_begin, kind="primary", height=44, padx=26)
        self.r_stop = Button(actions, t("cancel"), self.r_cancel_now, height=44, padx=20)

    def r_dot_color(self, color):
        self.r_dot.itemconfigure("dot", fill=color)

    def r_register_drop(self):
        """Every part of the screen accepts a dropped video."""
        if not self.dnd or self.r_area is None:
            return
        for widget in all_widgets(self.r_area):
            try:
                self.root.tk.call("tkdnd::drop_target", "register", widget._w, ("DND_Files",))
                self.root.tk.call("bind", widget._w, "<<Drop:DND_Files>>", f"{self.r_drop_cmd} %D")
                self.root.tk.call("bind", widget._w, "<<DropEnter>>", f"{self.r_enter_cmd}")
                self.root.tk.call("bind", widget._w, "<<DropLeave>>", f"{self.r_leave_cmd}")
            except tk.TclError:
                pass

    def r_drop_hover(self, inside):
        zone = getattr(self, "r_zone", None)
        if zone is not None and zone.winfo_exists():
            zone.set_border(ACCENT_TEXT if inside else BORDER_STRONG)
        return "copy"

    def r_dropped(self, *data):
        self.r_drop_hover(False)
        if self.reducing:
            return "refuse_drop"
        # tkdnd sends a Tcl list of paths; a path with spaces may come wrapped in {braces}.
        joined = " ".join(str(part) for part in data)
        files = [joined] if Path(joined).is_file() else []
        if not files:
            try:
                files = [item for item in self.root.tk.splitlist(joined) if Path(item).is_file()]
            except tk.TclError:
                files = []
        if files:
            # After the drop has finished, so Windows does not wait for us.
            self.root.after(10, lambda: self.r_load(files[0]))
        else:
            self.root.after(10, lambda: messagebox.showinfo(t("not_a_video_title"), t("not_a_video")))
        return "copy"

    # ── States ──
    def r_clear_box(self):
        for child in self.r_video_box.winfo_children():
            child.destroy()
        self.r_zone = None

    def r_set_empty(self):
        """No video yet: the drop zone and the Choose video button."""
        self.r_path, self.r_details = None, None
        self.r_result_path = None
        self.r_est_token += 1
        self.r_clear_box()
        zone = DropZone(self.r_video_box, bg=FIELD, border=BORDER_STRONG, radius=12, pad=26)
        zone.pack(fill="x")
        self.r_zone = zone
        inner = zone.inner
        icon = tk.Canvas(inner, width=px(52), height=px(52), bg=FIELD, highlightthickness=0, bd=0)
        icon.create_oval(0, 0, px(52), px(52), fill=ACCENT_SOFT, outline="")
        s = px(52)
        rounded_rect(icon, s * 0.26, s * 0.32, s * 0.74, s * 0.68, px(3), fill="", outline=ACCENT_HOVER,
                     width=max(1, px(2)))
        icon.create_polygon(s * 0.44, s * 0.42, s * 0.44, s * 0.58, s * 0.58, s * 0.50, fill=ACCENT_HOVER)
        icon.pack(pady=(px(4), px(12)))
        if self.dnd:
            label(inner, t("drop_here"), "big", TEXT).pack()
            label(inner, t("drop_or"), "small", MUTED).pack(pady=px(6))
        Button(inner, t("choose_video"), self.r_choose, kind="primary", height=42, padx=24).pack(
            pady=(0 if self.dnd else px(4), px(12)))
        label(inner, t("drop_types") if self.dnd else t("drop_off"), "small", FAINT).pack(pady=(0, px(4)))
        self.r_options.pack_forget()
        self.r_result.pack_forget()
        self.r_start.pack_forget()
        self.r_stop.pack_forget()
        self.r_status.set(t("reduce_empty"))
        self.r_percent.set("")
        self.r_progress.set(0, ACCENT)
        self.r_dot_color(FAINT)
        self.r_register_drop()
        self.relayout_reduce()

    def r_choose(self):
        start = self.r_path.parent if self.r_path else getattr(self, "destination", DOWNLOADS)
        patterns = " ".join("*" + ext for ext in core.VIDEO_TYPES)
        chosen = filedialog.askopenfilename(
            parent=self.root, title=t("choose_title"), initialdir=str(start if start.exists() else ROOT),
            filetypes=[(t("video_files"), patterns), (t("all_files"), "*.*")])
        if chosen:
            self.r_load(chosen)

    def r_load(self, path):
        """Reads the chosen video and shows its data, the options and the Reduce size button."""
        if self.reducing:
            return
        path = Path(path)
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            messagebox.showerror(t("no_ffmpeg_title"), t("no_ffmpeg"))
            return
        details = None
        if path.is_file() and path.suffix.lower() in core.VIDEO_TYPES:
            self.root.configure(cursor="watch")
            self.root.update_idletasks()
            try:
                details = core.video_details(path)
            except Exception:
                details = None
            finally:
                self.root.configure(cursor="")
        if not details or not details["video"]:
            messagebox.showinfo(t("not_a_video_title"), t("not_a_video"))
            return
        self.r_path, self.r_details = path, details
        self.r_clear_box()

        row = Panel(self.r_video_box, bg=FIELD, border=BORDER, radius=12, pad=12)
        row.pack(fill="x")
        inner = row.inner
        png = core.video_thumbnail(path, details["duration"], height=px(72))
        picture = None
        if png:
            try:
                import base64
                picture = tk.PhotoImage(data=base64.b64encode(png).decode("ascii"))
            except tk.TclError:
                picture = None
        if picture is not None:
            thumb = tk.Label(inner, image=picture, bg=FIELD, bd=0)
            thumb.image = picture  # keep a reference or Tk clears the picture
        else:
            thumb = tk.Canvas(inner, width=px(128), height=px(72), bg=RAISED, highlightthickness=0, bd=0)
            thumb.create_polygon(px(56), px(24), px(56), px(48), px(76), px(36), fill=ACCENT_HOVER)
        thumb.pack(side="left")
        Button(inner, t("change_video"), self.r_choose, height=36, padx=16).pack(side="right")
        text = tk.Frame(inner, bg=FIELD)
        text.pack(side="left", fill="x", expand=True, padx=(px(16), px(12)))
        label(text, short_name(path.name, 60), "brand", TEXT).pack(anchor="w")
        codec = CODEC_NAMES.get(details["video"], str(details["video"]).upper())
        facts = [core.size_text(details["bytes"])]
        if details["width"] and details["height"]:
            facts.append(f"{details['width']}×{details['height']}")
        if details["duration"]:
            facts.append(core.duration_text(details["duration"]))
        facts.append(codec)
        label(text, " · ".join(facts), "mono", MUTED).pack(anchor="w", pady=(px(6), 0))

        self.r_options.pack(fill="x")
        self.r_result.pack_forget()
        self.r_stop.pack_forget()
        self.r_start.configure(state="normal")
        self.r_start.pack(side="right")
        self.r_on_mode(self.r_mode.current(), save=False)
        self.r_status.set(t("reduce_ready"))
        self.r_percent.set("")
        self.r_progress.set(0, ACCENT)
        self.r_dot_color(SUCCESS)
        self.r_register_drop()
        self.relayout_reduce()

    def r_on_resolution(self, index, save=True):
        resolution = REDUCE_RESOLUTIONS[index]
        if save:
            save_settings(reduce_resolution=resolution)
        hints = {"original": "hint_res_original", "1080": "hint_res_1080", "720": "hint_res_720"}
        self.r_resolution_hint.set(t(hints[resolution]))
        if self.r_details:
            self.r_on_mode(self.r_mode.current(), save=False)

    def r_on_mode(self, index, save=True):
        mode = REDUCE_MODES[index]
        resolution = REDUCE_RESOLUTIONS[self.r_resolution.current()]
        if save:
            save_settings(reduce_mode=mode)
        self.r_mode_hint.set(t("hint_mode_compatible") if mode == "compatible" else t("hint_mode_max"))
        if not self.r_details:
            return
        self.r_est_token += 1  # any estimate still running for another video/mode is discarded
        self.r_target.set(core.reduced_path(self.r_path).name)
        # The estimate is measured on the video itself (3 short test pieces), in the background.
        key = (str(self.r_path), mode, resolution)
        if key in self.r_estimates:
            self.r_show_estimate(self.r_estimates[key])
            return
        token = self.r_est_token
        self.r_estimate.set(t("estimating"))
        self.r_estimate_bar.set(0, ACCENT)
        self.r_estimate_note.set(t("estimating_note"))
        self.r_estimate_label.configure(fg=FAINT)
        path, details = self.r_path, self.r_details

        def work():
            try:
                plan = core.sample_estimate(path, details, mode, resolution=resolution,
                                            cancelled=lambda: token != self.r_est_token or self.reducing)
            except Exception:
                plan = core.reduce_plan(details, mode, resolution)
            if plan is not None:
                self.events.put(("r_estimate", (token, key, plan)))

        threading.Thread(target=work, daemon=True).start()

    def r_show_estimate(self, plan):
        before = self.r_details["bytes"]
        after = plan["estimate"]
        self.r_estimate.set(t("estimate_line", before=core.size_text(before),
                              after=core.size_text(after), pct=max(0, round((1 - after / before) * 100))))
        self.r_estimate_bar.set(after / before * 100, WARNING if plan["small"] else ACCENT)
        if plan["small"]:
            note = t("estimate_small")
        else:
            note = t("estimate_note_measured") if plan.get("measured") else t("estimate_note")
        self.r_estimate_note.set(note)
        self.r_estimate_label.configure(fg=WARNING if plan["small"] else FAINT)

    def r_open_folder(self):
        folder = self.r_path.parent if self.r_path else getattr(self, "destination", DOWNLOADS)
        folder.mkdir(exist_ok=True)
        os.startfile(str(folder))

    def r_open_result_file(self):
        path = getattr(self, "r_result_path", None)
        if path and Path(path).is_file():
            os.startfile(str(path))

    def r_lock(self, locked):
        state = "disabled" if locked else "normal"
        self.r_mode.configure(state=state)
        self.r_resolution.configure(state=state)
        self.r_back.configure(state=state)
        for widget in all_widgets(self.r_video_box):
            if isinstance(widget, Button):
                widget.configure(state=state)

    # ── Work ──
    def r_begin(self):
        if self.reducing or self.running or not self.r_path:
            return
        if not self.r_path.exists():
            messagebox.showinfo(t("not_a_video_title"), t("not_a_video"))
            self.r_set_empty()
            return
        self.reducing = True
        self.r_device = t("device_cpu")
        self.r_cancel.clear()
        self.r_lock(True)
        self.r_start.pack_forget()
        self.r_stop.configure(state="normal")
        self.r_stop.pack(side="right")
        self.r_result.pack_forget()
        self.r_dot_color(ACCENT)
        self.r_progress.set(0, ACCENT)
        self.r_percent.set("0 %")
        self.r_status.set(t("reducing_with", device=t("device_cpu")))
        mode = REDUCE_MODES[self.r_mode.current()]
        resolution = REDUCE_RESOLUTIONS[self.r_resolution.current()]
        # The test pieces stop (the GPU is needed now): any running estimate is discarded.
        self.r_est_token += 1
        if (str(self.r_path), mode, resolution) not in self.r_estimates:
            self.r_show_estimate(core.reduce_plan(self.r_details, mode, resolution))
        self.events.put(("log", f"— {t('reduce_title')}: {self.r_path.name} "
                                f"({t('mode_' + mode)}, {self.r_resolution_hint.get()})"))
        threading.Thread(target=self.r_work, args=(self.r_path, mode, resolution), daemon=True).start()

    def r_work(self, path, mode, resolution):
        def notify(kind, value=""):
            if kind == "progress":
                self.events.put(("r_progress", value))
            elif kind == "encoder":
                self.events.put(("r_encoder", value))
            elif kind == "cover":
                self.events.put(("r_cover", value))
            else:
                self.events.put(("log", value))

        try:
            result = core.reduce_video(path, mode, notify, cancelled=self.r_cancel.is_set,
                                       resolution=resolution)
        except Exception as exc:
            result = {"ok": False, "reason": str(exc)}
        self.events.put(("r_done", result))

    def r_cancel_now(self):
        self.r_cancel.set()
        self.r_status.set(t("reduce_cancelling"))
        self.r_dot_color(WARNING)
        self.r_stop.configure(state="disabled")

    def r_event(self, kind, value):
        """Messages from the reduce thread (called from App.poll)."""
        if self.r_area is None:
            return
        if kind == "r_progress":
            self.r_progress.set(value)
            self.r_percent.set(f"{value:.0f} %")
        elif kind == "r_encoder":
            self.r_device = t(device_key(value))
            if not self.r_cancel.is_set():
                self.r_status.set(t("reducing_with", device=self.r_device))
        elif kind == "r_estimate":
            token, key, plan = value
            if plan.get("measured"):
                self.r_estimates[key] = plan
            if token == self.r_est_token and self.r_details and not self.reducing:
                self.r_show_estimate(plan)
        elif kind == "r_cover":
            self.r_status.set(t("reduce_cover"))
        elif kind == "r_done":
            self.r_finish(value)

    def r_finish(self, result):
        self.reducing = False
        self.r_lock(False)
        self.r_stop.pack_forget()
        reason = result.get("reason", "")
        if result.get("ok"):
            device = getattr(self, "r_device", t("device_cpu"))
            self.r_status.set(t("reduce_done", device=device))
            self.r_dot_color(SUCCESS)
            self.r_progress.set(100, SUCCESS)
            self.r_percent.set("100 %")
            self.events.put(("log", t("reduce_done", device=device) + f" · {result['target'].name}"))
            self.r_target.set(result["target"].name)  # the file just saved, not the next free name
            self.r_show_result(result)
            return
        self.r_start.pack(side="right")
        self.r_progress.set(0, ACCENT)
        self.r_percent.set("")
        if reason == "cancelled":
            self.r_status.set(t("reduce_cancelled"))
            self.r_dot_color(WARNING)
        elif reason == "not_worth":
            self.r_status.set(t("reduce_not_worth"))
            self.r_dot_color(WARNING)
            messagebox.showinfo(t("reduce_title"), t("reduce_not_worth"))
        else:
            self.r_status.set(t("reduce_failed"))
            self.r_dot_color(DANGER)
            self.events.put(("log", t("reduce_failed") + ": " + reason))
            messagebox.showerror(t("reduce_failed"), t("reduce_failed_text", error=reason or "?"))
        self.r_on_mode(self.r_mode.current(), save=False)

    def r_show_result(self, result):
        """Before / now / saving, and the name of the new file."""
        panel = self.r_result
        for child in panel.inner.winfo_children():
            child.destroy()
        body = panel.inner
        top = tk.Frame(body, bg=SURFACE)
        top.pack(fill="x")
        check = tk.Canvas(top, width=px(30), height=px(30), bg=SURFACE, highlightthickness=0, bd=0)
        check.create_oval(0, 0, px(30), px(30), fill="#123222", outline="")
        check.create_line(px(9), px(15.5), px(13.5), px(20), px(21.5), px(11), fill=SUCCESS,
                          width=max(2, px(2.6)), capstyle="round", joinstyle="round")
        check.pack(side="left")
        label(top, t("done_title"), "big", TEXT).pack(side="left", padx=(px(12), 0))

        boxes = tk.Frame(body, bg=SURFACE)
        boxes.pack(fill="x", pady=(px(18), px(16)))
        before, after = result["before"], result["after"]
        saved = before - after
        pct = round(saved / before * 100) if before else 0
        cells = [(t("before"), core.size_text(before), MUTED, BORDER),
                 (t("after"), core.size_text(after), TEXT, ACCENT_TEXT),
                 (t("saving"), f"{core.size_text(saved)} · {pct} %", SUCCESS, BORDER)]
        for column, (title, value, color, border) in enumerate(cells):
            boxes.columnconfigure(column, weight=1, uniform="box")
            box = Panel(boxes, bg=FIELD, border=border, radius=10, pad=14)
            box.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else px(6), 0 if column == 2 else px(6)))
            label(box.inner, title.upper(), "eyebrow", FAINT).pack(anchor="w")
            label(box.inner, value, "big", color).pack(anchor="w", pady=(px(6), 0))

        label(body, t("saved_line", name=result["target"].name), "small", MUTED,
              wraplength=px(700), justify="left").pack(anchor="w")
        self.r_result_path = result["target"]
        buttons = tk.Frame(body, bg=SURFACE)
        buttons.pack(fill="x", pady=(px(16), 0))
        Button(buttons, t("open_folder"), self.r_open_folder, kind="primary", height=40, padx=20).pack(side="right")
        Button(buttons, t("open_file"), self.r_open_result_file, height=40, padx=18).pack(side="right", padx=(0, px(10)))
        Button(buttons, t("reduce_another"), self.r_set_empty, height=40, padx=18).pack(side="right", padx=(0, px(10)))
        panel.pack(fill="x", pady=(px(18), 0), before=self.r_actions)
        self.r_register_drop()
        self.relayout_reduce()
        self.root.after(50, lambda: self.r_area.canvas.yview_moveto(1.0))

    def relayout_reduce(self):
        if self.r_area is None:
            return
        for _ in range(2):
            self.root.update_idletasks()
            for widget in all_widgets(self.r_area.content):
                if isinstance(widget, Panel):
                    widget._fit()
        self.r_area._resize()
        # The window grows if the screen needs more room (never taller than the screen).
        if self.r_area.winfo_manager():
            usable = self.root.winfo_screenheight() - px(90)
            needed = self.r_area.needed_height()
            if needed > self.root.winfo_height():
                self.root.geometry(f"{self.root.winfo_width()}x{min(usable, needed)}")


def short_name(name, size=60):
    return name if len(name) <= size else name[:size - 12] + "…" + name[-11:]


# ── Application ───────────────────────────────────────────────────────────
class App(ReduceScreen):
    def __init__(self, root):
        self.root = root
        self.events = queue.Queue()
        self.running = False
        self.updating = False
        self.checking_updates = False
        self.note = None
        self.cancel = threading.Event()
        self.theme_name = saved_theme(load_settings().get("theme"))
        apply_theme(self.theme_name)
        setup_fonts(root)
        root.title("VideoFetch")
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)
        window_icon(root)
        dark_title_bar(root)
        self.name_vars = {}
        self.setup_reduce()
        self.build_ui()
        self.fit_window()
        self.root.after(100, self.poll)

    def build_ui(self):
        """Draws the whole window in the chosen language (repeated on language change)."""
        root = self.root
        self.card = None  # while drawing, do not recalculate heights of the previous window
        self.area = ScrollArea(root)
        self.area.pack(fill="both", expand=True)
        frame = tk.Frame(self.area.content, bg=BG)
        frame.pack(fill="both", expand=True, padx=px(36), pady=(px(28), px(30)))

        # Header
        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x")
        make_logo(header).pack(side="left")
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left", padx=(px(12), 0))
        label(brand, "VideoFetch", "brand").pack(anchor="w")
        label(brand, t("subtitle"), "small", MUTED).pack(anchor="w")
        Chip(header, f"v{APP_VERSION}", fg=MUTED, font=F["mono"]).pack(side="right")
        # Language: ES / EN, left of the version
        self.language = Segmented(header, ["ES", "EN"], index=LANGUAGES.index(get_language()),
                                  command=self.on_language, compact=True)
        self.language.pack(side="right", padx=(0, px(10)))
        # Maintenance: update yt-dlp and check for new releases (left of the language selector).
        self.check_button = Button(header, t("check_updates"), self.check_updates, kind="ghost",
                                   height=32, padx=10)
        self.check_button.pack(side="right", padx=(0, px(6)))
        self.update_button = Button(header, t("update_ytdlp"), self.update_tool, kind="ghost",
                                    height=32, padx=10)
        self.update_button.pack(side="right", padx=(0, px(4)))

        # Intro
        label(frame, t("title"), "title").pack(anchor="w", pady=(px(34), px(6)))
        label(frame, t("lead"), "lead", MUTED).pack(anchor="w", pady=(0, px(28)))

        # Main card
        card = Panel(frame)
        card.pack(fill="x")  # the card keeps its size; the links box does not stretch
        body = card.inner

        heading = tk.Frame(body, bg=SURFACE)
        heading.pack(fill="x")
        eyebrow(heading, "01", t("links")).pack(side="left")
        self.counter = Chip(heading, t("videos", n=0), fg=MUTED)
        self.counter.pack(side="right")
        self.load_file_button = Button(heading, t("load_file"), self.load_links_file,
                                       kind="ghost", height=30, padx=10)
        self.load_file_button.pack(side="right", padx=(0, px(6)))
        label(body, t("links_hint"), "body", MUTED).pack(anchor="w", pady=(px(2), px(14)))

        self.field = Panel(body, bg=FIELD, border=BORDER, radius=12, pad=6)
        self.field.pack(fill="x")  # fixed height (5 lines); more lines scroll inside
        self.urls = tk.Text(self.field.inner, height=5, wrap="word", font=F["input"], undo=True,
                            bg=FIELD, fg=TEXT, insertbackground=ACCENT, insertwidth=px(2),
                            selectbackground=ACCENT_SOFT, selectforeground=TEXT, relief="flat", bd=0,
                            highlightthickness=0, padx=px(10), pady=px(8))
        icons = tk.Frame(self.field.inner, bg=FIELD)
        icons.pack(side="right", fill="y", padx=(px(4), px(6)), pady=px(6))
        self.paste_icon = IconButton(icons, "paste", self.paste_links, confirm=False)
        self.paste_icon.pack(pady=(0, px(8)))
        self.clear_icon = IconButton(icons, "clear", lambda: self.urls.delete("1.0", "end"), confirm=False)
        self.clear_icon.pack()
        self.urls.pack(fill="both", expand=True)
        SlimScrollbar(self.field.inner, self.urls)
        self.placeholder = tk.Label(self.urls, text=t("placeholder"), font=F["input"],
                                    fg=FAINT, bg=FIELD, cursor="xterm")
        self.placeholder.place(x=px(10), y=px(8))
        self.placeholder.bind("<Button-1>", lambda e: self.urls.focus_set())
        self.urls.bind("<<Modified>>", self.update_count)
        self.urls.bind("<FocusIn>", lambda e: self.field.set_border(ACCENT_TEXT))
        self.urls.bind("<FocusOut>", lambda e: self.field.set_border(BORDER))
        self.urls.bind("<Control-Return>", self.shortcut)
        self.urls.bind("<Control-a>", self.select_all_links)
        self.urls.bind("<<Paste>>", self.paste_typed)  # Ctrl+V also keeps only the links
        root.bind("<Control-Return>", self.shortcut)
        root.bind("<Control-o>", self.shortcut_load_file)


        def divider():
            tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=px(20))

        def option_row(number, title, hint_var):
            row = tk.Frame(body, bg=SURFACE)
            row.pack(fill="x")
            text = tk.Frame(row, bg=SURFACE)
            text.pack(side="left", fill="x", expand=True)
            eyebrow(text, number, title).pack(anchor="w")
            label(text, textvariable=hint_var, font="body", fg=MUTED).pack(anchor="w", pady=(px(4), 0))
            return row

        divider()
        saved_format = load_settings().get("format")
        format_index = FORMAT_KEYS.index(saved_format) if saved_format in FORMAT_KEYS else 0
        self.format_hint = tk.StringVar(value=format_hints()[format_index])
        row = option_row("02", t("format"), self.format_hint)
        self.media = Segmented(row, [t("format_mp4"), t("format_mp3")], index=format_index,
                               command=self.on_format, min_width=250)
        self.media.pack(side="right")

        divider()
        # The last quality chosen is remembered (first time: Best).
        saved_quality = load_settings().get("quality")
        quality_index = QUALITY_KEYS.index(saved_quality) if saved_quality in QUALITY_KEYS else 2
        self.quality_hint = tk.StringVar(value=quality_hints()[quality_index])
        row = option_row("03", t("quality"), self.quality_hint)
        self.quality = Segmented(row, ["720p", "1080p", t("quality_max")], index=quality_index,
                                 command=self.on_quality, min_width=250)
        self.quality.pack(side="right")
        # SRT: also save subtitles (from the site, or created with AI) in the chosen language.
        self.srt = Toggle(row, "SRT", value=bool(load_settings().get("subtitles")), command=self.on_srt)
        self.srt.pack(side="right", padx=(0, px(10)))
        saved_model = saved_whisper_model(load_settings().get("whisper_model"))
        self.whisper_model = Segmented(row, [t(key) for key in WHISPER_LABEL_KEYS],
                                       index=WHISPER_KEYS.index(saved_model),
                                       command=self.on_whisper_model, compact=True)
        self.whisper_model.pack(side="right", padx=(0, px(6)))
        self.whisper_model.configure(state="normal" if self.srt.value else "disabled")
        saved_subtitle = load_settings().get("subtitle_lang")
        subtitle_index = SUBTITLE_KEYS.index(subtitle_language(saved_subtitle, get_language()))
        self.subtitle_lang = Segmented(row, ["ES", "EN"], index=subtitle_index,
                                       command=self.on_subtitle_lang, compact=True)
        self.subtitle_lang.pack(side="right", padx=(0, px(6)))
        self.subtitle_lang.configure(state="normal" if self.srt.value else "disabled")
        self.playlists = Toggle(row, t("playlists"), value=bool(load_settings().get("playlists")),
                                command=self.on_playlists)
        self.playlists.pack(side="right", padx=(0, px(6)))
        self.on_format(format_index, save=False)

        divider()
        eyebrow(body, "04", t("file_name")).pack(anchor="w", pady=(0, px(10)))
        # One box per link (with 0 or 1 link, just one). Empty = automatic name.
        self.names_holder = tk.Frame(body, bg=SURFACE)
        self.names_holder.pack(fill="x")
        self.name_fields = []
        self.shown_links = None
        self.build_names([])

        divider()
        row = tk.Frame(body, bg=SURFACE)
        row.pack(fill="x")
        text = tk.Frame(row, bg=SURFACE)
        text.pack(side="left", fill="x", expand=True)
        eyebrow(text, "05", t("destination")).pack(anchor="w")
        saved_destination = load_settings().get("destination")
        self.destination = DOWNLOADS
        if isinstance(saved_destination, str) and saved_destination.strip():
            saved_path = Path(saved_destination).expanduser()
            if saved_path.is_absolute():
                self.destination = saved_path
        self.destination_var = tk.StringVar(value=self.destination_text())
        label(text, font="mono", fg=TEXT, textvariable=self.destination_var).pack(anchor="w", pady=(px(5), 0))
        Button(row, t("open_folder"), self.open_folder, height=36, padx=16).pack(side="right")
        self.choose_folder_button = Button(row, t("choose_folder"), self.choose_folder, height=36, padx=16)
        self.choose_folder_button.pack(side="right", padx=(0, px(6)))
        self.open_toggle = Toggle(row, t("open_when_done"),
                                  value=bool(load_settings().get("open_when_done")),
                                  command=self.on_open_when_done)
        self.open_toggle.pack(side="right", padx=(0, px(6)))

        # Cookies: small line at the bottom of the card
        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(px(20), px(12)))
        saved = load_settings().get("browser")
        browser_index = BROWSER_KEYS.index(saved) if saved in BROWSER_KEYS else 0
        self.browser_hint = tk.StringVar(value=browser_hints()[browser_index])
        row = tk.Frame(body, bg=SURFACE)
        row.pack(fill="x")
        label(row, textvariable=self.browser_hint, font="tiny", fg=FAINT).pack(side="left")
        self.browser = Segmented(row, ["Firefox", "Chrome"], index=browser_index,
                                 command=self.on_browser, compact=True)
        self.browser.pack(side="right")
        # Theme: light, original dark or true-black AMOLED.
        row = tk.Frame(body, bg=SURFACE)
        row.pack(fill="x", pady=(px(10), 0))
        label(row, t("theme"), "tiny", FAINT).pack(side="left")
        theme_index = THEME_KEYS.index(saved_theme(load_settings().get("theme")))
        self.theme = Segmented(row, [t("theme_light"), t("theme_dark"), t("theme_amoled")],
                               index=theme_index, command=self.on_theme, compact=True)
        self.theme.pack(side="right")

        # Status and progress
        status_row = tk.Frame(frame, bg=BG)
        status_row.pack(fill="x", pady=(px(26), px(10)))
        self.dot = tk.Canvas(status_row, width=px(8), height=px(8), bg=BG, highlightthickness=0, bd=0)
        self.dot.create_oval(0, 0, px(8), px(8), fill=FAINT, outline="", tags="dot")
        self.dot.pack(side="left", padx=(0, px(10)))
        self.status = tk.StringVar(value=t("ready"))
        label(status_row, textvariable=self.status, font="body", fg=TEXT, anchor="w").pack(
            side="left", fill="x", expand=True)
        self.percent = tk.StringVar(value="")
        label(status_row, textvariable=self.percent, font="mono", fg=MUTED).pack(side="right")
        self.stats = tk.StringVar(value="")
        label(status_row, textvariable=self.stats, font="mono", fg=MUTED).pack(side="right", padx=(0, px(10)))
        self.progress = Progress(frame)
        self.progress.pack(fill="x")

        # Actions
        actions = tk.Frame(frame, bg=BG)
        actions.pack(fill="x", pady=(px(22), 0))
        self.details_button = Button(actions, t("show_activity"), self.toggle_details, kind="ghost", height=40, padx=14)
        self.details_button.pack(side="left")
        # Reduce size: opens the second screen (compress a video already on the computer).
        self.reduce_button = Button(actions, t("reduce_button"), self.open_reduce, height=40, padx=16)
        self.reduce_button.pack(side="left", padx=(px(6), 0))
        self.history_button = Button(actions, t("history"), self.show_history, kind="ghost", height=40, padx=14)
        self.history_button.pack(side="left", padx=(px(6), 0))
        self.tools_button = Button(actions, t("tools"), self.show_tools, kind="ghost", height=40, padx=12)
        self.tools_button.pack(side="left", padx=(px(6), 0))
        self.start_button = Button(actions, t("download"), self.start, kind="primary", height=44, padx=26)
        self.start_button.pack(side="right")
        self.stop_button = Button(actions, t("stop"), self.stop, height=44, padx=20)
        self.stop_button.configure(state="disabled")
        self.stop_button.pack(side="right", padx=px(10))

        self.details = Panel(frame, bg=FIELD, radius=12, pad=12)
        self.log = tk.Text(self.details.inner, height=7, wrap="word", state="disabled", font=F["mono"],
                           bg=FIELD, fg=MUTED, relief="flat", bd=0, highlightthickness=0,
                           selectbackground=ACCENT_SOFT, padx=px(4), pady=px(2))
        self.log.pack(fill="both", expand=True)
        SlimScrollbar(self.details.inner, self.log)
        self.copy_icon = IconButton(self.details.inner, "copy", self.copy_log)
        self.copy_icon.place(relx=1.0, x=-px(18), y=px(2), anchor="ne")

        self.card, self.frame = card, frame
        self.update_tools_state()

    def required_height(self):
        """Real height the window needs (rounded cards are measured separately)."""
        for _ in range(2):
            self.root.update_idletasks()
            self.field._fit()
            for field in self.name_fields:
                field.panel._fit()
            self.card._fit()
            if self.details.winfo_manager():
                self.details._fit()
        self.root.update_idletasks()
        return self.area.needed_height()

    def fit_window(self):
        """Opens the window at just the right size so nothing is cut off.
        On short screens, it shrinks the links box and centres the window."""
        usable = self.root.winfo_screenheight() - px(90)
        for lines in (5, 4, 3):
            self.urls.configure(height=lines)
            needed = self.required_height()
            if needed <= usable:
                break
        width = max(px(880), self.area.content.winfo_reqwidth())
        height = min(needed, usable)
        x = max(0, (self.root.winfo_screenwidth() - width) // 2)
        y = max(0, (usable - height) // 2)
        saved = parse_geometry(load_settings().get("window_geometry"),
                               self.root.winfo_screenwidth(), self.root.winfo_screenheight(),
                               px(780), px(420))
        if saved:
            width, height, x, y = saved
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(px(780), px(420))

    # ── Interface helpers ──
    def on_browser(self, index):
        self.browser_hint.set(browser_hints()[index])
        save_settings(browser=BROWSER_KEYS[index])

    def on_open_when_done(self, value):
        save_settings(open_when_done=value)

    def on_quality(self, index):
        save_settings(quality=QUALITY_KEYS[index])
        self.update_quality_hint()

    def on_srt(self, value):
        save_settings(subtitles=value)
        state = "normal" if value else "disabled"
        self.subtitle_lang.configure(state=state)
        self.whisper_model.configure(state=state)
        self.update_quality_hint()

    def on_subtitle_lang(self, index):
        save_settings(subtitle_lang=SUBTITLE_KEYS[index])
        self.update_quality_hint()

    def on_whisper_model(self, index):
        save_settings(whisper_model=WHISPER_KEYS[index])
        self.update_quality_hint()

    def on_playlists(self, value):
        save_settings(playlists=value)
        self.update_quality_hint()

    def update_quality_hint(self):
        """Hint under 03 · Quality, plus SRT and playlist notes when they are on."""
        text = t("hint_quality_mp3") if self.audio() else quality_hints()[self.quality.current()]
        if self.srt.value:
            index = self.whisper_model.current()
            text += " · " + t("hint_srt") + f" ({SUBTITLE_KEYS[self.subtitle_lang.current()].upper()})"
            text += " · " + t("hint_whisper", model=t(WHISPER_LABEL_KEYS[index]))
        if self.playlists.value:
            text += " · " + t("hint_playlist")
        self.quality_hint.set(text)

    def _capture_view(self):
        return dict(
            lines=int(self.urls.cget("height")),
            links=self.urls.get("1.0", "end-1c"),
            media=self.media.current(),
            quality=self.quality.current(),
            details=bool(self.details.winfo_manager()),
            log=self.log.get("1.0", "end-1c"),
        )

    def _rebuild_view(self, keep):
        self.area.destroy()
        self.forget_reduce()
        self.build_ui()
        self.root.configure(bg=BG)
        dark_title_bar(self.root)
        self.urls.configure(height=keep["lines"])
        if keep["links"]:
            self.urls.insert("1.0", keep["links"])
        if keep["media"]:
            self.media.index = keep["media"]
            self.media._draw()
            self.on_format(keep["media"])
        if keep["quality"] != self.quality.current():
            self.quality.index = keep["quality"]
            self.quality._draw()
            self.update_quality_hint()
        if keep["log"]:
            # Restore the exact log text (write_log would add an extra blank line).
            self.log.configure(state="normal")
            self.log.insert("end", keep["log"])
            self.log.see("end")
            self.log.configure(state="disabled")
        if keep["details"]:
            self.toggle_details()
        self.relayout()

    def on_language(self, index):
        """Switches the language and redraws the window without losing what was typed."""
        if self.running or self.updating:
            return
        keep = self._capture_view()
        set_language(LANGUAGES[index])
        save_settings(language=LANGUAGES[index])
        self._rebuild_view(keep)

    def on_theme(self, index):
        """Switches between light, dark (original) and AMOLED without losing state."""
        if self.running or self.updating:
            return
        keep = self._capture_view()
        self.theme_name = THEME_KEYS[index]
        save_settings(theme=self.theme_name)
        apply_theme(self.theme_name)
        self._rebuild_view(keep)

    def audio(self):
        return self.media.current() == 1

    def on_format(self, index, save=True):
        if save:
            save_settings(format=FORMAT_KEYS[index])
        self.format_hint.set(format_hints()[index])
        self.quality.configure(state="disabled" if self.audio() else "normal")
        self.update_quality_hint()

    def set_dot(self, color):
        self.dot.itemconfigure("dot", fill=color)

    def shortcut(self, event=None):
        if not (self.running or self.updating):
            self.start()
        return "break"

    def select_all_links(self, event=None):
        if str(self.urls["state"]) == "normal":
            self.urls.tag_remove("sel", "1.0", "end")
            self.urls.tag_add("sel", "1.0", "end-1c")
            self.urls.mark_set("insert", "1.0")
        return "break"

    def shortcut_load_file(self, event=None):
        if not (self.running or self.reducing or self.updating):
            self.load_links_file()
        return "break"

    def clean_clipboard(self):
        """Clipboard text with only the links, one per line. If it has no web link
        (for example youtube.com/... without https://), it is returned as it is."""
        try:
            text = self.root.clipboard_get().strip()
        except tk.TclError:
            return ""
        links = extract_links(text)
        return "\n".join(links) if links else text

    def insert_links(self, text, where):
        """Inserts the text on lines of its own, so it never sticks to another link."""
        before = self.urls.get(f"{where} linestart", where)
        self.urls.edit_separator()  # Ctrl+Z undoes the whole paste at once
        self.urls.insert(where, ("\n" if before.strip() else "") + text + "\n")
        self.urls.edit_separator()
        self.urls.see("insert")

    def paste_links(self):
        if self.running:
            return
        text = self.clean_clipboard()
        if text:
            self.urls.mark_set("insert", "end-1c")
            self.insert_links(text, "insert")

    def load_links_file(self):
        if self.running or self.reducing or self.updating:
            return
        chosen = filedialog.askopenfilename(
            parent=self.root, title=t("choose_links_file"),
            filetypes=[(t("text_files"), "*.txt"), (t("all_files"), "*.*")])
        if not chosen:
            return
        links = links_from_file(chosen)
        if not links:
            messagebox.showinfo(t("choose_links_file"), t("no_links_file"))
            return
        self.urls.mark_set("insert", "end-1c")
        self.insert_links("\n".join(links), "insert")
        self.urls.focus_set()

    def paste_typed(self, event=None):
        """Ctrl+V inside the links box: same cleaning as the paste button,
        but the links go where the cursor is."""
        if self.running:
            return "break"
        text = self.clean_clipboard()
        if text:
            if self.urls.tag_ranges("sel"):
                self.urls.delete("sel.first", "sel.last")
            self.insert_links(text, "insert")
        return "break"

    def update_count(self, event=None):
        if not self.urls.edit_modified():
            return
        content = self.urls.get("1.0", "end")
        raw_lines = [line.strip() for line in content.splitlines() if line.strip()]
        lines = unique_link_lines(raw_lines)
        count = len(lines)
        repeated = len(raw_lines) - count
        text = t("videos", n=count)
        if repeated:
            text += " · " + t("repeated", n=repeated)
        self.counter.set_text(text, fg=TEXT if count else MUTED)
        if content.strip():
            self.placeholder.place_forget()
        else:
            self.placeholder.place(x=px(10), y=px(8))
        self.urls.edit_modified(False)
        self.urls.see("insert")  # like a word processor: always show the line being typed
        self.build_names(lines)

    def name_var(self, key):
        if key not in self.name_vars:
            self.name_vars[key] = tk.StringVar()
        return self.name_vars[key]

    def build_names(self, links):
        """Rebuilds the list of name boxes when the links change."""
        if tuple(links) == self.shown_links:
            return
        self.shown_links = tuple(links)
        # Whatever was typed before pasting the first link moves to that link.
        if links and self.name_vars.get("") and self.name_vars[""].get() and not self.name_var(links[0]).get():
            self.name_var(links[0]).set(self.name_vars[""].get())
            self.name_vars[""].set("")
        for child in self.names_holder.winfo_children():
            child.destroy()
        self.name_fields = []
        if len(links) <= 1:
            field = NameField(self.names_holder, self.name_var(links[0] if links else ""), self.shortcut)
            field.pack(fill="x")
            self.name_fields.append(field)
        else:
            visible = 4
            canvas = tk.Canvas(self.names_holder, bg=SURFACE, highlightthickness=0, bd=0, height=1)
            inner = tk.Frame(canvas, bg=SURFACE)
            window = canvas.create_window(0, 0, window=inner, anchor="nw")
            canvas.pack(side="left", fill="x", expand=True, anchor="n")
            for index, link in enumerate(links, 1):
                row = tk.Frame(inner, bg=SURFACE)
                row.pack(fill="x", pady=(0, px(6)))
                tk.Label(row, text=f"{index:>2} · {short_link(link)}", font=F["mono"], fg=FAINT, bg=SURFACE,
                         width=36, anchor="w").pack(side="left", padx=(0, px(10)))
                field = NameField(row, self.name_var(link), self.shortcut)
                field.pack(side="left", fill="x", expand=True)
                self.name_fields.append(field)
            for widget in (canvas, inner):
                widget.wheel_target = canvas
            inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=(0, 0, e.width, e.height)))
            canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
            self.root.update_idletasks()
            row_height = inner.winfo_reqheight() / len(links)
            canvas.configure(height=int(row_height * min(len(links), visible)), yscrollincrement=int(row_height))
            if len(links) > visible:
                SlimScrollbar(self.names_holder, canvas)
            for widget in inner.winfo_children():
                widget.wheel_target = canvas
        if self.running:
            for field in self.name_fields:
                field.set_state("disabled")
        self.relayout()

    def relayout(self):
        """Recalculates heights when the content changes (more boxes, activity...)."""
        if getattr(self, "card", None) is None:
            return
        self.required_height()
        self.area._resize()

    def toggle_details(self):
        if self.details.winfo_manager():
            self.details.pack_forget()
            self.details_button.configure(text=t("show_activity"))
            # Back to the window's normal height (it no longer stays tall).
            usable = self.root.winfo_screenheight() - px(90)
            self.root.geometry(f"{self.root.winfo_width()}x{min(usable, self.required_height())}")
            self.area._resize()
        else:
            self.details.pack(fill="x", pady=(px(14), 0))
            self.details_button.configure(text=t("hide_activity"))
            needed = self.required_height()
            self.area._resize()
            usable = self.root.winfo_screenheight() - px(90)
            self.root.geometry(f"{self.root.winfo_width()}x{min(usable, max(self.root.winfo_height(), needed))}")

    def destination_text(self):
        if self.destination == DOWNLOADS:
            return "VIDEOFETCH \\ DOWNLOADS"
        return short_name(str(self.destination), 56)

    def choose_folder(self):
        if self.running or self.reducing or self.updating:
            return
        initial = self.destination if self.destination.is_dir() else DOWNLOADS
        chosen = filedialog.askdirectory(parent=self.root, title=t("choose_folder_title"),
                                         initialdir=str(initial if initial.is_dir() else ROOT))
        if not chosen:
            return
        self.destination = Path(chosen)
        save_settings(destination=str(self.destination))
        self.destination_var.set(self.destination_text())

    def open_folder(self):
        try:
            folder = core.prepare_destination(self.destination)
        except OSError:
            messagebox.showerror(t("destination_failed_title"),
                                 t("destination_failed", path=self.destination))
            return
        os.startfile(str(folder))

    def set_inputs(self, enabled):
        state = "normal" if enabled else "disabled"
        self.urls.configure(state=state, fg=TEXT if enabled else MUTED)
        self.paste_icon.set_state(state)
        self.clear_icon.set_state(state)
        self.media.configure(state=state)
        self.browser.configure(state=state)
        self.language.configure(state=state)
        self.theme.configure(state=state)
        self.srt.configure(state=state)
        subtitle_state = "normal" if enabled and self.srt.value else "disabled"
        self.subtitle_lang.configure(state=subtitle_state)
        self.whisper_model.configure(state=subtitle_state)
        self.playlists.configure(state=state)
        for field in self.name_fields:
            field.set_state(state)
        self.quality.configure(state="normal" if enabled and not self.audio() else "disabled")
        self.start_button.configure(state=state)
        self.load_file_button.configure(state=state)
        self.reduce_button.configure(state=state)
        self.choose_folder_button.configure(state=state)
        self.open_toggle.configure(state=state)
        self.stop_button.configure(state="disabled" if enabled else "normal")
        self.update_tools_state()

    def update_tools_state(self):
        state = "disabled" if (self.running or self.reducing or self.updating or self.checking_updates) else "normal"
        self.update_button.configure(state=state)
        self.check_button.configure(state=state)

    # ── Updates ──
    def update_tool(self):
        if self.running or self.reducing or self.updating or self.checking_updates:
            return
        self.updating = True
        self.set_inputs(False)
        self.stop_button.configure(state="disabled")
        self.set_dot(ACCENT)
        self.status.set(t("update_tool_status"))
        self.percent.set("")
        self.progress.set(0, ACCENT)
        self.write_log("— " + t("update_tool_status"))

        def log_line(line):
            text = line.rstrip("\r\n")
            if text:
                self.events.put(("log", text))

        def work():
            before = core.installed_ytdlp_version()
            try:
                code = core.update_ytdlp(log=log_line)
            except Exception as exc:
                self.events.put(("log", str(exc)))
                code = 1
            after = core.installed_ytdlp_version()
            self.events.put(("update_done", (code, before, after)))

        threading.Thread(target=work, daemon=True).start()

    def finish_update(self, payload):
        if isinstance(payload, tuple):
            code, before, after = payload
        else:
            code, before, after = payload, None, None
        outcome = update_outcome(code, before, after)
        self.updating = False
        self.set_inputs(True)
        if outcome == "updated":
            self.status.set(t("update_tool_done"))
            self.set_dot(SUCCESS)
            self.progress.set(100, SUCCESS)
            self.percent.set("100 %")
            messagebox.showinfo(t("update_tool_title"), t("update_tool_done"))
        elif outcome == "latest":
            text = t("update_tool_latest", version=after or "")
            self.status.set(text)
            self.set_dot(SUCCESS)
            self.progress.set(100, SUCCESS)
            self.percent.set("100 %")
            self.write_log(text)
            messagebox.showinfo(t("update_tool_title"), text)
        else:
            self.status.set(t("update_tool_failed"))
            self.set_dot(DANGER)
            self.progress.set(0, DANGER)
            self.percent.set("")
            self.write_log(t("update_tool_failed"))
            messagebox.showerror(t("update_tool_title"), t("update_tool_failed"))

    def check_updates(self):
        if self.running or self.reducing or self.updating or self.checking_updates:
            return
        self.checking_updates = True
        self.update_tools_state()
        self.status.set(t("update_checking"))
        self.set_dot(ACCENT)

        def work():
            self.events.put(("check_done", core.latest_release()))

        threading.Thread(target=work, daemon=True).start()

    def finish_check(self, result):
        self.checking_updates = False
        self.update_tools_state()
        if self.running or self.reducing or self.updating:
            # Another task took over while the check was running.
            if result and core.is_newer(result[0], APP_VERSION):
                self.write_log(t("update_available_status", latest=result[0]))
            return
        self.set_dot(FAINT)
        self.status.set(t("ready"))
        if result is None:
            self.status.set(t("update_check_failed"))
            self.set_dot(DANGER)
            messagebox.showwarning(t("check_updates_title"), t("update_check_failed"))
            return
        latest, url = result
        if core.is_newer(latest, APP_VERSION):
            self.status.set(t("update_available_status", latest=latest))
            self.set_dot(SUCCESS)
            if messagebox.askyesno(t("update_available_title"),
                                   t("update_available", latest=latest, current=f"v{APP_VERSION}")):
                webbrowser.open(url)
        else:
            self.status.set(t("update_latest", version=f"v{APP_VERSION}"))
            messagebox.showinfo(t("check_updates_title"), t("update_latest", version=f"v{APP_VERSION}"))

    def copy_log(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.log.get("1.0", "end-1c"))

    def write_log(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    # ── Download ──
    def start(self):
        if self.running or self.updating:
            return
        lines = unique_link_lines(
            [line.strip() for line in self.urls.get("1.0", "end").splitlines() if line.strip()])
        if not lines:
            messagebox.showinfo(t("no_links_title"), t("no_links"))
            return
        typed = {}  # ready-to-download link -> line as the user typed it (name boxes use it)
        for line in lines:
            url = fix_link(line)
            if not url:
                messagebox.showinfo(t("bad_link_title"), t("bad_link", link=short_link(line, 70)))
                return
            typed.setdefault(url, line)
        urls = list(typed)
        if not shutil.which("ffmpeg"):
            messagebox.showerror(t("no_ffmpeg_title"), t("no_ffmpeg"))
            return
        try:
            output = core.prepare_destination(self.destination)
        except OSError:
            messagebox.showerror(t("destination_failed_title"),
                                 t("destination_failed", path=self.destination))
            return
        self.running = True
        self.note = None
        self.cancel.clear()
        self.set_inputs(False)
        self.set_dot(ACCENT)
        self.root.title("VideoFetch")
        self.progress.set(0, ACCENT)
        self.percent.set("0 %")
        self.stats.set("")
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")
        quality = QUALITY_KEYS[self.quality.current()]
        subtitles = SUBTITLE_KEYS[self.subtitle_lang.current()] if self.srt.value else None
        subtitle_model = WHISPER_KEYS[self.whisper_model.current()] if self.srt.value else core.WHISPER_MODEL
        playlist = self.playlists.value
        browser = BROWSER_KEYS[self.browser.current()]
        names = {url: self.name_var(typed[url]).get().strip() for url in urls}
        if len(urls) == 1 and not names[urls[0]]:
            names[urls[0]] = self.name_var("").get().strip()
        threading.Thread(target=self.download,
                         args=(urls, quality, self.audio(), browser, names, subtitles, output, playlist,
                               subtitle_model),
                         daemon=True).start()

    def stop(self):
        self.cancel.set()
        self.status.set(t("stopping"))
        self.stats.set("")
        self.set_dot(WARNING)
        self.stop_button.configure(state="disabled")

    def download(self, urls, quality, audio, browser=None, names=None, subtitles=None, output=None,
                 playlist=False, subtitle_model="small"):
        app = self

        class Logger:
            def debug(self, message):
                if not message.startswith("[debug]"):
                    app.events.put(("log", message))

            def warning(self, message):
                app.events.put(("log", t("warning") + message))

            def error(self, message):
                app.events.put(("log", message))

        def hook(data):
            if app.cancel.is_set():
                raise yt_dlp.utils.DownloadError(t("stopped_by_user"))
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            if data["status"] == "downloading":
                if total:
                    app.events.put(("progress", min(100, data.get("downloaded_bytes", 0) / total * 100)))
                app.events.put(("stats", (data.get("speed"), data.get("eta"))))
            elif data["status"] == "finished":
                app.events.put(("stats", (None, None)))
                app.events.put(("status", t("to_mp3") if audio else t("merging")))

        def notify(kind, text=""):
            if kind == "status":
                app.events.put(("status", text))
            elif kind == "progress":
                app.events.put(("progress", text))
            elif kind == "note":
                app.events.put(("note", text))
                app.events.put(("log", t("quality_log") + text))
            elif kind == "incognito":
                app.events.put(("status", text))
                app.events.put(("log", "— " + text))
                app.events.put(("progress", 0))
                app.events.put(("stats", (None, None)))
            else:
                app.events.put(("log", text))

        extra = dict(logger=Logger(), progress_hooks=[hook], noprogress=True, quiet=True)
        failures = 0
        completed = 0
        failed = []
        current_url = None
        try:
            output = output or DOWNLOADS
            output.mkdir(parents=True, exist_ok=True)
            for index, url in enumerate(urls, 1):
                if self.cancel.is_set():
                    break
                current_url = url
                self.events.put(("status", t("downloading", i=index, n=len(urls))))
                self.events.put(("progress", 0))
                self.events.put(("stats", (None, None)))
                new_files = []
                ok = core.download(url, output, quality, audio, extra=extra, notify=notify, browser=browser,
                                   custom_name=(names or {}).get(url) or None,
                                   cancelled=self.cancel.is_set, subtitles=subtitles,
                                   playlist=playlist, downloaded=new_files, subtitle_model=subtitle_model)
                if self.cancel.is_set():
                    break
                if ok:
                    completed += 1
                    if new_files:
                        core.add_history(new_files, url)
                    current_url = None
                else:
                    failures += 1
                    failed.append(url)
                    current_url = None
        except Exception as exc:
            failures += 1
            if current_url and current_url not in failed:
                failed.append(current_url)
            self.events.put(("log", str(exc)))
        finally:
            self.events.put(("done", (completed, failures, self.cancel.is_set(), failed)))

    def poll(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "log":
                    self.write_log(value)
                elif kind == "progress":
                    self.progress.set(value)
                    self.percent.set(f"{value:.0f} %")
                    self.root.title(f"VideoFetch · {value:.0f} %")
                elif kind == "stats":
                    self.stats.set(core.download_stats(*value))
                elif kind == "note":
                    self.note = value
                elif kind == "done":
                    self.finish(*value)
                elif kind == "update_done":
                    self.finish_update(value)
                elif kind == "check_done":
                    self.finish_check(value)
                elif kind.startswith("r_"):
                    self.r_event(kind, value)
                elif not self.cancel.is_set():
                    self.status.set(value)
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def finish(self, completed, failures, stopped, failed=None):
        self.running = False
        self.set_inputs(True)
        if not stopped and failures and completed and failed:
            failed_set = set(failed)
            lines = [line.strip() for line in self.urls.get("1.0", "end-1c").splitlines() if line.strip()]
            remaining = keep_failed_lines("\n".join(lines), failed_set)
            if remaining and len(remaining) < len(lines):
                for line in lines:
                    if fix_link(line) not in failed_set:
                        self.name_var(line).set("")
                self.urls.delete("1.0", "end")
                self.urls.insert("1.0", "\n".join(remaining))
                self.urls.edit_modified(True)
                self.update_count()
                self.write_log(t("failed_only_list"))
        self.stats.set("")
        self.root.title("VideoFetch")
        done = t("downloaded", n=completed)
        if stopped:
            self.status.set(t("status_stopped", done=done) + (" · " + t("with_error", n=failures) if failures else ""))
            color = WARNING
        elif failures:
            self.status.set(t("status_failed", done=done, errors=t("with_error", n=failures)))
            color = DANGER if not completed else WARNING
        else:
            if self.note:
                self.status.set(t("status_note", done=done, note=self.note))
            else:
                self.status.set(t("status_done", n=completed, done=done))
            for variable in self.name_vars.values():
                variable.set("")
            color = SUCCESS
            self.progress.set(100)
            self.percent.set("100 %")
        self.set_dot(color)
        self.progress.set(self.progress.value, color)
        if not stopped and completed and self.open_toggle.value:
            self.open_folder()

    def show_tools(self):
        if not self.details.winfo_manager():
            self.toggle_details()
        self.write_log("— " + t("tools"))
        for line in core.tool_status():
            self.write_log(line)

    def show_history(self):
        entries = core.load_history()
        win = tk.Toplevel(self.root)
        win.title(t("history_title"))
        win.configure(bg=BG)
        win.geometry(f"{px(680)}x{px(440)}")
        win.minsize(px(520), px(320))
        try:
            win.transient(self.root)
        except tk.TclError:
            pass
        body = tk.Frame(win, bg=BG)
        body.pack(fill="both", expand=True, padx=px(18), pady=px(16))
        label(body, t("history_title"), "big", TEXT).pack(anchor="w", pady=(0, px(10)))
        if not entries:
            label(body, t("history_empty"), "body", MUTED).pack(anchor="w", pady=(0, px(14)))
            Button(body, t("close"), win.destroy, height=38, padx=16).pack(side="right")
            return
        list_frame = tk.Frame(body, bg=FIELD)
        list_frame.pack(fill="both", expand=True)
        listbox = tk.Listbox(list_frame, bg=FIELD, fg=TEXT, selectbackground=ACCENT_SOFT,
                             selectforeground=TEXT, font=F["mono"], relief="flat", bd=0,
                             highlightthickness=0, activestyle="none", exportselection=False)
        scroll = tk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        listbox.pack(side="left", fill="both", expand=True, padx=px(8), pady=px(8))
        for entry in entries:
            when = entry["time"].replace("T", " ")[:16]
            name = Path(entry["file"]).name
            listbox.insert("end", f"{when} · {name}" if when else name)
        listbox.bind("<Double-Button-1>", lambda event: open_selected())

        def selected():
            choice = listbox.curselection()
            return entries[choice[0]] if choice else None

        def open_selected():
            entry = selected()
            if not entry:
                return
            folder = Path(entry["file"]).parent
            if folder.is_dir():
                os.startfile(str(folder))
            else:
                messagebox.showinfo(t("history_title"), t("history_missing"), parent=win)

        def open_selected_file():
            entry = selected()
            if not entry:
                return
            media = Path(entry["file"])
            if media.is_file():
                os.startfile(str(media))
            else:
                messagebox.showinfo(t("history_title"), t("history_missing"), parent=win)

        def use_link():
            entry = selected()
            if not entry:
                return
            if not entry["url"]:
                messagebox.showinfo(t("history_title"), t("history_no_link"), parent=win)
                return
            if self.running or self.reducing or self.updating or self.checking_updates:
                return
            self.urls.delete("1.0", "end")
            self.urls.insert("1.0", entry["url"])
            self.urls.edit_modified(True)
            self.update_count()
            self.urls.focus_set()
            win.destroy()

        def remove_selected():
            entry = selected()
            if not entry:
                return
            core.remove_history(entry["file"])
            win.destroy()
            self.show_history()

        def clear_all():
            if not messagebox.askyesno(t("history_title"), t("history_clear_confirm"), parent=win):
                return
            core.clear_history()
            win.destroy()
            self.show_history()

        actions = tk.Frame(body, bg=BG)
        actions.pack(fill="x", pady=(px(12), 0))
        Button(actions, t("close"), win.destroy, height=38, padx=16).pack(side="right")
        use_button = Button(actions, t("history_use_link"), use_link, height=38, padx=16)
        use_button.pack(side="right", padx=(0, px(6)))
        if self.running or self.reducing or self.updating:
            use_button.configure(state="disabled")
        Button(actions, t("open_folder"), open_selected, height=38, padx=12).pack(side="right", padx=(0, px(6)))
        Button(actions, t("open_file"), open_selected_file, height=38, padx=12).pack(side="right", padx=(0, px(6)))
        Button(actions, t("history_remove"), remove_selected, height=38, padx=12).pack(side="right", padx=(0, px(6)))
        Button(actions, t("history_clear"), clear_all, height=38, padx=12).pack(side="right", padx=(0, px(6)))

    def close(self):
        if self.reducing:
            messagebox.showinfo(t("busy_reduce_title"), t("busy_reduce"))
            return
        if self.running:
            messagebox.showinfo(t("busy_title"), t("busy"))
            return
        if self.updating:
            messagebox.showinfo(t("busy_update_title"), t("busy_update"))
            return
        try:
            save_settings(window_geometry=self.root.geometry())
        except Exception:
            pass
        self.root.destroy()


ERROR_LOG = APP / "videofetch_errores.log"


def log_error(*exc):
    """If something fails, it is written to APP\\videofetch_errores.log (so it can be fixed)."""
    try:
        import datetime
        import traceback
        with ERROR_LOG.open("a", encoding="utf-8") as file:
            file.write(f"\n--- {datetime.datetime.now():%Y-%m-%d %H:%M:%S} · v{APP_VERSION} ---\n")
            file.write("".join(traceback.format_exception(*exc)))
    except Exception:
        pass


if __name__ == "__main__":
    root = tk.Tk()
    root.report_callback_exception = log_error
    try:
        App(root)
    except Exception:
        log_error(*sys.exc_info())
        raise
    root.mainloop()
