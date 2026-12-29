"""VideoFetch · opens the window. The window itself is in the videofetch\\ui folder.

Project:   VideoFetch v2.1.5
Authors:   Juan Bautista Galisteo Marqués (@juangalisteo)
           Juan Manuel Casado Triguero (@juanmacasado)
License:   GPL-3.0-or-later (see LICENSE)
Copyright (C) 2026 Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero.
This program is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License, version 3 or (at your option) any later version.
"""
import datetime
import sys
import tkinter as tk
import traceback
from contextlib import suppress

sys.dont_write_bytecode = True  # no __pycache__ folders next to the program

from videofetch.config import ERROR_LOG
from videofetch.ui.window import MainWindow
from videofetch.ui.windows import prepare_process

# Loaded now, so the first download does not have to wait. After videofetch, which adds SISTEMA to the path.
import yt_dlp  # noqa: F401

APP_VERSION = "2.1.5"


def log_error(*exc):
    """If something fails, it is written to APP\\videofetch_errores.log (so it can be fixed)."""
    with suppress(Exception), ERROR_LOG.open("a", encoding="utf-8") as file:
        file.write(f"\n--- {datetime.datetime.now():%Y-%m-%d %H:%M:%S} · v{APP_VERSION} ---\n")
        file.write("".join(traceback.format_exception(*exc)))


def main():
    prepare_process()
    root = tk.Tk()
    root.report_callback_exception = log_error
    try:
        MainWindow(root, APP_VERSION)
    except Exception:
        log_error(*sys.exc_info())
        raise
    root.mainloop()


if __name__ == "__main__":
    main()
