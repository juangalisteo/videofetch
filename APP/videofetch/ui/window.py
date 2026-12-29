"""The window: sidebar, header and the screen in use.

License: GPL-3.0-or-later (see LICENSE).
"""
import re
import tkinter as tk
from tkinter import messagebox

from idiomas import set_language, translate

from ..preferences import Preferences, SettingsStore
from .app import App, AppState, Events
from .buttons import NavButton
from .containers import add_separator, get_usable_height
from .download_page import TITLE, DownloadPage
from .drawing import create_label, make_logo
from .history_page import HistoryPage
from .reduce_page import ReducePage
from .search_page import SearchPage
from .settings_page import SettingsPage
from .theme import colors, scale, setup_fonts
from .tool_updates import ToolUpdates
from .windows import set_window_icon, use_dark_title_bar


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


class MainWindow:
    def __init__(self, root, version):
        store = SettingsStore()
        self.app = App(root, version, store, Preferences(store), AppState(), Events())
        colors.use(self.app.preferences.theme.value)
        setup_fonts(root)
        root.title(TITLE)
        root.protocol("WM_DELETE_WINDOW", self.close)
        set_window_icon(root)
        self._create_pages()
        self._build()
        self._fit()
        self.app.state.on_change = self._refresh
        root.after(100, self.app.events.poll, root)

    def _create_pages(self):
        """To add a screen: its class, one line here and its icon in icons.py."""
        app = self.app
        download = DownloadPage(app, on_reduce=lambda: self.go_to("reduce"))
        tools = ToolUpdates(app, download, self._show_log)
        self.download = download
        self.pages = {
            "download": download,
            "search": SearchPage(app, on_add=self._add_link),
            "reduce": ReducePage(app, on_back=lambda: self.go_to("download"),
                                 default_folder=lambda: download.destination.folder),
            "history": HistoryPage(app, on_use_link=self._use_link),
            "settings": SettingsPage(app, download.show_summary, self._change_look, tools),
        }
        self.active = "download"

    # ── Drawing ──
    def _build(self):
        """Builds the Fluent 2 shell: NavigationView sidebar, page header and pages."""
        self.app.root.configure(bg=colors.BG)
        use_dark_title_bar(self.app.root)
        self.shell = tk.Frame(self.app.root, bg=colors.BG)
        self.shell.pack(fill="both", expand=True)
        side = tk.Frame(self.shell, bg=colors.SURFACE, width=scale(216))
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Frame(self.shell, bg=colors.BORDER, width=1).pack(side="left", fill="y")
        main = tk.Frame(self.shell, bg=colors.BG)
        main.pack(side="left", fill="both", expand=True)
        self._build_sidebar(side)
        self._build_header(main)
        self.holder = tk.Frame(main, bg=colors.BG)
        self.holder.pack(fill="both", expand=True)
        for page in self.pages.values():
            if not isinstance(page, ReducePage):  # that one is created when it is opened
                page.create(self.holder)
        self._refresh()
        self._show(self.active)

    def _build_sidebar(self, side):
        brand = tk.Frame(side, bg=colors.SURFACE)
        brand.pack(fill="x", padx=scale(16), pady=(scale(18), scale(18)))
        make_logo(brand).pack(side="left")
        text = tk.Frame(brand, bg=colors.SURFACE)
        text.pack(side="left", padx=(scale(10), 0))
        create_label(text, TITLE, "brand").pack(anchor="w")
        create_label(text, f"v{self.app.version}", "tiny", colors.MUTED).pack(anchor="w")
        self.nav_buttons = {}
        for key, page in self.pages.items():
            button = NavButton(side, translate(page.title), key, lambda key=key: self.go_to(key))
            button.pack(fill="x", padx=scale(10), pady=scale(2))
            self.nav_buttons[key] = button
        footer = tk.Frame(side, bg=colors.SURFACE)
        footer.pack(side="bottom", fill="x", padx=scale(18), pady=scale(16))
        create_label(footer, translate("privacy_sidebar"), "tiny", colors.FAINT).pack(anchor="w")

    def _build_header(self, main):
        header = tk.Frame(main, bg=colors.BG)
        header.pack(fill="x", padx=scale(28), pady=(scale(18), 0))
        self.title, self.subtitle = tk.StringVar(), tk.StringVar()
        create_label(header, textvariable=self.title, font="page").pack(anchor="w")
        create_label(header, textvariable=self.subtitle, font="small", fg=colors.MUTED).pack(
            anchor="w", pady=(scale(2), 0))
        add_separator(main, padx=scale(28), pady=(scale(12), 0))

    def _fit(self):
        """Opens the window at just the right size so nothing is cut off.
        On short screens, it shrinks the links box and centres the window."""
        root = self.app.root
        usable = get_usable_height(root)
        needed = self.download.shrink_links_box()
        screen = root.winfo_screenwidth(), root.winfo_screenheight()
        width = max(scale(1040), self.download.area.content.winfo_reqwidth() + scale(260))
        height = min(max(scale(680), needed + scale(120)), usable)
        x, y = max(0, (screen[0] - width) // 2), max(0, (usable - height) // 2)
        saved = parse_geometry(self.app.store.get("window_geometry"), *screen, scale(900), scale(600))
        width, height, x, y = saved or (width, height, x, y)
        root.geometry(f"{width}x{height}+{x}+{y}")
        root.minsize(scale(900), scale(600))

    def _refresh(self):
        for page in self.pages.values():
            if page.area is not None:
                page.refresh()

    # ── Screens ──
    def go_to(self, key):
        """Changes the screen, unless the program is busy: then the user stays seeing how it goes."""
        if not self.app.state.busy:
            self._show(key)

    def _show(self, key):
        page = self.pages[key]
        if page.area is None:
            page.create(self.holder)
        for other in self.pages.values():
            other.hide()
        self.title.set(translate(page.title))
        self.subtitle.set(translate(page.subtitle))
        self.active = key
        for name, button in self.nav_buttons.items():
            button.set_selected(name == key)
        page.show()

    def _add_link(self, url):
        """A video found in the search goes to the download list."""
        if self.app.state.downloading or self.app.state.updating:
            return
        self.download.links.add(url)
        self.download.status.show(translate("search_added"))
        self._show("download")
        self.download.links.focus()

    def _use_link(self, url):
        """A video of the history is downloaded again."""
        self.download.links.replace(url)
        self._show("download")
        self.download.links.focus()

    def _show_log(self):
        self._show("download")
        if not self.download.log.visible:
            self.download.toggle_log()

    def _change_look(self):
        """Draws the window again in the chosen language and theme without losing what was typed."""
        kept = self.download.take_snapshot()
        set_language(self.app.preferences.language.value)
        colors.use(self.app.preferences.theme.value)
        self.pages["reduce"].forget()
        self.shell.destroy()
        self._build()
        self.download.restore(kept)

    def close(self):
        state = self.app.state
        for active, title, text in ((state.reducing, "busy_reduce_title", "busy_reduce"),
                                    (state.downloading, "busy_title", "busy"),
                                    (state.updating, "busy_update_title", "busy_update")):
            if active:
                messagebox.showinfo(translate(title), translate(text))
                return
        self.app.store.save(window_geometry=self.app.root.geometry())
        self.app.root.destroy()
