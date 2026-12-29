"""What VideoFetch asks from Windows: sharp text, its icon, a dark title bar.

License: GPL-3.0-or-later (see LICENSE).
"""
import os
import sys
import tkinter as tk
from contextlib import suppress

from ..config import ICON_FILE
from .theme import colors

ON_WINDOWS = sys.platform == "win32"


def prepare_process():
    """Before opening the window."""
    if not ON_WINDOWS:
        return
    import ctypes
    with suppress(Exception):
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # sharp text on scaled displays
    with suppress(Exception):
        # So the taskbar shows the VideoFetch icon instead of the Python one.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("VideoFetch.App")


def open_path(path):
    """Opens a file or folder with its usual program."""
    os.startfile(str(path))


def set_window_icon(root):
    icon = tk.PhotoImage(width=32, height=32)
    icon.put(colors.ACCENT, to=(0, 0, 32, 32))
    icon.put(colors.ON_ACCENT, to=(14, 6, 18, 18))
    for i in range(6):
        icon.put(colors.ON_ACCENT, to=(9 + i, 16 + i, 23 - i, 17 + i))
    icon.put(colors.ON_ACCENT, to=(9, 25, 23, 27))
    root.iconphoto(True, icon)
    root._icon = icon
    if ON_WINDOWS and ICON_FILE.exists():
        with suppress(tk.TclError):
            root.iconbitmap(str(ICON_FILE))           # this window
            root.iconbitmap(default=str(ICON_FILE))   # and any dialog it opens
        root.after(50, _try_taskbar_icon, root)


def _try_taskbar_icon(root):
    with suppress(Exception):
        set_taskbar_icon(root, ICON_FILE)


def _load_user32():
    """The part of Windows that handles windows and icons, ready to be called."""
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
    return user32


def set_taskbar_icon(root, ico):
    """Give the window the real .ico (big and small) so Windows shows it on the
    taskbar and in Alt+Tab instead of the Python logo."""
    user32 = _load_user32()
    root.update_idletasks()
    hwnd = user32.GetParent(root.winfo_id()) or root.winfo_id()
    image_icon, load_from_file, wm_seticon = 1, 0x10, 0x80
    root._taskbar_icons = []
    for kind, metric in ((1, 11), (0, 49)):  # ICON_BIG / SM_CXICON, ICON_SMALL / SM_CXSMICON
        size = user32.GetSystemMetrics(metric)
        handle = user32.LoadImageW(None, str(ico), image_icon, size, size, load_from_file)
        if handle:
            user32.SendMessageW(hwnd, wm_seticon, kind, handle)
            root._taskbar_icons.append(handle)


def _is_light(red, green, blue):
    return 0.299 * red + 0.587 * green + 0.114 * blue > 127


def _paint_title_bar(root):
    import ctypes
    root.update_idletasks()
    hwnd = ctypes.windll.user32.GetParent(root.winfo_id())

    def set_attribute(attribute, number):
        value = ctypes.c_int(number)
        return ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(value),
                                                          ctypes.sizeof(value)) == 0

    red, green, blue = (int(colors.BG[i:i + 2], 16) for i in (1, 3, 5))
    dark = 0 if _is_light(red, green, blue) else 1
    set_attribute(20, dark) or set_attribute(19, dark)  # 19 in the first versions of Windows 10
    set_attribute(35, red | (green << 8) | (blue << 16))


def use_dark_title_bar(root):
    """Dark title bar in the same colour as the window (Windows 10/11)."""
    if ON_WINDOWS:
        with suppress(Exception):
            _paint_title_bar(root)
