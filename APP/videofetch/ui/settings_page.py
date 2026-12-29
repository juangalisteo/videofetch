"""Settings screen.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk

from idiomas import translate

from .app import Page
from .buttons import Button
from .containers import add_separator, create_card, create_row
from .controls import ChoiceDialog, SettingsRow, Toggle
from .drawing import create_label
from .theme import colors, scale


def create_toggle_row(parent, title, hint, flag, on_change):
    """Text on the left and a switch on the right; a click on the text also works."""
    def changed(value):
        flag.set(value)
        on_change()

    line = create_row(parent, pady=scale(10))
    text = tk.Frame(line, bg=colors.SURFACE)
    text.pack(side="left", fill="x", expand=True)
    title_label = create_label(text, title)
    title_label.pack(anchor="w")
    hint_label = create_label(text, hint, "small", colors.MUTED)
    hint_label.pack(anchor="w", pady=(scale(2), 0))
    toggle = Toggle(line, "", flag.value, changed)
    toggle.pack(side="right", padx=(scale(16), scale(4)))
    for widget in (line, text, title_label, hint_label):
        widget.configure(cursor="hand2")
        widget.bind("<Button-1>", lambda e: toggle.flip())
    return toggle


def create_action_row(parent, text, command, kind="secondary"):
    line = create_row(parent, pady=scale(8))
    create_label(line, text).pack(side="left", fill="x", expand=True)
    button = Button(line, text, command, height=32, padx=12, kind=kind)
    button.pack(side="right")
    return button


class SettingsPage(Page):
    """on_change is called when a download option changes; on_look(), when the language or the
    theme do. tools are the actions of the last section (see tool_updates.py)."""

    title, subtitle = "settings", "settings_subtitle"

    def __init__(self, app, on_change, on_look, tools):
        super().__init__(app)
        self.on_change, self.on_look, self.tools = on_change, on_look, tools

    # ── Drawing ──
    def build(self, frame):
        chosen = self.app.preferences
        body = self._create_section(frame, translate("settings_download"))
        self._add_choice(body, translate("format"), chosen.format)
        add_separator(body)
        self.quality_row = self._add_choice(body, translate("quality"), chosen.quality)
        add_separator(body)
        self.toggles = [create_toggle_row(body, translate("subtitles_title"), translate("hint_srt"),
                                           chosen.subtitles, self._on_changed)]
        add_separator(body)
        self.subtitle_rows = [self._add_choice(body, translate("subtitle_lang_label"), chosen.subtitle_lang)]
        add_separator(body)
        self.subtitle_rows.append(self._add_choice(body, translate("whisper_model_label"), chosen.whisper_model))
        add_separator(body)
        self.toggles.append(create_toggle_row(body, translate("playlists"), translate("hint_playlist"),
                                              chosen.playlists, self._on_changed))

        body = self._create_section(frame, translate("settings_appearance"))
        self._add_choice(body, translate("theme"), chosen.theme, self.on_look)
        add_separator(body)
        self._add_choice(body, translate("language_label"), chosen.language, self.on_look)

        body = self._create_section(frame, translate("settings_session"))
        self._add_choice(body, translate("cookies_title"), chosen.browser,
                         row_texts=lambda: [translate("cookies_firefox"), translate("cookies_chrome"),
                                            translate("cookies_none")])

        body = self._create_section(frame, translate("settings_maintenance"))
        self.tool_buttons = [create_action_row(body, translate("update_ytdlp"), self.tools.update)]
        add_separator(body)
        self.tool_buttons.append(create_action_row(body, translate("check_updates"), self.tools.check))
        add_separator(body)
        create_action_row(body, translate("tools"), self.tools.show, kind="ghost")

    @staticmethod
    def _create_section(frame, title):
        create_label(frame, title, "brand", colors.MUTED).pack(anchor="w", pady=(scale(12), scale(6)))
        return create_card(frame, pad=14).inner

    def _add_choice(self, parent, title, choice, on_change=None, row_texts=None):
        """A row that opens the list of values. row_texts: longer texts for the row."""
        texts = row_texts or choice.texts

        def select(index):
            if self.app.state.busy:
                return
            choice.select(index)
            if on_change:
                on_change()
            else:
                line.set_value(texts()[index])
                self._on_changed()

        def open_list():
            if not self.app.state.busy:
                ChoiceDialog(self.app.root, title, choice.texts(), choice.index, select)

        line = SettingsRow(parent, title, texts()[choice.index], open_list)
        line.pack(fill="x")
        return line

    # ── Changes ──
    def _on_changed(self):
        self.refresh()
        self.on_change()

    def refresh(self):
        state, chosen = self.app.state, self.app.preferences
        self.quality_row.set_enabled(not chosen.audio)
        for line in self.subtitle_rows:
            line.set_enabled(chosen.subtitles.value)
        for toggle in self.toggles:
            toggle.set_enabled(not (state.downloading or state.updating))
        for button in self.tool_buttons:
            button.set_enabled(not (state.busy or state.checking))
