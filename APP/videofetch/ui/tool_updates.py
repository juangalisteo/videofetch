"""Settings screen · updating yt-dlp, looking for new versions and showing the tools.

License: GPL-3.0-or-later (see LICENSE).
"""
import webbrowser
from tkinter import messagebox

from idiomas import translate

from ..updates import describe_tools, fetch_latest_release, get_ytdlp_version, is_newer, update_ytdlp
from .app import run_in_background
from .theme import colors


def classify_update(code, before, after):
    """Classifies an update: failed, already latest or actually updated."""
    if code != 0:
        return "failed"
    if before and after and before == after:
        return "latest"
    return "updated"


class ToolUpdates:
    """page is where the progress is seen (the download screen); on_show_tools opens it."""

    def __init__(self, app, page, on_show_tools):
        self.app, self.page, self.on_show_tools = app, page, on_show_tools
        app.events.subscribe("update_done", lambda value: self._on_update_done(*value))
        app.events.subscribe("check_done", self._on_check_done)

    @property
    def _occupied(self):
        return self.app.state.busy or self.app.state.checking

    # ── yt-dlp ──
    def update(self):
        if self._occupied:
            return
        self.app.state.change(updating=True)
        self.page.status.show(translate("update_tool_status"), colors.ACCENT)
        self.page.status.set_progress(0, colors.ACCENT, percent=False)
        self.page.log.write("— " + translate("update_tool_status"))
        run_in_background(self._run_update)

    def _write_log_line(self, line):
        text = line.rstrip("\r\n")
        if text:
            self.app.events.log(text)

    def _run_update(self):
        before = get_ytdlp_version()
        try:
            code = update_ytdlp(log=self._write_log_line)
        except Exception as exc:
            self.app.events.log(str(exc))
            code = 1
        self.app.events.put("update_done", (code, before, get_ytdlp_version()))

    def _on_update_done(self, code, before, after):
        self.app.state.change(updating=False)
        outcome = classify_update(code, before, after)
        text = {"updated": translate("update_tool_done"),
                "latest": translate("update_tool_latest", version=after or ""),
                "failed": translate("update_tool_failed")}[outcome]
        failed = outcome == "failed"
        color = colors.DANGER if failed else colors.SUCCESS
        self.page.status.show(text, color)
        self.page.status.set_progress(0 if failed else 100, color, percent=not failed)
        if outcome != "updated":
            self.page.log.write(text)
        (messagebox.showerror if failed else messagebox.showinfo)(translate("update_tool_title"), text)

    # ── VideoFetch ──
    def check(self):
        if self._occupied:
            return
        self.app.state.change(checking=True)
        self.page.status.show(translate("update_checking"), colors.ACCENT)
        run_in_background(lambda: self.app.events.put("check_done", fetch_latest_release()))

    def _on_check_done(self, release):
        """release is (version, address), or None if it could not be read."""
        self.app.state.change(checking=False)
        newer = bool(release) and is_newer(release[0], self.app.version)
        if self.app.state.busy:
            # Another task took over while the check was running.
            if newer:
                self.page.log.write(translate("update_available_status", latest=release[0]))
        elif release is None:
            self.page.status.show(translate("update_check_failed"), colors.DANGER)
            messagebox.showwarning(translate("check_updates_title"), translate("update_check_failed"))
        elif newer:
            self._offer(*release)
        else:
            text = translate("update_latest", version=f"v{self.app.version}")
            self.page.status.show(text, colors.FAINT)
            messagebox.showinfo(translate("check_updates_title"), text)

    def _offer(self, latest, url):
        self.page.status.show(translate("update_available_status", latest=latest), colors.SUCCESS)
        if messagebox.askyesno(translate("update_available_title"),
                               translate("update_available", latest=latest, current=f"v{self.app.version}")):
            webbrowser.open(url)

    # ── Tools ──
    def show(self):
        self.on_show_tools()
        self.page.log.write("— " + translate("tools"))
        for line in describe_tools():
            self.page.log.write(line)
