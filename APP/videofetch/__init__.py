"""VideoFetch · the program, split by task. APP\\descargador.py (console) and
APP\\interfaz.py (window) are the two ways to start it.

License: GPL-3.0-or-later (see LICENSE).
"""
from .config import prepare_environment

# Before any other module: a yt-dlp updated in SISTEMA must win over the bundled one.
prepare_environment()
