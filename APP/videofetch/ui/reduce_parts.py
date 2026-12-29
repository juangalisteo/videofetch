"""Reduce size screen · its three parts: the video, the options and the result.

License: GPL-3.0-or-later (see LICENSE).
"""
import base64
import tkinter as tk
from contextlib import suppress

from idiomas import translate

from ..texts import format_duration, format_size, shorten_name
from .buttons import Button
from .containers import DropZone, Panel, Progress, add_separator, create_row
from .controls import Segmented
from .drawing import create_eyebrow, create_label, draw_rounded_rect
from .theme import colors, scale, scale_line

CODEC_NAMES = {"h264": "H.264", "hevc": "H.265", "vp9": "VP9", "av1": "AV1", "vp8": "VP8", "mpeg4": "MPEG-4"}
MODE_HINTS = {"compatible": "hint_mode_compatible", "max": "hint_mode_max"}
RESOLUTION_HINTS = {"original": "hint_res_original", "1080": "hint_res_1080", "720": "hint_res_720"}


class VideoBox:
    """01 · The place to drop a video or, once chosen, its data. on_choose opens the file picker."""

    def __init__(self, parent, on_choose, drop_available):
        self.box = create_row(parent)
        self.on_choose, self.drop_available = on_choose, drop_available
        self.zone = self.button = None

    def _clear(self):
        for child in self.box.winfo_children():
            child.destroy()
        self.zone = None

    def show_empty(self):
        self._clear()
        self.zone = DropZone(self.box, bg=colors.FIELD, border=colors.BORDER_STRONG, radius=12, pad=26)
        self.zone.pack(fill="x")
        inner = self.zone.inner
        self._draw_film(inner).pack(pady=(scale(4), scale(12)))
        if self.drop_available:
            create_label(inner, translate("drop_here"), "big").pack()
            create_label(inner, translate("drop_or"), "small", colors.MUTED).pack(pady=scale(6))
        self.button = Button(inner, translate("choose_video"), self.on_choose, kind="primary", height=42, padx=24)
        self.button.pack(pady=(0 if self.drop_available else scale(4), scale(12)))
        hint = translate("drop_types") if self.drop_available else translate("drop_off")
        create_label(inner, hint, "small", colors.FAINT).pack(pady=(0, scale(4)))

    @staticmethod
    def _draw_film(parent):
        s = scale(52)
        icon = tk.Canvas(parent, width=s, height=s, bg=colors.FIELD, highlightthickness=0, bd=0)
        icon.create_oval(0, 0, s, s, fill=colors.ACCENT_SOFT, outline="")
        draw_rounded_rect(icon, s * 0.26, s * 0.32, s * 0.74, s * 0.68, scale(3), fill="", outline=colors.ACCENT_HOVER,
                          width=scale_line(2))
        icon.create_polygon(s * 0.44, s * 0.42, s * 0.44, s * 0.58, s * 0.58, s * 0.50, fill=colors.ACCENT_HOVER)
        return icon

    def show_video(self, path, details, picture):
        self._clear()
        panel = Panel(self.box, bg=colors.FIELD, radius=12, pad=12)
        panel.pack(fill="x")
        self._draw_thumbnail(panel.inner, picture).pack(side="left")
        self.button = Button(panel.inner, translate("change_video"), self.on_choose, height=36, padx=16)
        self.button.pack(side="right")
        text = tk.Frame(panel.inner, bg=colors.FIELD)
        text.pack(side="left", fill="x", expand=True, padx=(scale(16), scale(12)))
        create_label(text, shorten_name(path.name, 60), "brand").pack(anchor="w")
        create_label(text, " · ".join(self._list_facts(details)), "mono", colors.MUTED).pack(
            anchor="w", pady=(scale(6), 0))

    @staticmethod
    def _draw_thumbnail(parent, png):
        if png:
            with suppress(tk.TclError):
                picture = tk.PhotoImage(data=base64.b64encode(png).decode("ascii"))
                thumb = tk.Label(parent, image=picture, bg=colors.FIELD, bd=0)
                thumb.image = picture  # keep a reference or Tk clears the picture
                return thumb
        thumb = tk.Canvas(parent, width=scale(128), height=scale(72), bg=colors.RAISED, highlightthickness=0, bd=0)
        thumb.create_polygon(scale(56), scale(24), scale(56), scale(48), scale(76), scale(36), fill=colors.ACCENT_HOVER)
        return thumb

    @staticmethod
    def _list_facts(details):
        facts = [format_size(details["bytes"])]
        if details["width"] and details["height"]:
            facts.append(f"{details['width']}×{details['height']}")
        if details["duration"]:
            facts.append(format_duration(details["duration"]))
        return [*facts, CODEC_NAMES.get(details["video"], details["video"].upper())]

    def set_drop_hover(self, inside):
        if self.zone is not None:
            self.zone.set_border(colors.ACCENT_TEXT if inside else colors.BORDER_STRONG)

    def set_enabled(self, value):
        self.button.set_enabled(value)


class OptionsBox:
    """02 to 05 · How to compress the video, the estimated size and the name of the new file."""

    def __init__(self, parent, preferences, on_change, on_open_folder):
        self.mode, self.resolution, self.on_change = preferences.reduce_mode, preferences.reduce_resolution, on_change
        self.frame = tk.Frame(parent, bg=colors.SURFACE)
        self.mode_hint, self.mode_control = self._create_selector("02", translate("reduce_mode"), self.mode)
        self.resolution_hint, self.resolution_control = self._create_selector(
            "03", translate("reduce_resolution"), self.resolution)
        self._show_hints()
        self._build_estimate()
        self._build_target(on_open_folder)

    def _create_selector(self, number, title, choice):
        """Title and hint on the left, buttons on the right. Returns (hint, buttons)."""
        add_separator(self.frame, pady=scale(20))
        line = create_row(self.frame)
        control = Segmented(line, choice.texts(), choice.index, lambda index: self._select(choice, index),
                            min_width=330)
        # Packed first, so a long hint never pushes the buttons out of the window.
        control.pack(side="right", padx=(scale(16), 0))
        text = tk.Frame(line, bg=colors.SURFACE)
        text.pack(side="left", fill="x", expand=True)
        create_eyebrow(text, number, title).pack(anchor="w")
        hint = tk.StringVar()
        create_label(text, textvariable=hint, fg=colors.MUTED).pack(anchor="w", pady=(scale(4), 0))
        return hint, control

    def _select(self, choice, index):
        choice.select(index)
        self._show_hints()
        self.on_change()

    def _show_hints(self):
        self.mode_hint.set(translate(MODE_HINTS[self.mode.value]))
        self.resolution_hint.set(translate(RESOLUTION_HINTS[self.resolution.value]))

    def _build_estimate(self):
        add_separator(self.frame, pady=scale(20))
        create_eyebrow(self.frame, "04", translate("estimate")).pack(anchor="w")
        self.estimate = tk.StringVar()
        create_label(self.frame, textvariable=self.estimate, font="big").pack(anchor="w", pady=(scale(8), scale(10)))
        self.estimate_bar = Progress(self.frame)
        self.estimate_bar.pack(fill="x")
        self.note = create_label(self.frame, translate("estimate_note"), "small", colors.FAINT)
        self.note.pack(anchor="w", pady=(scale(10), 0))

    def _build_target(self, on_open_folder):
        add_separator(self.frame, pady=scale(20))
        line = create_row(self.frame)
        text = tk.Frame(line, bg=colors.SURFACE)
        text.pack(side="left", fill="x", expand=True)
        create_eyebrow(text, "05", translate("save_as")).pack(anchor="w")
        self.target = tk.StringVar()
        create_label(text, textvariable=self.target, font="mono").pack(anchor="w", pady=(scale(5), 0))
        create_label(text, translate("save_note"), "small", colors.FAINT).pack(anchor="w", pady=(scale(4), 0))
        Button(line, translate("open_folder"), on_open_folder, height=36, padx=16).pack(side="right")

    def show_estimating(self):
        self.estimate.set(translate("estimating"))
        self.estimate_bar.set(0, colors.ACCENT)
        self.note.configure(text=translate("estimating_note"), fg=colors.FAINT)

    def show_estimate(self, plan, before):
        after, small = plan["estimate"], plan["small"]
        self.estimate.set(translate("estimate_line", before=format_size(before), after=format_size(after),
                                    pct=max(0, round((1 - after / before) * 100))))
        self.estimate_bar.set(after / before * 100, colors.WARNING if small else colors.ACCENT)
        measured = translate("estimate_note_measured") if plan["measured"] else translate("estimate_note")
        self.note.configure(text=translate("estimate_small") if small else measured,
                            fg=colors.WARNING if small else colors.FAINT)

    def set_enabled(self, value):
        self.mode_control.set_enabled(value)
        self.resolution_control.set_enabled(value)


class ResultBox:
    """Before / now / saving, and the name of the new file. buttons: (text, action, kind)."""

    def __init__(self, parent):
        self.panel = Panel(parent)

    def show(self, result, buttons, **pack_options):
        body = self.panel.inner
        for child in body.winfo_children():
            child.destroy()
        top = create_row(body)
        self._draw_check(top).pack(side="left")
        create_label(top, translate("done_title"), "big").pack(side="left", padx=(scale(12), 0))
        self._build_cells(create_row(body, pady=(scale(18), scale(16))), result)
        create_label(body, translate("saved_line", name=result.target.name), "small", colors.MUTED,
                     wraplength=scale(700), justify="left").pack(anchor="w")
        line = create_row(body, pady=(scale(16), 0))
        for index, (text, action, kind) in enumerate(buttons):
            Button(line, text, action, kind=kind, padx=18 if index else 20).pack(
                side="right", padx=(0, scale(10) if index else 0))
        self.panel.pack(fill="x", pady=(scale(18), 0), **pack_options)

    def hide(self):
        self.panel.pack_forget()

    @staticmethod
    def _draw_check(parent):
        check = tk.Canvas(parent, width=scale(30), height=scale(30), bg=colors.SURFACE, highlightthickness=0, bd=0)
        check.create_oval(0, 0, scale(30), scale(30), fill="#123222", outline="")
        check.create_line(scale(9), scale(15.5), scale(13.5), scale(20), scale(21.5), scale(11), fill=colors.SUCCESS,
                          width=max(2, scale(2.6)), capstyle="round", joinstyle="round")
        return check

    @staticmethod
    def _build_cells(parent, result):
        saved = result.before - result.after
        percent = round(saved / result.before * 100) if result.before else 0
        cells = [(translate("before"), format_size(result.before), colors.MUTED, colors.BORDER),
                 (translate("after"), format_size(result.after), colors.TEXT, colors.ACCENT_TEXT),
                 (translate("saving"), f"{format_size(saved)} · {percent} %", colors.SUCCESS, colors.BORDER)]
        for column, (title, value, color, border) in enumerate(cells):
            parent.columnconfigure(column, weight=1, uniform="box")
            box = Panel(parent, bg=colors.FIELD, border=border, radius=10, pad=14)
            box.grid(row=0, column=column, sticky="ew",
                     padx=(scale(6) if column else 0, 0 if column == len(cells) - 1 else scale(6)))
            create_label(box.inner, title.upper(), "eyebrow", colors.FAINT).pack(anchor="w")
            create_label(box.inner, value, "big", color).pack(anchor="w", pady=(scale(6), 0))
