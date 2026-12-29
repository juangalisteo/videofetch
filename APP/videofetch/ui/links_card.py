"""Download screen · box to paste the links.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk
from tkinter import filedialog, messagebox

from idiomas import translate

from ..links import clean_lines, extract_links, read_links_file, remove_repeated_links
from .buttons import Button, IconButton
from .containers import Chip, Panel, create_row
from .controls import get_text_box_style, highlight_on_focus
from .drawing import create_label
from .scrolling import SlimScrollbar
from .theme import colors, scale


class LinksCard:
    """on_change(lines) is called when the links change; on_submit, with Ctrl+Enter."""

    def __init__(self, panel, app, on_change, on_submit):
        self.panel, self.app, self.on_change = panel, app, on_change
        heading = create_row(panel.inner)
        create_label(heading, translate("links"), "big").pack(side="left")
        self.load_button = Button(heading, translate("load_file"), self.load_file, kind="ghost", height=32, padx=12)
        self.load_button.pack(side="right")
        self.counter = Chip(heading, translate("videos", count=0))
        self.counter.pack(side="right", padx=(0, scale(8)))
        create_label(panel.inner, translate("links_hint"), "small", colors.MUTED).pack(
            anchor="w", pady=(scale(4), scale(12)))
        self._build_box(panel.inner)
        self._bind_keys(on_submit)

    def _build_box(self, parent):
        self.field = Panel(parent, bg=colors.FIELD, radius=6, pad=4)
        self.field.pack(fill="x")
        self.box = tk.Text(self.field.inner, height=5, wrap="word", undo=True, fg=colors.TEXT,
                           insertbackground=colors.ACCENT, padx=scale(10), pady=scale(8), **get_text_box_style())
        icons = tk.Frame(self.field.inner, bg=colors.FIELD)
        icons.pack(side="right", fill="y", padx=(scale(4), scale(6)), pady=scale(6))
        self.icons = [IconButton(icons, "paste", self.paste), IconButton(icons, "clear", self.clear)]
        self.icons[0].pack(pady=(0, scale(8)))
        self.icons[1].pack()
        self.box.pack(fill="both", expand=True)
        SlimScrollbar(self.field.inner, self.box)
        self.placeholder = create_label(self.box, translate("placeholder"), "input", colors.FAINT, cursor="xterm")
        self.placeholder.place(x=scale(10), y=scale(8))
        self.placeholder.bind("<Button-1>", lambda e: self.focus())

    def _bind_keys(self, on_submit):
        self.box.bind("<<Modified>>", self._on_modified)
        highlight_on_focus(self.box, self.field)
        self.box.bind("<Control-Return>", on_submit)
        self.box.bind("<Control-a>", self._select_all)
        self.box.bind("<<Paste>>", self._on_paste)
        self.app.root.bind("<Control-Return>", on_submit)
        self.app.root.bind("<Control-o>", self._on_load_shortcut)

    # ── What is written ──
    @property
    def text(self):
        return self.box.get("1.0", "end-1c")

    @property
    def lines(self):
        """The links as they are written, without repeated ones."""
        return remove_repeated_links(clean_lines(self.text))

    def focus(self):
        self.box.focus_set()

    def clear(self):
        self.box.delete("1.0", "end")

    def replace(self, text):
        self.clear()
        self.box.insert("1.0", text)
        self.box.edit_modified(True)
        self._on_modified()

    def add(self, text):
        """Adds the links at the end, on lines of their own."""
        self.box.mark_set("insert", "end-1c")
        self._insert(text)

    def _insert(self, text):
        """Inserts the text on lines of its own, so it never sticks to another link."""
        before = self.box.get("insert linestart", "insert")
        self.box.edit_separator()  # Ctrl+Z undoes the whole paste at once
        self.box.insert("insert", ("\n" if before.strip() else "") + text + "\n")
        self.box.edit_separator()
        self.box.see("insert")

    def _on_modified(self, _event=None):
        if not self.box.edit_modified():
            return
        lines = self.lines
        repeated = len(clean_lines(self.text)) - len(lines)
        text = translate("videos", count=len(lines))
        if repeated:
            text += " · " + translate("repeated", count=repeated)
        self.counter.set_text(text, fg=colors.TEXT if lines else colors.MUTED)
        if lines:
            self.placeholder.place_forget()
        else:
            self.placeholder.place(x=scale(10), y=scale(8))
        self.box.edit_modified(False)
        self.box.see("insert")  # like a word processor: always show the line being typed
        self.on_change(lines)

    def _select_all(self, _event):
        if str(self.box["state"]) == "normal":
            self.box.tag_remove("sel", "1.0", "end")
            self.box.tag_add("sel", "1.0", "end-1c")
            self.box.mark_set("insert", "1.0")
        return "break"

    # ── Pasting and loading ──
    def _read_clipboard(self):
        """Clipboard text with only the links, one per line. If it has no web link
        (for example youtube.com/... without https://), it is returned as it is."""
        try:
            text = self.app.root.clipboard_get().strip()
        except tk.TclError:
            return ""
        return "\n".join(extract_links(text)) or text

    def paste(self):
        text = self._read_clipboard()
        if text and not self.app.state.downloading:
            self.add(text)

    def _on_paste(self, _event):
        """Ctrl+V inside the links box: same cleaning as the paste button,
        but the links go where the cursor is."""
        text = self._read_clipboard()
        if text and not self.app.state.downloading:
            if self.box.tag_ranges("sel"):
                self.box.delete("sel.first", "sel.last")
            self._insert(text)
        return "break"

    def _on_load_shortcut(self, _event):
        self.load_file()
        return "break"

    def load_file(self):
        if self.app.state.busy:
            return
        chosen = filedialog.askopenfilename(
            parent=self.app.root, title=translate("choose_links_file"),
            filetypes=[(translate("text_files"), "*.txt"), (translate("all_files"), "*.*")])
        if not chosen:
            return
        links = read_links_file(chosen)
        if not links:
            messagebox.showinfo(translate("choose_links_file"), translate("no_links_file"))
            return
        self.add("\n".join(links))
        self.focus()

    # ── Look ──
    def set_enabled(self, value):
        self.box.configure(state="normal" if value else "disabled", fg=colors.TEXT if value else colors.MUTED)
        for control in (*self.icons, self.load_button):
            control.set_enabled(value)

    def fit(self):
        self.field.fit()
        self.panel.fit()
