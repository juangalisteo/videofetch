"""Icons drawn with lines. To add one: a function and its name in the list at the end.

License: GPL-3.0-or-later (see LICENSE).
"""
from .theme import colors, scale


# ── Sidebar: canvas, centre, colour and line width ───────────────────────
def _draw_download(c, x, y, color, w):
    c.create_line(x, y - scale(7), x, y + scale(3), fill=color, width=w, arrow="last",
                  arrowshape=(scale(5), scale(5), scale(3)), capstyle="round")
    c.create_line(x - scale(6), y + scale(6), x + scale(6), y + scale(6), fill=color, width=w, capstyle="round")


def _draw_reduce(c, x, y, color, w):
    head = (scale(4), scale(4), scale(2))
    c.create_line(x - scale(7), y - scale(7), x - scale(2), y - scale(2), fill=color, width=w,
                  arrow="last", arrowshape=head)
    c.create_line(x + scale(7), y + scale(7), x + scale(2), y + scale(2), fill=color, width=w,
                  arrow="last", arrowshape=head)
    c.create_rectangle(x - scale(5), y + scale(3), x + scale(5), y + scale(8), outline=color, width=w)


def _draw_search(c, x, y, color, w):
    c.create_oval(x - scale(7), y - scale(7), x + scale(2), y + scale(2), outline=color, width=w)
    c.create_line(x + scale(1), y + scale(1), x + scale(7), y + scale(7), fill=color, width=w, capstyle="round")


def _draw_history(c, x, y, color, w):
    c.create_oval(x - scale(7), y - scale(7), x + scale(7), y + scale(7), outline=color, width=w)
    c.create_line(x, y - scale(4), x, y, x + scale(4), y + scale(2), fill=color, width=w, capstyle="round")


def _draw_settings(c, x, y, color, w):
    c.create_oval(x - scale(4), y - scale(4), x + scale(4), y + scale(4), outline=color, width=w)
    c.create_oval(x - scale(1.3), y - scale(1.3), x + scale(1.3), y + scale(1.3), fill=color, outline="")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (.72, .72), (-.72, .72), (.72, -.72), (-.72, -.72)):
        c.create_line(x + dx * scale(5), y + dy * scale(5), x + dx * scale(8), y + dy * scale(8),
                      fill=color, width=w, capstyle="round")


# ── Tiny buttons: canvas, size, colour and line width ────────────────────
def _draw_copy(c, s, color, w):
    c.create_rectangle(s * .35, s * .15, s * .85, s * .65, outline=color, width=w)
    c.create_rectangle(s * .15, s * .35, s * .65, s * .85, outline=color, width=w, fill=c["bg"])


def _draw_paste(c, s, color, w):
    c.create_rectangle(s * .2, s * .22, s * .8, s * .88, outline=color, width=w)
    c.create_rectangle(s * .36, s * .1, s * .64, s * .3, outline=color, width=w, fill=c["bg"])
    c.create_line(s * .34, s * .5, s * .66, s * .5, fill=color, width=w)
    c.create_line(s * .34, s * .68, s * .58, s * .68, fill=color, width=w)


def _draw_clear(c, s, color, w):
    c.create_line(s * .15, s * .27, s * .85, s * .27, fill=color, width=w)
    c.create_line(s * .4, s * .27, s * .4, s * .15, s * .6, s * .15, s * .6, s * .27, fill=color, width=w)
    c.create_polygon(s * .25, s * .33, s * .75, s * .33, s * .7, s * .88, s * .3, s * .88,
                     outline=color, fill="", width=w)
    c.create_line(s * .43, s * .45, s * .43, s * .76, fill=color, width=w)
    c.create_line(s * .57, s * .45, s * .57, s * .76, fill=color, width=w)


def draw_done(c, s):
    """The green ✓ shown for a moment after a click."""
    c.create_line(s * .2, s * .55, s * .42, s * .76, s * .82, s * .28, fill=colors.SUCCESS, width=scale(2))


NAV_ICONS = {"download": _draw_download, "search": _draw_search, "reduce": _draw_reduce,
             "history": _draw_history, "settings": _draw_settings}
SMALL_ICONS = {"copy": _draw_copy, "paste": _draw_paste, "clear": _draw_clear}
