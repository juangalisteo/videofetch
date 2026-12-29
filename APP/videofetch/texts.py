"""Sizes, times and speeds written for people.

License: GPL-3.0-or-later (see LICENSE).
"""
from bisect import bisect_right

from idiomas import get_language


def _decimal(text):
    """Decimal comma in Spanish."""
    return text.replace(".", ",") if get_language() == "es" else text


def format_size(value):
    """Bytes as Windows shows them ("1,73 GB", "850 MB"; 1 GB = 1024 MB), decimal comma in Spanish."""
    if value >= 1024 ** 3:
        return _decimal(f"{value / 1024 ** 3:.2f} GB")
    return _decimal(f"{value / 1024 ** 2:.0f} MB")


def format_duration(seconds):
    seconds = int(round(seconds or 0))
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    if hours:
        return f"{hours} h {minutes:02d} min"
    return f"{minutes} min {seconds:02d} s" if minutes else f"{seconds} s"


def format_clock(seconds):
    """Length of a video as players show it ("4:05", "1:02:03"), or '' if it is not known."""
    if not isinstance(seconds, (int, float)) or seconds <= 0:
        return ""
    hours, rest = divmod(int(seconds), 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes}:{seconds:02d}"


def format_speed(value):
    """Download speed as short text, or '' if it is not available."""
    try:
        value = float(value or 0)
    except (TypeError, ValueError):
        return ""
    if value <= 0:
        return ""
    if value >= 1024 ** 2:
        return _decimal(f"{value / 1024 ** 2:.1f} MB/s")
    return f"{value / 1024:.0f} kB/s" if value >= 1024 else f"{value:.0f} B/s"


def format_remaining_time(seconds):
    """Remaining time as short text, or '' if it is not available."""
    try:
        seconds = int(seconds or 0)
    except (TypeError, ValueError):
        return ""
    return format_duration(seconds) if seconds > 0 else ""


def format_download_stats(speed, eta):
    """Speed and remaining time joined for the status line."""
    return " · ".join(part for part in (format_speed(speed), format_remaining_time(eta)) if part)


def shorten_name(name, size=60):
    return name if len(name) <= size else name[:size - 12] + "…" + name[-11:]


def fit_name(name, width, measure):
    """As much of the name as fits in that width. measure(text) says how wide a text is."""
    if measure(name) <= width:
        return name
    shortest = 13  # one letter, the dots and the end with the extension
    sizes = range(shortest, len(name))
    fitting = bisect_right(sizes, width, key=lambda size: measure(shorten_name(name, size)))
    return shorten_name(name, max(shortest, shortest + fitting - 1))
