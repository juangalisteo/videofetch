"""Search screen.

License: GPL-3.0-or-later (see LICENSE).
"""
import io
import tkinter as tk

from idiomas import translate

from ..search import search_videos
from .app import Page, run_in_background
from .buttons import Button
from .containers import Panel, create_card, create_row
from .controls import get_text_box_style, highlight_on_focus
from .drawing import create_label
from .theme import colors, scale

THUMB_WIDTH, THUMB_HEIGHT = 132, 74
MAX_PIXELS = 4_000_000


def _open_thumbnail(data):
    """The picture in colour and with the size of the list, or None if it is too big."""
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        if not 0 < image.width * image.height <= MAX_PIXELS:
            return None
        picture = image.convert("RGB")
    picture.thumbnail((scale(THUMB_WIDTH), scale(THUMB_HEIGHT)))
    return picture


def make_thumbnail_image(data):
    """The picture ready for the window, or None if it is not valid."""
    try:
        from PIL import ImageTk
        picture = _open_thumbnail(data) if data else None
        return ImageTk.PhotoImage(picture) if picture else None
    except Exception:
        return None


class SearchPage(Page):
    """on_add(url) is called with the chosen video."""

    title, subtitle = "search_nav", "search_subtitle"

    def __init__(self, app, on_add):
        super().__init__(app)
        self.on_add = on_add
        self.query = ""
        self.results = []
        self.searching = False
        app.events.subscribe("search_done", self._finish)
        app.events.subscribe("search_failed", self._fail)

    def build(self, frame):
        body = create_card(frame).inner
        create_label(body, translate("search_hint"), "body", colors.MUTED).pack(anchor="w", pady=(0, scale(10)))
        line = create_row(body)
        self.query_var = tk.StringVar(value=self.query)
        field = Panel(line, bg=colors.FIELD, radius=6, pad=4)
        field.pack(side="left", fill="x", expand=True)
        entry = tk.Entry(field.inner, textvariable=self.query_var, fg=colors.TEXT, insertbackground=colors.ACCENT,
                         **get_text_box_style())
        entry.pack(fill="x", padx=scale(10), pady=scale(7))
        entry.bind("<Return>", lambda e: self.search())
        highlight_on_focus(entry, field)
        self.button = Button(line, translate("search_action"), self.search, kind="primary", height=36, padx=18)
        self.button.pack(side="right", padx=(scale(10), 0))
        self.status = tk.StringVar()
        create_label(body, textvariable=self.status, font="small", fg=colors.MUTED).pack(
            anchor="w", pady=(scale(10), 0))
        self.list = tk.Frame(frame, bg=colors.BG)
        self.list.pack(fill="both", expand=True, pady=(scale(14), 0))
        self._show_results()

    def refresh(self):
        self.button.set_enabled(not self.searching)

    def search(self):
        query = self.query_var.get().strip()[:120]
        if self.searching or not query:
            return
        self.searching = True
        self.query, self.results = query, []
        self.status.set(translate("searching"))
        self.refresh()
        self._show_results()
        run_in_background(self._run_search, query)

    def _run_search(self, query):
        try:
            self.app.events.put("search_done", search_videos(query))
        except Exception as exc:
            self.app.events.put("search_failed", str(exc))

    def _finish(self, results):
        self.searching = False
        self.refresh()
        self.results = results
        self.status.set(translate("search_results", count=len(results)) if results else translate("search_empty"))
        self._show_results()

    def _fail(self, error):
        self.searching = False
        self.refresh()
        self.status.set(translate("search_failed", error=error))

    def _show_results(self):
        for child in self.list.winfo_children():
            child.destroy()
        for result in self.results:
            self._add_result(result)
        self.app.root.update_idletasks()

    def _add_result(self, result):
        panel = Panel(self.list, pad=12)
        panel.pack(fill="x", pady=(0, scale(8)))
        line = create_row(panel.inner)
        self._add_thumbnail(line, result["thumbnail"])
        text = tk.Frame(line, bg=colors.SURFACE)
        text.pack(side="left", fill="x", expand=True, padx=(scale(12), scale(12)))
        create_label(text, result["title"], wraplength=scale(480), justify="left").pack(anchor="w")
        details = " · ".join(part for part in (result["channel"], result["duration"]) if part)
        if details:
            create_label(text, details, "small", colors.MUTED).pack(anchor="w", pady=(scale(4), 0))
        Button(line, translate("search_add"), lambda: self.on_add(result["url"]), height=32, padx=12).pack(
            side="right", anchor="center")

    @staticmethod
    def _add_thumbnail(parent, data):
        size = {"width": scale(THUMB_WIDTH), "height": scale(THUMB_HEIGHT)}
        box = tk.Frame(parent, bg=colors.RAISED, **size)
        box.pack(side="left")
        box.pack_propagate(False)
        photo = make_thumbnail_image(data)
        if photo is not None:
            picture = tk.Label(box, image=photo, bg=colors.RAISED, bd=0)
            picture.image = photo  # keep a reference or Tk clears the picture
            picture.pack(expand=True)
            return
        empty = tk.Canvas(box, bg=colors.RAISED, highlightthickness=0, bd=0, **size)
        empty.pack()
        empty.create_polygon(scale(54), scale(22), scale(54), scale(52), scale(82), scale(37), fill=colors.ACCENT_HOVER)
