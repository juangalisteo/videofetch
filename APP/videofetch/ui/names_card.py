"""Download screen · one box per link to choose the name of its file.

License: GPL-3.0-or-later (see LICENSE).
"""
import tkinter as tk

from ..links import shorten_link
from .containers import create_row
from .controls import NameField
from .drawing import create_label
from .scrolling import SlimScrollbar
from .theme import colors, scale

VISIBLE = 4  # boxes shown at once; for the others, there is a scrollbar


class TypedNames:
    """The names typed for each link. They are kept although their box is drawn again."""

    def __init__(self):
        self._variables = {}

    def get_variable(self, link):
        """"" is the box shown when there are no links yet."""
        if link not in self._variables:
            self._variables[link] = tk.StringVar()
        return self._variables[link]

    def get(self, link):
        return self.get_variable(link).get().strip()

    def move_to(self, link):
        """Whatever was typed before pasting the first link moves to that link."""
        early = self.get_variable("")
        if early.get() and not self.get_variable(link).get():
            self.get_variable(link).set(early.get())
            early.set("")

    def clear(self):
        for variable in self._variables.values():
            variable.set("")


class NamesCard:
    def __init__(self, parent, app, typed, on_submit):
        self.app, self.typed, self.on_submit = app, typed, on_submit
        self.holder = create_row(parent)
        self.fields = []
        self.links = None

    def show(self, links):
        """Rebuilds the list of name boxes. Returns False if it was already right."""
        if links == self.links:
            return False
        self.links = links
        if links:
            self.typed.move_to(links[0])
        for child in self.holder.winfo_children():
            child.destroy()
        self.fields = []
        if len(links) > 1:
            self._build_list(links)
        else:
            self._add_field(self.holder, links[0] if links else "").pack(fill="x")
        self.set_enabled(not self.app.state.downloading)
        return True

    def _add_field(self, parent, link):
        field = NameField(parent, self.typed.get_variable(link), self.on_submit)
        self.fields.append(field)
        return field

    def _build_list(self, links):
        canvas = tk.Canvas(self.holder, bg=colors.SURFACE, highlightthickness=0, bd=0, height=1)
        inner = tk.Frame(canvas, bg=colors.SURFACE)
        window = canvas.create_window(0, 0, window=inner, anchor="nw")
        canvas.pack(side="left", fill="x", expand=True, anchor="n")
        canvas.wheel_target = inner.wheel_target = canvas
        for index, link in enumerate(links, 1):
            line = create_row(inner, pady=(0, scale(6)))
            line.wheel_target = canvas
            create_label(line, f"{index:>2} · {shorten_link(link)}", "mono", colors.FAINT, width=36, anchor="w").pack(
                side="left", padx=(0, scale(10)))
            self._add_field(line, link).pack(side="left", fill="x", expand=True)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=(0, 0, e.width, e.height)))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        self.app.root.update_idletasks()
        line_height = inner.winfo_reqheight() / len(links)
        canvas.configure(height=int(line_height * min(len(links), VISIBLE)), yscrollincrement=int(line_height))
        if len(links) > VISIBLE:
            SlimScrollbar(self.holder, canvas)

    def set_enabled(self, value):
        for field in self.fields:
            field.set_enabled(value)

    def fit(self):
        for field in self.fields:
            field.panel.fit()
